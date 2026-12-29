#!/usr/bin/env python3
"""Garde-fou déterministe des commandes shell (Command Guard).

Bloque les commandes destructives avant exécution et signale les risques modérés.
Usage :
    python3 scripts/guard-command.py "rm -rf /"
    python3 scripts/guard-command.py --hook      # lit une commande sur stdin (JSON ou texte brut)
    python3 scripts/guard-command.py --selftest

Le mode --hook accepte un JSON contenant `command`, `cmd` ou `tool_input.command`,
ou du texte brut sur stdin. Chaque agent peut brancher ce script via son propre mécanisme
de hook ou l'appeler directement en CLI.

Codes de sortie : 0 autorisé (avec avertissement éventuel), 2 bloqué.
"""

import json
import os
import re
import shlex
import sys
from typing import List, Tuple

CRITICAL_PATHS = {
    "/", "/*", "~", "~/", "$HOME", "${HOME}",
    "/home", "/etc", "/usr", "/var", "/bin", "/sbin", "/boot",
    "/dev", "/lib", "/lib64", "/opt", "/proc", "/root", "/srv", "/sys",
}

WRAPPERS = {"sudo", "env", "command", "nohup", "time", "nice", "exec"}


def split_segments(command: str) -> List[List[str]]:
    """Découpe une ligne shell en segments de commandes simples."""
    try:
        lexer = shlex.shlex(command, posix=True, punctuation_chars=";&|")
        lexer.whitespace_split = True
        tokens = list(lexer)
    except ValueError:
        tokens = command.split()

    segments: List[List[str]] = []
    current: List[str] = []
    for token in tokens:
        if token in ("&&", "||", ";", "|", "&"):
            if current:
                segments.append(current)
                current = []
        else:
            current.append(token)
    if current:
        segments.append(current)
    return segments


def command_index(segment: List[str]) -> int:
    """Retourne l'index du vrai verbe de commande en sautant wrappers et affectations."""
    index = 0
    while index < len(segment):
        token = segment[index]
        if token in WRAPPERS:
            index += 1
            while index < len(segment) and segment[index].startswith("-"):
                index += 1
            continue
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", token):
            index += 1
            continue
        break
    return min(index, len(segment) - 1)


def is_outside_project(target: str) -> bool:
    """Vrai si la cible de suppression sort du répertoire courant ou désigne la racine."""
    if target in CRITICAL_PATHS or target.startswith("~") or "$HOME" in target or "${HOME}" in target:
        return True
    if target.startswith("/") and target in CRITICAL_PATHS:
        return True
    cwd = os.path.realpath(os.getcwd())
    expanded = os.path.expanduser(os.path.expandvars(target))
    resolved = os.path.realpath(os.path.abspath(expanded))
    if resolved == cwd:
        return True
    if resolved == os.path.dirname(resolved):
        return True
    return not resolved.startswith(cwd + os.sep)


def check_rm(segment: List[str], start: int) -> List[Tuple[str, str]]:
    findings: List[Tuple[str, str]] = []
    flags = [t for t in segment[start + 1:] if t.startswith("-")]
    targets = [t for t in segment[start + 1:] if not t.startswith("-")]
    joined = " ".join(flags)
    recursive = any(
        (f.startswith("-") and not f.startswith("--") and ("r" in f[1:] or "R" in f[1:]))
        or f == "--recursive"
        for f in flags
    ) or False
    force = any(
        (f.startswith("-") and not f.startswith("--") and "f" in f[1:])
        or f == "--force"
        for f in flags
    )
    if recursive and force:
        for target in targets or ["."]:
            if is_outside_project(target):
                findings.append((
                    "block",
                    f"Suppression récursive forcée hors du projet ou sur un chemin critique : {target}",
                ))
        if not findings:
            findings.append((
                "warn",
                f"Suppression récursive forcée dans le projet : {' '.join(targets)}",
            ))
    elif recursive:
        findings.append(("warn", f"Suppression récursive : {' '.join(targets) or '.'}"))
    return findings


def check_git(segment: List[str], start: int) -> List[Tuple[str, str]]:
    findings: List[Tuple[str, str]] = []
    args = segment[start + 1:]
    if not args:
        return findings

    if "push" in args:
        force = any(
            a in ("--force", "-f", "--force-with-lease")
            or a.startswith("--force-with-lease=")
            or a.startswith("+")
            for a in args
        )
        protected = any(
            a in ("main", "master") or a.endswith(":main") or a.endswith(":master")
            or a.startswith("+main") or a.startswith("+master")
            for a in args
        )
        if force:
            if protected:
                findings.append(("block", "Force-push interdit sur une branche protégée (main/master)."))
            else:
                findings.append(("warn", "Force-push détecté : vérifier la branche cible."))
    if "reset" in args and "--hard" in args:
        findings.append(("warn", "git reset --hard détecte une perte potentielle de modifications locales."))
    if "clean" in args and any(a.startswith("-") and "f" in a[1:] and "d" in a[1:] for a in args):
        findings.append(("warn", "git clean -fd détecte une suppression de fichiers non suivis."))
    return findings


