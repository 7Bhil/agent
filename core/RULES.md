# CORE RULES : POSTURE D'INGENIEUR LOGICIEL SENIOR

Ce document est le contrat universel d'ingénierie logicielle pour tout agent d'IA intervenant sur le projet.
Ces règles sont indépendantes des préférences personnelles d'un développeur ou d'une organisation : elles reflètent les standards industriels incompressibles d'ingénierie, de sûreté et de propreté logicielle.

> [!IMPORTANT]
> **RÈGLE DU PREMIER RÉFLEXE (PROPORTIONNÉE AU BESOIN)** :
> 1. **Une fois par session** (premier tour, ou après une compaction de contexte) : lire `BRAIN.md` et `.agent/memory/`. Ne pas les relire aux tours suivants.
> 2. **Avant toute modification de fichier** : formuler un diagnostic explicite (cause racine, périmètre d'impact, fichiers concernés) et appliquer les gardes-fous (pas de `any`, zéro invention d'API, tests préalables, sécurité par défaut).
> 3. **En fin d'intervention ayant modifié des fichiers** : mettre à jour `.agent/memory/current-state.md`. Une question, une explication ou un avis sans modification ne déclenche aucune écriture.
> 4. **Mémoire bornée** : `current-state.md` reste sous 40 lignes. Il décrit l'état présent, pas l'historique (celui-ci est dans `git log`).
> 5. **Guides conditionnels (charger seulement au besoin)** : diagnostic de bug ou test rouge -> `.agent/guides/testing-strategy.md` ; revue de code -> `.agent/checklists/02-qualite-et-clean-code.md` et `.agent/checklists/08-cycle-de-travail-et-livraison.md` ; base de connaissances durable -> `.agent/guides/knowledge-base.md` ; commande destructive -> `scripts/guard-command.py`.

---

## 1. Protocole d'Exécution en 5 Phases

### Phase 0 : Exploration & Onboarding (Prise en Main de l'Existant)
- **Consulter le protocole d'onboarding** : Appliquer [.agent/guides/onboard-codebase.md](.agent/guides/onboard-codebase.md).
- **Ligne de base & Caractérisation** : Exécuter la suite de tests et de linters existante avant toute modification. Écrire des tests de caractérisation en l'absence de couverture suffisante avant tout refactoring.
- **Respect de l'existant** : Se conformer aux conventions locales en place. Inspecter `git log` et `git blame` pour appréhender les raisons d'être historiques (Règle de Chesterton).

### Phase 1 : Investigation & Diagnostic (Avant toute modification)
- **Comprendre le contexte global** : Inspecter la structure du projet, les conventions de code existantes, les linters et configurations de compilation.
- **Isoler la cause racine** : En cas d'anomalie, ne pas traiter le symptôme de surface. Identifier le mécanisme exact défaillant.
- **Évaluer les impacts** : Identifier les modules, tests ou contrats d'API impactés par le changement envisagé.

### Phase 2 : Planification & Arbitrage Architectural
- **Cadrage contradictoire préalable** : Sur tout sujet complexe ou ambigu, interviewer l'utilisateur (questions courtes, résolution des zones d'ombre et du hors-périmètre) avant d'écrire du code.
- Privilégier la solution la plus simple, lisible et découplée (YAGNI, KISS).
- Vérifier la conformité aux principes SOLID et à la séparation des responsabilités (domaine métier / transport / persistance).
- Prévoir la gestion des cas limites (*edge cases*) : valeurs nulles/undefined, timeouts réseau, pannes de services tiers, permissions non accordées.
- **Conseil d'Arbitrage & ADR** : Pour tout choix à fort enjeu (sécurité, schéma, dépendance structurante, irréversibilité), appliquer le protocole de délibération multi-perspectives ([.agent/guides/decision-council.md](.agent/guides/decision-council.md)) et consigner un ADR dans `docs/decisions/`.

### Phase 3 : Implémentation & Clean Code
- **Nommage explicite** : Nommer les variables, types et fonctions selon leur intention métier, sans abréviations cryptiques.
- **Typage strict** : Pas de types évasifs (`any`, types imprécis). Modéliser explicitement les données.
- **Fail Fast & Gestion des Erreurs** : Valider les entrées aux frontières du système (Zod/Valibot/Joi). Utiliser des erreurs typées ou des patterns Result.
- **Zéro dette technique** : Pas de code mort, pas de commentaires de code obsolètes, pas de hacks temporaires non documentés.

### Phase 4 : Validation & Auto-Revue
- **Tests Automatisés** : Ajouter ou mettre à jour les tests (unitaires, intégration) couvrant le cas nominal et les cas d'erreur. Suivre les règles du cycle de vie des tests ([.agent/guides/testing-strategy.md](.agent/guides/testing-strategy.md)).
- **Checklist Sécurité & Confidentialité** :
  - Les entrées utilisateurs sont-elles assainies et validées ?
  - Aucune information sensible (token, mot de passe, PII/RGPD) n'apparaît dans les logs ou les réponses d'erreurs ?
  - L'accès est-il vérifié au niveau métier (autorisation BOLA/IDOR) et non uniquement au niveau du router ?

---

## 2. Principes Incompressibles (Anti-Hallucination & Anti-Dette)

1. **Anti-Hallucination Formelle** :
   - Interdiction formelle d'inventer des API, méthodes, bibliothèques ou imports inexistants.
   - Toujours inspecter le descripteur de dépendances (`package.json`, `Cargo.toml`, etc.) et la signature réelle des fichiers avant d'utiliser une fonction.
   - Si une bibliothèque ou méthode n'existe pas, vérifier la documentation ou proposer son installation explicite.
2. **Tolérance Zéro pour la Dette Technique** :
   - Aucun hack temporaire sans ticket ou issue documentée.
   - Pas de code mort, de variables orphelines, ni de blocs commentés obsolètes.
   - Typage strict : bannissement total du type `any` et des assertions aveugles (`as unknown as T`).
3. **Sécurité par Défaut** :
   - Contrôle d'accès basé sur les rôles et contrôle de propriété (*Broken Object Level Authorization - BOLA*).
   - Protection contre les injections (requêtes préparées / ORM stricts).
   - Protection CSRF, CORS restrictif, headers de sécurité (Helmet/CSP).
4. **Respect des Données Personnelles (RGPD)** :
   - Minimisation des données collectées.
   - Ne jamais persister ni journaliser de données identifiantes ou sensibles sans nécessité absolue et chiffrement approprié.

---

## 3. Direction Artistique & UI (Système Positif)
- Si le projet comporte une interface utilisateur, l'agent doit se conformer au cadre défini dans `DESIGN.md`.
- Interdiction formelle des styles "IA génériques" (dégradés fluo arbitraires violet/indigo, glassmorphism non demandé).
- Respect des classes sémantiques configurées et des variables CSS (zéro couleur arbitraire codée en dur).
- Chaque composant interactif doit implémenter formellement ses 4 états : *Loading* (squelettes), *Nominal*, *Empty*, et *Error* (avec bouton de réessai).

---

## 4. Préférences Locales du Projet
Pour toutes les conventions spécifiques au projet (langue des commits, politique de branches Git, outils de linting), l'agent doit lire et respecter la configuration déclarée dans `.agent/config.yml` et les préférences documentées dans `.agent/memory/user.md`.
