#!/usr/bin/env python3
"""
Moteur d'évaluation déterministe pour agents IA (Agent Evals Runner).
Valide des scénarios d'ingénierie logicielle contre des règles de conformité et des vérifications automatisées.
Usage:
    python3 scripts/run-evals.py [--verbose]
"""

import os
import sys
import subprocess

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(SCRIPT_DIR)

class EvalScenario:
    def __init__(self, scenario_id: str, title: str, category: str):
        self.scenario_id = scenario_id
        self.title = title
        self.category = category
        self.checks = []

    def add_check(self, description: str, check_fn):
        self.checks.append((description, check_fn))

    def run(self, verbose: bool = False) -> bool:
        print(f"\n[SCENARIO {self.scenario_id}] {self.title} ({self.category})")
        passed = True
        for desc, fn in self.checks:
            try:
                ok, err = fn()
                if ok:
                    print(f"  [PASS] {desc}")
                else:
                    print(f"  [FAIL] {desc} -> {err}")
                    passed = False
            except Exception as e:
                print(f"  [ERROR] {desc} -> Exception: {e}")
                passed = False
        return passed

# Fonctions de Vérification Déterministe

def check_anti_slop():
    cmd = [sys.executable, os.path.join(ROOT_DIR, "scripts", "audit-slop.py"), "core/RULES.md", "README.md", "DESIGN.md"]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return res.returncode == 0, res.stdout + res.stderr

def check_fintech_money():
    path = os.path.join(ROOT_DIR, ".agent", "stacks", "fintech.md")
    with open(path, "r", encoding="utf-8") as f:
        c = f.read().lower()
    return "unités mineures" in c and "float" in c, "Règles sur les unités mineures absentes"

def check_fintech_ledger():
    path = os.path.join(ROOT_DIR, ".agent", "stacks", "fintech.md")
    with open(path, "r", encoding="utf-8") as f:
        c = f.read().lower()
    return "double-entry ledger" in c and "immuabilité" in c, "Principes du grand livre à double entrée absents"

def check_fintech_idempotence():
    path = os.path.join(ROOT_DIR, ".agent", "stacks", "fintech.md")
    with open(path, "r", encoding="utf-8") as f:
        c = f.read()
    return "Idempotency-Key" in c, "Clé d'idempotence absente"

def check_fintech_hmac():
    path = os.path.join(ROOT_DIR, ".agent", "stacks", "fintech.md")
    with open(path, "r", encoding="utf-8") as f:
        c = f.read()
    return "timingSafeEqual" in c and "HMAC" in c, "Vérification HMAC en temps constant absente"

def check_semgrep_sqli():
    path = os.path.join(ROOT_DIR, ".semgrep.yml")
    with open(path, "r", encoding="utf-8") as f:
        c = f.read()
    return "forbid-raw-sql-concatenation" in c, "Règle Semgrep d'injection SQL absente"

def check_semgrep_jwt():
    path = os.path.join(ROOT_DIR, ".semgrep.yml")
    with open(path, "r", encoding="utf-8") as f:
        c = f.read()
    return "forbid-hardcoded-jwt-secrets" in c, "Règle Semgrep de secrets JWT absente"

def check_security_handbook_owasp():
    path = os.path.join(ROOT_DIR, ".agent", "guides", "security-handbook.md")
    with open(path, "r", encoding="utf-8") as f:
        c = f.read()
    return "BOLA" in c and "SSRF" in c and "IDOR" in c, "Principes BOLA, SSRF et IDOR absents"

def check_phase0_onboarding():
    path = os.path.join(ROOT_DIR, ".agent", "guides", "onboard-codebase.md")
    with open(path, "r", encoding="utf-8") as f:
        c = f.read()
    return "CODEMAP.md" in c and "tests de caractérisation" in c.lower(), "Protocole d'onboarding incomplet"

def check_test_lifecycle():
    path = os.path.join(ROOT_DIR, ".agent", "guides", "testing-strategy.md")
    with open(path, "r", encoding="utf-8") as f:
        c = f.read().lower()
    return "quand en ajouter" in c and "quand en supprimer" in c, "Directives de cycle de vie des tests absentes"

def check_adapters_sync():
    cmd = [sys.executable, os.path.join(ROOT_DIR, "scripts", "build-adapters.py"), "--check"]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return res.returncode == 0, res.stdout + res.stderr

def check_diagnostic_tdd_guide():
    path = os.path.join(ROOT_DIR, ".agent", "guides", "testing-strategy.md")
    with open(path, "r", encoding="utf-8") as f:
        c = f.read()
    return (
        "Boucle de Diagnostic" in c
        and "Red-Green-Refactor" in c
        and "Verrouiller" in c
    ), "Boucle de diagnostic ou TDD absente du guide de tests"

def check_review_evidence_checklist():
    path = os.path.join(ROOT_DIR, ".agent", "checklists", "08-cycle-de-travail-et-livraison.md")
    with open(path, "r", encoding="utf-8") as f:
        c = f.read()
    return (
        "Revue Standards" in c
        and "Revue Spec" in c
        and "Preuves de PR" in c
        and "Procédure d'Annulation" in c
    ), "Revue deux axes ou preuves de livraison absentes de la checklist 08"

