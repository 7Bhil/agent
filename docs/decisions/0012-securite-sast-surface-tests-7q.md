# 0012 - Chaîne de Sécurité Applicative : SAST Ciblé, Surface d'Attaque, Tests Obligatoires et Triage 7-Question Gate

- **Date** : 2026-12-29
- **Statut** : Accepté
- **Décideurs** : 7Bhil

## Contexte et Problématique

Le kit disposait de trois règles Semgrep (SQL, secrets JWT, `console.log`), d'un protocole de triage 7-Question Gate et de gabarits CI limités au lint, aux tests génériques et à `npm audit`. Quatre angles morts subsistaient :

- Les failles critiques des stacks ciblées (BOLA/IDOR, SSRF, injections, webhooks, secrets, logique financière) échappaient largement à l'analyse statique.
- Aucun protocole ne cartographiait les endpoints, rôles, flux de données et hypothèses de confiance avant le code ou avant une release.
- Les tests de sécurité automatisés n'étaient ni imposés ni vérifiés en CI.
- Les résultats SAST, tests et DAST n'étaient pas reliés explicitement au triage 7-Question Gate ni à une priorisation de correction.

## Options Envisagées

1. **Ajout de scanners lourds et d'une plateforme externe** :
   - Avantages : couverture théorique large.
   - Inconvénients : dépendances imposées aux projets, coût de configuration, rupture de la pureté zéro dépendance du kit.
2. **Renforcement ciblé avec l'outillage existant** :
   - Règles Semgrep ciblées par famille de risque sur JavaScript/TypeScript et Python.
   - Guides conditionnels pour l'audit de surface et les tests de sécurité.
   - Vérificateur déterministe en Python stdlib et étapes CI bloquantes.
   - Triage unifié branché sur la 7-Question Gate.
3. **Statu quo** :
   - Avantages : aucun changement.
   - Inconvénients : les angles morts persistent.

## Décision Retenue

Option 2 :

1. **SAST ciblé (`.semgrep.yml`)** :
   - 20 règles couvrant BOLA/IDOR (Prisma/Express et Django), SSRF, injections SQL/NoSQL/commande, webhooks (signature absente, comparaison non constante, variantes Node et Python), secrets et clés privées, JWT sans expiration, conversions et arithmétiques monétaires en flottant.
   - Exécution en CI via Semgrep (`--severity ERROR`), en complément de Gitleaks et `npm audit`.
   - Les règles sont des filtres à faible coût, pas une preuve d'exploitabilité : chaque alerte reste soumise à la 7-Question Gate.
2. **Audit de surface d'attaque (`.agent/guides/attack-surface-audit.md`)** :
   - Protocole en 6 étapes et trame d'artefact `docs/security/attack-surface.md` : inventaire, endpoints, rôles/propriété, flux et frontières de confiance, hypothèses de confiance, validation.
   - Déclencheurs : avant d'écrire du code sur une fonctionnalité exposée et avant une release.
3. **Tests de sécurité obligatoires (`.agent/guides/security-testing.md`, `scripts/check-security-tests.py`)** :
   - Quatre familles exigées : contrôle d'accès inter-utilisateurs, validation stricte des entrées, idempotence, tokens/sessions.
   - Vérificateur déterministe : échoue si une famille manque, si aucun test de sécurité n'existe ou si le script `npm run test:security` manque sur une application Node.js.
   - Gabarits GitHub Actions et GitLab CI : vérification puis exécution bloquante des tests de sécurité.
4. **Triage et priorisation (`.agent/guides/security-handbook.md` section 5)** :
   - Boucle unique : collecte (Semgrep, tests de sécurité, dépendances, Strix/ARTEX, revue) -> reproduction -> 7-Question Gate -> priorité P0 à P3 -> correctif avec test de régression -> relance.
   - P0/P1 bloquent la fusion ou la release ; les constats rejetés sont documentés comme faux positifs ou risques acceptés.
5. **Intégration au kit** :
   - Guides ajoutés au déploiement `install.sh`, points d'entrée dans `BRAIN.md`, contrôles dans `scripts/run-evals.py`, `scripts/test-kit.sh` et ADR 0012.

## Conséquences et Impacts

- **Positives** : couverture statique et dynamique des risques critiques, preuves de sécurité exigées avant fusion, triage traçable et priorisé, zéro dépendance ajoutée au kit.
- **Négatives / Compromis** : Semgrep reste un outil externe à installer en CI ; ses règles produisent des faux positifs que la 7-Question Gate et les tests de sécurité filtrent. Le vérificateur de tests repose sur des conventions de nommage et d'emplacement.
- **Vigilance** : maintenir les règles Semgrep à jour lors de l'ajout d'un framework ; ne jamais accepter un test de sécurité ignoré pour faire passer la CI.
