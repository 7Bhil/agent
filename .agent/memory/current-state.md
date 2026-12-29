# État Courant de Session & Tâches Actives

État présent uniquement (40 lignes maximum). L'historique est dans `git log`.

---

## 1. Tâche Actuelle
- **Objectif** : Intégration documentaire d'ARTEX (cadre d'usage du pentest autonome, ADR 0011).
- **Branche** : `feature/integration-artex` (empilée sur `feature/integration-skills-agents`).

## 2. Actions Complétées
- [x] ADR 0011 : décision d'intégration documentaire sans dépendance ni déploiement.
- [x] Guide `security-handbook.md` : cadre d'usage ARTEX (autorisation écrite, fork épinglé et isolé, clés LLM, preuves, AGPL-3.0).
- [x] Checklist 03 : contrôles ARTEX associés.
- [x] Évals : scénario SEC-06 et contrôle `check_artex_doctrine` dans `run-evals.py`.

## 3. Prochaine Étape
- Valider `./scripts/test-kit.sh`, committer sur la branche et fusionner sur `developp` après revue.
