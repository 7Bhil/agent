# État Courant de Session & Tâches Actives

État présent uniquement (40 lignes maximum). L'historique est dans `git log`.

---

## 1. Tâche Actuelle
- **Objectif** : Chaîne de sécurité applicative (SAST ciblé, audit de surface, tests de sécurité en CI, triage 7-Question Gate), ADR 0012.
- **Branche** : `developp` et `main` (fusionnées localement).

## 2. Actions Complétées
- [x] `.semgrep.yml` : 20 règles ciblées (BOLA/IDOR, SSRF, injections, webhooks, secrets, logique financière), validées avec Semgrep.
- [x] Guides `.agent/guides/attack-surface-audit.md` et `security-testing.md` ; mise à jour checklists 03, 05, 08, `BRAIN.md`, `.agent/config.yml`.
- [x] `scripts/check-security-tests.py` avec selftest (support `tests_security.py` Django et exclusion virtualenvs Python) ; étapes bloquantes CI GitHub Actions et GitLab.
- [x] Triage 7-Question Gate priorisé P0-P3 ; scénarios eval SEC-03 et SEC-07 à SEC-09.
- [x] ADR 0012, `install.sh`, `scripts/test-kit.sh`, `README.md`.

## 3. Prochaine Étape
- Pousser `developp` et `main` vers `origin` (action utilisateur).
