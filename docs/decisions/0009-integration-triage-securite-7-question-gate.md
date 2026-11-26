# ADR 0009 : Intégration Sélective du Protocole de Triage Sécurité (7-Question Gate)

- **Statut** : Accepté
- **Date** : 2026-11-26
- **Auteur** : 7Bhil / Antigravity

---

## 1. Contexte

Les revues de sécurité automatisées ou assistées par IA génèrent fréquemment du bruit : alertes théoriques, faux positifs ou constats hors périmètre qui ralentissent la livraison.
Parallèlement, le plugin externe *Claude-BugHunter* propose un catalogue de plus de 80 skills offensifs et un CLI dédié (`cbh`). Une intégration brute de cet écosystème dans le dépôt Senior Agent Core violerait nos contraintes structurelles :
- Saturation du budget de contexte.
- Dépendance à un format de plugin spécifique à un seul outil (Claude Code) et à un binaire externe.
- Écart de périmètre entre red-team offensif et ingénierie logicielle défensive.

## 2. Décision

1. **Intégration sélective en Markdown pur** :
   - Ne pas importer le plugin *Claude-BugHunter* ni son CLI dans le dépôt.
   - Extraire uniquement les mécanismes méthodologiques à forte valeur pour l'audit applicatif : le cycle d'audit en 5 phases (*Recon*, *Map & Rank*, *Hunt*, *Validate*, *Report & Fix*) et la **7-Question Gate** anti-faux-positifs.
2. **Enrichissement des artefacts existants** :
   - Ajout de la section 5 dans `.agent/guides/security-handbook.md` détaillant le cycle d'audit, les 7 critères de validation et les verdicts de triage.
   - Ajout de la section 5 dans `.agent/checklists/03-securite-applicative-et-api.md` pour l'application opérationnelle lors des revues de code et d'API.

## 3. Conséquences

- **Positives** :
  - Filtrage systématique des faux positifs avant ouverture de ticket ou blocage de PR.
  - Zéro dépendance externe ajoutée et respect strict du budget de contexte.
  - Compatibilité conservée avec l'ensemble des adapters générés (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursorrules`).
- **Vigilance** :
  - Les cas limites échouant partiellement à la *7-Question Gate* doivent rester escaladés en revue humaine rapide afin de ne pas écarter une vulnérabilité complexe réelle.
