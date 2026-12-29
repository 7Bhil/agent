#!/usr/bin/env bash
# ==============================================================================
# Suite de Tests Déterministes d'Intégrité du Senior Agent Core
# Valide l'absence de régressions, la structure et la parité du kit.
# ==============================================================================

set -e

BOLD="\033[1m"
GREEN="\033[32m"
RED="\033[31m"
RESET="\033[0m"

echo -e "${BOLD}Lancement des tests d'intégrité du Senior Agent Core...${RESET}"

FAILED=0

check_test() {
  local description="$1"
  shift
  echo -n " - Test : $description ... "
  if "$@"; then
    echo -e "${GREEN}SUCCÈS${RESET}"
  else
    echo -e "${RED}ÉCHEC${RESET}"
    FAILED=$((FAILED + 1))
  fi
}

# 1. Test de Parité Templates vs Racine
test_template_parity() {
  cmp GEMINI.md templates/GEMINI.md && \
  cmp CLAUDE.md templates/CLAUDE.md && \
  cmp .cursorrules templates/.cursorrules
}
check_test "Parité stricte racine vs templates" test_template_parity

# 2. Test Anti-Slop & Sobriété Rédactionnelle
test_anti_slop() {
  python3 scripts/audit-slop.py README.md DESIGN.md CONTRIBUTING.md \
    .agent/guides/*.md .agent/checklists/*.md .agent/stacks/*.md docs/decisions/*.md tests/evals/*.md >/dev/null 2>&1
}
check_test "Audit anti-slop sans déchet textuel" test_anti_slop

# 3. Test de Pureté Unicode (Zéro Émoji dans les fichiers critiques)
test_zero_emoji() {
  python3 -c "
import sys, glob

files = glob.glob('.agent/guides/*.md') + glob.glob('.agent/checklists/*.md') + glob.glob('.agent/stacks/*.md') + ['AGENTS.md', 'GEMINI.md', 'CLAUDE.md', 'DESIGN.md', 'CONTRIBUTING.md']
has_emoji = False

for f in files:
    with open(f, 'r', encoding='utf-8') as fp:
        for num, line in enumerate(fp, 1):
            for ch in line:
                cp = ord(ch)
                if (0x1F600 <= cp <= 0x1F64F or 0x1F300 <= cp <= 0x1F5FF or
                    0x1F680 <= cp <= 0x1F6FF or 0x1F700 <= cp <= 0x1F77F or
                    0x1F780 <= cp <= 0x1F7FF or 0x1F800 <= cp <= 0x1F8FF or
                    0x1F900 <= cp <= 0x1F9FF or 0x1FA00 <= cp <= 0x1FAFF or
                    0x2600 <= cp <= 0x26FF or 0x2700 <= cp <= 0x27BF):
                    print(f'Emoji detecte dans {f}:{num} -> {ch}')
                    has_emoji = True

sys.exit(1 if has_emoji else 0)
"
}
check_test "Absence stricte d'émojis (zéro déchet visuel)" test_zero_emoji

# 4. Test d'Intégrité de install.sh (Syntaxe, Dry-run et Déploiement sécurisé)
test_install_script() {
  bash -n install.sh || return 1
  # Test Dry-run
  local dry_out
  dry_out=$(./install.sh --dry-run)
  echo "$dry_out" | grep -q "MODE DRY-RUN ACTIF" || return 1

  # Test Déploiement dans dossier vierge
  mkdir -p /tmp/agent-test-run
  cd /tmp/agent-test-run
  "${OLDPWD}/install.sh" >/dev/null 2>&1
  test -f BRAIN.md && \
  test -f DESIGN.md && \
  test -f AGENTS.md && \
  test -f core/RULES.md && \
  test -f .agent/memory/project.md && \
  test -d .agent/guides && \
  test -d .agent/checklists && \
  test -d .agent/stacks && \
  test -f .semgrep.yml && \
  test -f scripts/guard-command.py && \
  test -f scripts/check-security-tests.py && \
  test -f .agent/guides/knowledge-base.md && \
  test -f .agent/guides/attack-surface-audit.md && \
  test -f .agent/guides/security-testing.md && \
  test -f .github/pull_request_template.md && \
  test -f .agent/config.yml || { cd - >/dev/null; rm -rf /tmp/agent-test-run; return 1; }

  # Test détection de conflit existant sans --force
  local conflict_out
  conflict_out=$("${OLDPWD}/install.sh")
  echo "$conflict_out" | grep -q "CONSERVÉ" || { cd - >/dev/null; rm -rf /tmp/agent-test-run; return 1; }

  # Test avec --force et backup
  "${OLDPWD}/install.sh" --force >/dev/null 2>&1
  test -f AGENTS.md.bak || { cd - >/dev/null; rm -rf /tmp/agent-test-run; return 1; }

  # Test mise à jour sélective mémoire (--memory-only) sans toucher à un AGENTS.md préexistant
  echo "CUSTOM AGENTS SPEC" > AGENTS.md
  rm -f .agent/memory/project.md
  # Simulation dry-run memory-only
  local mem_dry
  mem_dry=$("${OLDPWD}/install.sh" --memory-only --dry-run)
  echo "$mem_dry" | grep -q "MODE DRY-RUN ACTIF" || { cd - >/dev/null; rm -rf /tmp/agent-test-run; return 1; }
  test ! -f .agent/memory/project.md || { cd - >/dev/null; rm -rf /tmp/agent-test-run; return 1; }

  # Exécution réelle memory-only
  "${OLDPWD}/install.sh" --memory-only >/dev/null 2>&1
  test -f .agent/memory/project.md || { cd - >/dev/null; rm -rf /tmp/agent-test-run; return 1; }
  test -f BRAIN.md || { cd - >/dev/null; rm -rf /tmp/agent-test-run; return 1; }
  grep -q "CUSTOM AGENTS SPEC" AGENTS.md || { cd - >/dev/null; rm -rf /tmp/agent-test-run; return 1; }

  cd - >/dev/null
  rm -rf /tmp/agent-test-run
}
check_test "Déploiement complet, dry-run, mise à jour mémoire et gestion des conflits via install.sh" test_install_script

# 5. Test de Numérotation Séquentielle des ADR
test_adr_sequencing() {
  python3 -c "
import glob, sys, re
adrs = sorted(glob.glob('docs/decisions/[0-9][0-9][0-9][0-9]-*.md'))
if not adrs:
    sys.exit(1)
expected = 1
for adr in adrs:
    m = re.search(r'([0-9]{4})-', adr)
    if not m or int(m.group(1)) != expected:
        sys.exit(1)
    expected += 1
sys.exit(0)
"
}
check_test "Numérotation séquentielle stricte des ADR" test_adr_sequencing

# 6. Test de Synchronisation des Adapters d'Agents
test_adapters_sync() {
  python3 scripts/build-adapters.py --check >/dev/null 2>&1
}
check_test "Synchronisation déterministe des adapters IA avec core/RULES.md" test_adapters_sync

# 6b. Budget de contexte (tokens chargés à chaque tour)
test_context_budget() {
  python3 -c "
import sys, os
limits = {'AGENTS.md': 10240, 'GEMINI.md': 600, 'CLAUDE.md': 600}
for path, max_bytes in limits.items():
    if os.path.getsize(path) > max_bytes:
        print(f'{path} dépasse {max_bytes} octets', file=sys.stderr)
        sys.exit(1)
with open('.agent/memory/current-state.md', encoding='utf-8') as f:
    if len(f.readlines()) > 40:
        print('current-state.md dépasse 40 lignes', file=sys.stderr)
        sys.exit(1)
"
}
check_test "Budget de contexte (adapters et mémoire courante)" test_context_budget

# 6c. Garde-fou d'arbitrage architectural (Decision Gate)
test_decision_gate() {
  python3 scripts/check-decision-gate.py >/dev/null 2>&1
}
check_test "Garde-fou d'arbitrage architectural (check-decision-gate.py)" test_decision_gate

# 6d. Garde-fou déterministe des commandes shell (Command Guard)
test_guard_command() {
  python3 scripts/guard-command.py --selftest >/dev/null 2>&1
}
check_test "Garde-fou déterministe des commandes shell (guard-command.py)" test_guard_command

# 6e. Vérificateur des tests de sécurité obligatoires
test_security_tests_checker() {
  python3 scripts/check-security-tests.py --selftest >/dev/null 2>&1
}
check_test "Vérificateur des tests de sécurité obligatoires (check-security-tests.py)" test_security_tests_checker

# 7. Exécution du Banc d'Évaluation des Agents (Agent Evals Runner)
test_agent_evals() {
  python3 scripts/run-evals.py >/dev/null 2>&1
}
check_test "Exécution et conformité du banc d'évaluations (run-evals.py)" test_agent_evals

# 8. Test du Moteur de Fuzzing et d'Optimisation Évolutionnaire
test_evolutionary_suite() {
  python3 scripts/fuzz-agent-evals.py --selftest >/dev/null 2>&1 && \
  python3 scripts/optimize-prompts-ea.py --selftest >/dev/null 2>&1
}
check_test "Intégrité de la suite de calcul évolutionnaire (fuzzing & optimiseur)" test_evolutionary_suite

echo "---------------------------------------------------------"
if [ $FAILED -eq 0 ]; then
  echo -e "${GREEN}${BOLD}Tous les tests d'intégrité sont validés au vert.${RESET}"
  exit 0
else
  echo -e "${RED}${BOLD}$FAILED test(s) ont échoué.${RESET}"
  exit 1
fi
