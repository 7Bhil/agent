# BRAIN : Index Opérationnel et Boussole de Session

Ce document est le **point d'entrée opérationnel** et l'index de mémoire du projet. Il oriente immédiatement tout agent d'IA vers les modules de référence sans saturer sa fenêtre de contexte.

---

## 1. Boussole Mémoire Rapide
Les informations sont réparties selon leur responsabilité dans `.agent/memory/` :

| Domaine | Fichier de Référence | Contenu |
| :--- | :--- | :--- |
| **Règles Universelles** | [`core/RULES.md`](core/RULES.md) | Invariants d'ingénierie senior (5 phases, OWASP, clean code). |
| **Contexte Technique** | [`.agent/memory/project.md`](.agent/memory/project.md) | Type d'application, runtimes, dépendances clés. |
| **Préférences Utilisateur** | [`.agent/memory/user.md`](.agent/memory/user.md) | Conventions d'équipe et directives actives de l'utilisateur. |
| **Contraintes Strictes** | [`.agent/memory/constraints.md`](.agent/memory/constraints.md) | Engagements de sécurité, pureté zéro dépendance. |
| **État Courant** | [`.agent/memory/current-state.md`](.agent/memory/current-state.md) | Tâche en cours, derniers accomplissements, prochaine étape. |
| **Décisions de Fond** | [`docs/decisions/`](docs/decisions/) | Architecture Decision Records (ADR numérotés). |

---

## 2. Guides à Chargement Conditionnel
Ne charger un guide que lorsque la tâche déclenche le motif correspondant :

| Déclencheur | Module | Contenu |
| :--- | :--- | :--- |
| Diagnostic de bug, test rouge | [`.agent/guides/testing-strategy.md`](.agent/guides/testing-strategy.md) | Boucle de diagnostic, TDD par tranche verticale. |
| Revue de code, livraison | [`.agent/checklists/02-qualite-et-clean-code.md`](.agent/checklists/02-qualite-et-clean-code.md), [`.agent/checklists/08-cycle-de-travail-et-livraison.md`](.agent/checklists/08-cycle-de-travail-et-livraison.md) | Revue deux axes, preuves de PR, rollback. |
| Base de connaissances durable | [`.agent/guides/knowledge-base.md`](.agent/guides/knowledge-base.md) | Wiki markdown optionnel hors `.agent/memory/`. |
| Commande shell destructive | [`scripts/guard-command.py`](scripts/guard-command.py) | Garde-fou shell déterministe. |
| Audit de surface (avant codage/release) | [`.agent/guides/attack-surface-audit.md`](.agent/guides/attack-surface-audit.md) | Endpoints, rôles, flux de données, hypothèses de confiance. |
| Tests de sécurité en CI | [`.agent/guides/security-testing.md`](.agent/guides/security-testing.md), [`scripts/check-security-tests.py`](scripts/check-security-tests.py) | Quatre familles obligatoires et exécution bloquante. |
| SAST ciblé et triage | [`.semgrep.yml`](.semgrep.yml), [`.agent/guides/security-handbook.md`](.agent/guides/security-handbook.md) | Règles par famille de risque et 7-Question Gate priorisée P0-P3. |

---

## 3. Configuration & Paramétrage Actif
- Fichier de configuration maître : [`.agent/config.yml`](.agent/config.yml).
- Preset utilisateur appliqué : [`presets/7bhil.md`](presets/7bhil.md).
- Cadre de Design System : [`DESIGN.md`](DESIGN.md).

---

## 4. Protocole Immédiat pour l'Agent
1. Consulter [`.agent/memory/current-state.md`](.agent/memory/current-state.md) pour identifier la tâche en cours.
2. Appliquer les 5 phases du Core ([`core/RULES.md`](core/RULES.md)).
3. Avant une passation ou une compaction de contexte, mettre à jour `.agent/memory/current-state.md` comme handoff compact sous 40 lignes.
4. En fin d'intervention, mettre à jour uniquement [`.agent/memory/current-state.md`](.agent/memory/current-state.md) et, si un arbitrage majeur est intervenu, consigner un ADR dans `docs/decisions/`.