def evaluate(command: str) -> List[Tuple[str, str]]:
    findings: List[Tuple[str, str]] = []
    if re.search(r"\b(drop|truncate)\s+(table|database|schema)\b", command, re.IGNORECASE):
        findings.append(("block", "Requête SQL destructive détectée (DROP ou TRUNCATE)."))
    if re.search(r"\b(mkfs(\.\w+)?|wipefs)\b", command):
        findings.append(("block", "Formatage de système de fichiers détecté."))
    if re.search(r"\bdd\b[^;&|]*\bof=/dev/", command):
        findings.append(("block", "Écriture directe sur un périphérique bloc détectée (dd of=/dev/...)."))
    if re.search(r":\s*\(\s*\)\s*\{.*:\s*\|\s*:.*\}", command):
        findings.append(("block", "Fork bomb détectée."))
    if re.search(r"\bchmod\s+(-[A-Za-z]+\s+)*777\s+/(\s|$)", command):
        findings.append(("block", "chmod 777 sur la racine détecté."))

    for segment in split_segments(command):
        if not segment:
            continue
        start = command_index(segment)
        cmd = os.path.basename(segment[start])
        if cmd == "rm":
            findings.extend(check_rm(segment, start))
        elif cmd == "git":
            findings.extend(check_git(segment, start))
    return findings


def extract_command(raw: str) -> str:
    """Extrait une commande depuis un JSON de hook ou du texte brut."""
    text = raw.strip()
    if not text:
        return ""
    try:
        payload = json.loads(text)
    except ValueError:
        return text
    if isinstance(payload, str):
        return payload
    if isinstance(payload, dict):
        for key in ("command", "cmd"):
            value = payload.get(key)
            if isinstance(value, str):
                return value
        tool_input = payload.get("tool_input")
        if isinstance(tool_input, dict):
            value = tool_input.get("command")
            if isinstance(value, str):
                return value
    return ""


def report(command: str, findings: List[Tuple[str, str]]) -> int:
    blocks = [msg for level, msg in findings if level == "block"]
    warns = [msg for level, msg in findings if level == "warn"]
    if blocks:
        print("Erreur [Command Guard] : commande bloquée.", file=sys.stderr)
        print(f"Commande : {command}", file=sys.stderr)
        for msg in blocks:
            print(f"  - {msg}", file=sys.stderr)
        return 2
    for msg in warns:
        print(f"Avertissement [Command Guard] : {msg}", file=sys.stderr)
    return 0


def selftest() -> int:
    blocked = [
        "rm -rf /",
        "rm -rf ~",
        "rm -rf ..",
        "rm -fr /etc",
        "sudo rm -rf /var",
        "DROP TABLE users;",
        "psql -c 'TRUNCATE table orders;'",
        "git push --force origin main",
        "git push origin +main",
        "git push -f origin master",
        "mkfs.ext4 /dev/sda1",
        "dd if=/dev/zero of=/dev/sda",
        "chmod 777 /",
    ]
    allowed = [
        "npm test",
        "git push origin feature/demo",
        "git push origin main",
        "rm -rf dist",
        "ls -la",
    ]
    for command in blocked:
        if not any(level == "block" for level, _ in evaluate(command)):
            print(f"[SELFTEST FAIL] aurait du etre bloque : {command}", file=sys.stderr)
            return 1
    for command in allowed:
        if any(level == "block" for level, _ in evaluate(command)):
            print(f"[SELFTEST FAIL] ne devait pas etre bloque : {command}", file=sys.stderr)
            return 1
    hook_inputs = {
        '{"command": "rm -rf /"}': "rm -rf /",
        '{"cmd": "DROP TABLE users"}': "DROP TABLE users",
        '{"tool_input": {"command": "git push --force origin main"}}': "git push --force origin main",
        "ls -la": "ls -la",
    }
    for raw, expected in hook_inputs.items():
        if extract_command(raw) != expected:
            print(f"[SELFTEST FAIL] extraction hook incorrecte : {raw}", file=sys.stderr)
            return 1
    print("Command Guard : selftest reussi.")
    return 0


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print("Usage : guard-command.py <commande> | --hook | --selftest", file=sys.stderr)
        return 1
    if args[0] == "--selftest":
        return selftest()
    if args[0] == "--hook":
        try:
            raw = sys.stdin.read()
        except OSError:
            return 0
        command = extract_command(raw)
        if not command:
            return 0
        return report(command, evaluate(command))
    command = " ".join(args)
    return report(command, evaluate(command))


if __name__ == "__main__":
    sys.exit(main())