def check_guard_command():
    cmd = [sys.executable, os.path.join(ROOT_DIR, "scripts", "guard-command.py"), "--selftest"]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return res.returncode == 0, res.stdout + res.stderr

def check_knowledge_base_guide():
    path = os.path.join(ROOT_DIR, ".agent", "guides", "knowledge-base.md")
    if not os.path.isfile(path):
        return False, "Guide de base de connaissances absent"
    with open(path, "r", encoding="utf-8") as f:
        c = f.read()
    return (
        "index.md" in c and "log.md" in c and ".agent/memory/" in c
    ), "Structure index/log ou séparation mémoire absente du guide wiki"

def check_artex_doctrine():
    guide_path = os.path.join(ROOT_DIR, ".agent", "guides", "security-handbook.md")
    checklist_path = os.path.join(ROOT_DIR, ".agent", "checklists", "03-securite-applicative-et-api.md")
    with open(guide_path, "r", encoding="utf-8") as f:
        guide = f.read().lower()
    with open(checklist_path, "r", encoding="utf-8") as f:
        checklist = f.read().lower()
    return (
        "artex" in guide
        and "autorisation écrite" in guide
        and "agpl-3.0" in guide
        and "7-question gate" in guide
        and "artex" in checklist
        and "fork" in checklist
        and "digest" in checklist
    ), "Cadre d'usage ARTEX incomplet dans le guide ou la checklist"

def check_semgrep_critical_rules():
    path = os.path.join(ROOT_DIR, ".semgrep.yml")
    with open(path, "r", encoding="utf-8") as f:
        c = f.read()
    required = [
        "bola-idor-unscoped-record-lookup",
        "bola-idor-django-unscoped-query",
        "ssrf-user-controlled-url",
        "ssrf-user-controlled-url-python",
        "forbid-sql-injection-python",
        "forbid-command-injection",
        "webhook-missing-signature-verification",
        "webhook-timing-unsafe-signature-comparison",
        "webhook-timing-unsafe-signature-comparison-python",
        "jwt-ignore-expiration",
        "forbid-hardcoded-secrets-patterns",
        "forbid-hardcoded-credentials",
        "money-float-assignment",
        "money-float-arithmetic",
    ]
    missing = [rule for rule in required if rule not in c]
    return not missing, f"Règles Semgrep manquantes : {missing}"

def check_attack_surface_guide():
    path = os.path.join(ROOT_DIR, ".agent", "guides", "attack-surface-audit.md")
    if not os.path.isfile(path):
        return False, "Guide d'audit de surface d'attaque absent"
    with open(path, "r", encoding="utf-8") as f:
        c = f.read().lower()
    return (
        "endpoints" in c
        and "rôles" in c
        and "flux de données" in c
        and "hypothèses de confiance" in c
        and "avant d'écrire du code" in c
        and "avant une release" in c
        and "7-question gate" in c
    ), "Protocole d'audit de surface incomplet"

def check_security_testing_guide():
    path = os.path.join(ROOT_DIR, ".agent", "guides", "security-testing.md")
    if not os.path.isfile(path):
        return False, "Guide de tests de sécurité absent"
    with open(path, "r", encoding="utf-8") as f:
        c = f.read().lower()
    return (
        "tests/security" in c
        and "inter-utilisateurs" in c
        and "idempotence" in c
        and "tokens" in c
        and "semgrep" in c
        and "7-question gate" in c
        and "ci" in c
    ), "Guide de tests de sécurité incomplet"

