# État Courant de Session & Tâches Actives

État présent uniquement (40 lignes maximum). L'historique est dans `git log`.

---

## 1. Tâche Actuelle
- **Objectif** : Intégration ciblée de `mattpocock/skills`, `garrytan/gstack` et `karpathy/llm-wiki` (ADR 0010).
- **Branche** : `feature/integration-skills-agents`.

## 2. Actions Complétées
- [x] ADR 0010 et pointeurs conditionnels dans `core/RULES.md` et `BRAIN.md`.
- [x] Diagnostic et TDD dans `.agent/guides/testing-strategy.md`.
- [x] Revue deux axes, preuves de PR et rollback dans la checklist 08.
- [x] Garde-fou `scripts/guard-command.py` (CLI et `--hook` agnostique) et gabarit de PR.
- [x] Guide optionnel `.agent/guides/knowledge-base.md` séparé de `.agent/memory/`.
- [x] Scénarios evals, contrôles `run-evals.py` et `test-kit.sh` mis à jour.

## 3. Prochaine Étape
- Valider `test-kit.sh`, committer sur la branche et fusionner sur `developp` après revue.
