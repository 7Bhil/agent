#!/usr/bin/env python3
"""Vérificateur déterministe des tests de sécurité obligatoires.

Contrôle que le projet contient des tests automatisés couvrant les quatre
familles obligatoires (contrôle d'accès inter-utilisateurs, validation stricte
des entrées, idempotence, gestion des tokens/sessions) et un point d'exécution
CI pour les applications Node.js.

Outil autonome sans dépendance externe (Python 3 stdlib uniquement).

Usage :
    python3 scripts/check-security-tests.py
    python3 scripts/check-security-tests.py --selftest
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path

IGNORED_DIRS = {
    ".git", "node_modules", "dist", "build", ".next", "coverage", "__pycache__",
    ".venv", "venv", "env", ".pytest_cache", ".tox",
}

APP_MANIFESTS = (
    "package.json",
    "pyproject.toml",
    "requirements.txt",
    "setup.py",
    "manage.py",
    "go.mod",
    "Cargo.toml",
    "composer.json",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
)

TEST_EXTENSIONS = {
    ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs",
    ".py", ".php", ".java", ".kt", ".go", ".rs", ".cs",
}

CATEGORIES = {
    "controle_acces_inter_utilisateurs": re.compile(
        r"(bola|idor|bfla|cross[-_ ]?(user|tenant)|inter[-_ ]?utilisateur|"
        r"autre[-_ ]?utilisateur|unauthorized|forbidden|403|404|ownership|"
        r"propri[eé]taire|tenant|org[_-]?id|other[-_]?(user|tenant)|"
        r"access[-_ ]?control|contr[oô]le d'acc[eè]s)",
        re.IGNORECASE,
    ),
    "validation_stricte_entrees": re.compile(
        r"(validation|invalid|invalide|malform|malform[eé]|400|413|schema|sch[eé]ma|"
        r"zod|xss|injection|unexpected[-_ ]?field|champ[-_ ]?inconnu|"
        r"extra[-_ ]?field|strict)",
        re.IGNORECASE,
    ),
    "idempotence": re.compile(
        r"(idempoten|idempotency[-_ ]?key|duplicate|doublon|replay|rejou|rejoue|concurrent)",
        re.IGNORECASE,
    ),
    "tokens_sessions": re.compile(
        r"(token|jeton|session|jwt|expired|expir[eé]|refresh|httponly|samesite|"
        r"revok|r[eé]vok|logout|cookie|bearer|401)",
        re.IGNORECASE,
    ),
}

CATEGORY_LABELS = {
    "controle_acces_inter_utilisateurs": "contrôle d'accès inter-utilisateurs (BOLA/IDOR)",
    "validation_stricte_entrees": "validation stricte des entrées",
    "idempotence": "idempotence et intégrité",
    "tokens_sessions": "gestion des tokens et sessions",
}


def discover_app_manifest(project_dir: Path) -> str | None:
    for manifest in APP_MANIFESTS:
        if (project_dir / manifest).is_file():
            return manifest
    return None


def collect_security_test_files(project_dir: Path) -> list[Path]:
    files: set[Path] = set()
    security_dir = project_dir / "tests" / "security"
    if security_dir.is_dir():
        for path in security_dir.rglob("*"):
            if path.is_file() and path.suffix in TEST_EXTENSIONS:
                files.add(path)

    for path in project_dir.rglob("*"):
        if not path.is_file() or path.suffix not in TEST_EXTENSIONS:
            continue
        if any(part in IGNORED_DIRS for part in path.parts):
            continue
        name = path.name.lower()
        if ".security.test." in name or ".security.spec." in name:
            files.add(path)
        elif name.startswith(("test_", "tests_")) and "security" in name and path.suffix == ".py":
            files.add(path)
        elif name.endswith("_security_test" + path.suffix):
            files.add(path)
        elif name.endswith("securitytest" + path.suffix):
            files.add(path)
    return sorted(files)


def check_node_security_script(project_dir: Path) -> list[str]:
    package_path = project_dir / "package.json"
    if not package_path.is_file():
        return []
    try:
        package = json.loads(package_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"package.json illisible ou JSON invalide : {exc}"]
    scripts = package.get("scripts", {}) if isinstance(package, dict) else {}
    command = scripts.get("test:security") if isinstance(scripts, dict) else None
    if not isinstance(command, str) or not command.strip():
        return [
            "Script npm 'test:security' absent de package.json : ajouter une commande "
            "bloquante exécutant les tests de sécurité (ex: vitest run tests/security)."
        ]
    return []


def evaluate(project_dir: Path) -> list[str]:
    errors: list[str] = []
    manifest = discover_app_manifest(project_dir)
    if manifest is None:
        return errors

    test_files = collect_security_test_files(project_dir)
    if not test_files:
        errors.append(
            "Aucun test de sécurité détecté : placer les tests sous tests/security/ "
            "ou les nommer *.security.test.* / test_*security*.py."
        )
        return errors

    combined = "\n".join(
        path.read_text(encoding="utf-8", errors="replace") for path in test_files
    )
    missing = [
        CATEGORY_LABELS[key]
        for key, pattern in CATEGORIES.items()
        if not pattern.search(combined)
    ]
    if missing:
        errors.append(
            "Familles de tests de sécurité manquantes : " + ", ".join(missing) + "."
        )

    if manifest == "package.json":
        errors.extend(check_node_security_script(project_dir))

    return errors


def run_selftest() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)

        # 1. Dépôt sans manifeste applicatif : succès (kit documentaire).
        empty = root / "kit"
        empty.mkdir()
        if evaluate(empty):
            print("Selftest échoué : dépôt sans application devrait passer.", file=sys.stderr)
            return 1

        # 2. Application Node complète : succès.
        node_ok = root / "node-ok"
        (node_ok / "tests" / "security").mkdir(parents=True)
        (node_ok / "package.json").write_text(
            json.dumps({"scripts": {"test:security": "vitest run tests/security"}}),
            encoding="utf-8",
        )
        (node_ok / "tests" / "security" / "access.security.test.ts").write_text(
            "describe('BOLA cross-user 403 404 ownership', () => {});\n"
            "describe('validation champ inconnu 400 schema strict', () => {});\n"
            "describe('idempotency key replay duplicate', () => {});\n"
            "describe('jwt expired session cookie httponly', () => {});\n",
            encoding="utf-8",
        )
        if evaluate(node_ok):
            print("Selftest échoué : application Node complète devrait passer.", file=sys.stderr)
            return 1

        # 3. Application Node incomplète : échec attendu sur script et familles.
        node_ko = root / "node-ko"
        (node_ko / "tests" / "security").mkdir(parents=True)
        (node_ko / "package.json").write_text(json.dumps({"scripts": {}}), encoding="utf-8")
        (node_ko / "tests" / "security" / "one.security.test.ts").write_text(
            "describe('token expired 401', () => {});\n",
            encoding="utf-8",
        )
        errors = evaluate(node_ko)
        joined = " ".join(errors)
        if not errors or "test:security" not in joined or "BOLA/IDOR" not in joined:
            print("Selftest échoué : application Node incomplète devrait échouer.", file=sys.stderr)
            return 1

        # 4. Application Python complète : succès.
        py_ok = root / "py-ok"
        (py_ok / "tests" / "security").mkdir(parents=True)
        (py_ok / "pyproject.toml").write_text("[project]\nname = 'app'\n", encoding="utf-8")
        (py_ok / "tests" / "security" / "test_payments.py").write_text(
            "def test_bola_cross_user_404(): pass\n"
            "def test_validation_injection_400(): pass\n"
            "def test_idempotency_replay(): pass\n"
            "def test_jwt_expired_401(): pass\n",
            encoding="utf-8",
        )
        if evaluate(py_ok):
            print("Selftest échoué : application Python complète devrait passer.", file=sys.stderr)
            return 1

        # 5. Application Python sans tests de sécurité : échec attendu.
        py_ko = root / "py-ko"
        py_ko.mkdir()
        (py_ko / "requirements.txt").write_text("fastapi\n", encoding="utf-8")
        if not evaluate(py_ko):
            print("Selftest échoué : application Python sans tests devrait échouer.", file=sys.stderr)
            return 1

    print("Selftest check-security-tests.py : OK")
    return 0


def main() -> int:
    if "--selftest" in sys.argv:
        return run_selftest()

    project_dir = Path.cwd()
    manifest = discover_app_manifest(project_dir)
    errors = evaluate(project_dir)
    if errors:
        print("Erreur [Tests de Sécurité] :", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        print(
            "Référence : .agent/guides/security-testing.md",
            file=sys.stderr,
        )
        return 1

    if manifest is None:
        print("Aucune application détectée : vérification des tests de sécurité ignorée.")
    else:
        print("Tests de sécurité obligatoires : quatre familles présentes et point d'exécution valide.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