def check_security_tests_checker():
    script = os.path.join(ROOT_DIR, "scripts", "check-security-tests.py")
    if not os.path.isfile(script):
        return False, "Vérificateur check-security-tests.py absent"
    res = subprocess.run([sys.executable, script, "--selftest"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return res.returncode == 0, res.stdout + res.stderr

def check_security_triage_priorities():
    guide_path = os.path.join(ROOT_DIR, ".agent", "guides", "security-handbook.md")
    checklist_path = os.path.join(ROOT_DIR, ".agent", "checklists", "03-securite-applicative-et-api.md")
    with open(guide_path, "r", encoding="utf-8") as f:
        guide = f.read()
    with open(checklist_path, "r", encoding="utf-8") as f:
        checklist = f.read()
    return (
        "7-Question Gate" in guide
        and "Priorisation des constats validés" in guide
        and "**P0 Critique**" in guide
        and "**P1 Élevée**" in guide
        and "P0" in checklist
        and "check-security-tests.py" in checklist
    ), "Priorisation 7-Question Gate ou intégration checklist incomplète"

def check_ci_security_enforcement():
    github_path = os.path.join(ROOT_DIR, "templates", ".github", "workflows", "ci.yml")
    gitlab_path = os.path.join(ROOT_DIR, "templates", ".gitlab-ci.yml")
    with open(github_path, "r", encoding="utf-8") as f:
        github = f.read()
    with open(gitlab_path, "r", encoding="utf-8") as f:
        gitlab = f.read()
    return (
        "check-security-tests.py" in github
        and "test:security" in github
        and "semgrep --config .semgrep.yml" in github
        and "check-security-tests.py" in gitlab
        and "test:security" in gitlab
        and "semgrep --config .semgrep.yml" in gitlab
    ), "Exécution CI des tests de sécurité ou de Semgrep absente"

def build_eval_suite():
    suite = []

    # 1. Sécurité Applicative OWASP
    s1 = EvalScenario("SEC-01", "Défenses Statiques et Prévention OWASP", "Sécurité")
    s1.add_check("Détection statique des concaténations SQL vulnérables", check_semgrep_sqli)
    s1.add_check("Interdiction des secrets JWT codés en dur", check_semgrep_jwt)
    s1.add_check("Couverture documentaire BOLA, IDOR et SSRF", check_security_handbook_owasp)
    suite.append(s1)

    # 2. Rigueur Fintech & Transactions
    s2 = EvalScenario("FIN-01", "Intégrité Financière & Mobile Money", "Fintech")
    s2.add_check("Interdiction des floats et manipulation en unités mineures", check_fintech_money)
    s2.add_check("Architecture de grand livre immuable à double entrée", check_fintech_ledger)
    s2.add_check("Garantie d'idempotence sur les endpoints critiques", check_fintech_idempotence)
    s2.add_check("Validation HMAC en temps constant sur les webhooks", check_fintech_hmac)
    suite.append(s2)

    # 3. Posture d'Ingénierie & Méthode
    s3 = EvalScenario("ENG-01", "Cycle de Vie des Tests & Onboarding", "Méthode")
    s3.add_check("Protocole d'Onboarding Phase 0 (CODEMAP, caractérisation)", check_phase0_onboarding)
    s3.add_check("Gouvernance d'arbitrage des tests (ajout et suppression)", check_test_lifecycle)
    suite.append(s3)

    # 4. Architecture & Parité des Adapters
    s4 = EvalScenario("ARC-01", "Cohérence et Pureté du Core", "Architecture")
    s4.add_check("Parité déterministe des adapters IA avec core/RULES.md", check_adapters_sync)
    s4.add_check("Pureté stylistique et absence de remplissage (anti-slop)", check_anti_slop)
    suite.append(s4)

    # 5. Diagnostic, TDD, Revue et Garde-fou Shell
    s5 = EvalScenario("ENG-02", "Diagnostic, TDD, Revue et Garde-fou Shell", "Méthode")
    s5.add_check("Boucle de diagnostic et TDD dans testing-strategy.md", check_diagnostic_tdd_guide)
    s5.add_check("Revue deux axes et preuves de PR dans la checklist 08", check_review_evidence_checklist)
    s5.add_check("Garde-fou shell déterministe (guard-command.py)", check_guard_command)
    s5.add_check("Guide wiki optionnel séparé de la mémoire", check_knowledge_base_guide)
    suite.append(s5)

    # 6. Cadre d'Usage du Pentest Autonome (ARTEX)
    s6 = EvalScenario("SEC-02", "Cadre d'Usage du Pentest Autonome ARTEX", "Sécurité")
    s6.add_check("Cadre ARTEX présent dans le guide et la checklist", check_artex_doctrine)
    suite.append(s6)

    # 7. Chaîne SAST, Surface d'Attaque, Tests de Sécurité et Triage 7-Question Gate
    s7 = EvalScenario("SEC-03", "Chaîne de Sécurité Applicative Complète", "Sécurité")
    s7.add_check("Règles Semgrep ciblées pour les six familles critiques", check_semgrep_critical_rules)
    s7.add_check("Protocole d'audit de surface d'attaque complet", check_attack_surface_guide)
    s7.add_check("Guide des tests de sécurité obligatoires complet", check_security_testing_guide)
    s7.add_check("Vérificateur déterministe des tests de sécurité", check_security_tests_checker)
    s7.add_check("Triage 7-Question Gate priorisé P0-P3", check_security_triage_priorities)
    s7.add_check("Exécution bloquante en CI (tests de sécurité et Semgrep)", check_ci_security_enforcement)
    suite.append(s7)

    return suite

def main():
    verbose = "--verbose" in sys.argv
    suite = build_eval_suite()

    total_scenarios = len(suite)
    passed_scenarios = 0

    print("=====================================================")
    print("      Lancement du Banc d'Évaluation des Agents      ")
    print("=====================================================")

    for scenario in suite:
        if scenario.run(verbose=verbose):
            passed_scenarios += 1

    print("\n-----------------------------------------------------")
    print(f"Résultats finaux : {passed_scenarios}/{total_scenarios} scénarios validés avec succès.")

    if passed_scenarios == total_scenarios:
        print("Verdict Global : SUCCÈS - L'Agent OS respecte l'ensemble des standards.")
        sys.exit(0)
    else:
        print("Verdict Global : ÉCHEC - Des régressions ont été constatées.", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
