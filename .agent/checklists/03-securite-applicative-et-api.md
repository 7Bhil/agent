# Checklist 03 : Sécurité Applicative & Sécurité d'API

*Sources d'inspiration : `references/Top10`, `references/API-Security`, `references/ASVS`, `references/CheatSheetSeries`*

---

## 0. Cartographie de Surface d'Attaque (Avant Codage et Release)

- [ ] **Audit de surface réalisé** selon `.agent/guides/attack-surface-audit.md` :
  - [ ] Endpoints, webhooks, files d'attente et tâches planifiés inventoriés avec authn, rôle, règle de propriété et validation.
  - [ ] Matrice rôles x actions établie ; toute action non autorisée échoue par défaut.
  - [ ] Flux de données et frontières de confiance documentés ; hypothèses de confiance vérifiées ou consignées.
  - [ ] Artefact `docs/security/attack-surface.md` mis à jour avant la release.

---

## 1. Contrôle d'Accès & Autorisations (BOLA / BFLA)

- [ ] **Vérification d'appartenance de la ressource (Anti-BOLA / IDOR)** :
  - Ne jamais faire confiance à un ID fourni en URL ou payload (`/api/documents/:id`).
  - Toujours valider : `WHERE document.id = :id AND document.org_id = currentUser.org_id` ou via policy d'autorisation.
- [ ] **Principe du Moindre Privilège** :
  - Chaque rôle d'utilisateur ne dispose strictement que des permissions nécessaires à ses actions.
  - La vérification d'autorisation doit être exécutée au niveau du service métier, pas seulement sur le routage.

---

## 2. Validation & Assainissement des Entrées (Anti-Injection & XSS)

- [ ] **Schéma de validation strict (Fail Closed)** :
  - Validation exhaustive des corps de requêtes, paramètres de query et headers via un schéma strict (ex: Zod, Valibot).
  - Rejet automatique des champs inattendus (`strip` ou `strict`).
- [ ] **Requêtes SQL / NoSQL paramétrées** :
  - Aucune concaténation de chaînes dans les requêtes (`db.query('SELECT ... ' + id)` est proscrit).
  - Utilisation systématique de requêtes préparées ou d'ORM sécurisés.
- [ ] **Échappement et assainissement des sorties (Anti-XSS)** :
  - Ne jamais injecter de HTML brut sans désinfection préalable (ex: DOMPurify).
  - Configuration d'en-têtes HTTP de sécurité via Helmet : `Content-Security-Policy`, `X-Content-Type-Options: nosniff`.

---

## 3. Authentification & Gestion des Secrets

- [ ] **Stockage des mots de passe et hashage** :
  - Algorithmes modernes et lents : Argon2id ou Bcrypt (avec cost factor adapté).
- [ ] **Gestion des Secrets** :
  - Zéro secret ou token codé en dur dans le dépôt.
  - Chargement strict via variables d'environnement validées au démarrage (ex: `process.env` typé).
- [ ] **Sessions & Tokens JWT** :
  - Tokens d'accès à courte durée de vie.
  - Cookies de session configurés avec les flags `HttpOnly`, `Secure`, `SameSite=Strict` ou `Lax`.
- [ ] **Protection contre les attaques par force brute** :
  - Rate limiting sur les endpoints d'authentification (`/login`, `/register`, `/reset-password`).

---

## 4. Audit Dynamique & Pentesting Automatisé (Strix DAST et ARTEX)

- [ ] **Détection proactive de Proof-of-Concept (PoC)** :
  - Déclenchement automatique de tests d'intrusion dynamiques lors des pull requests (`strix-security.yml`).
  - Validation que les failles de logique métier et d'autorisation BOLA sont testées dynamiquement avant mise en staging ou production.
  - Résolution immédiate de tout PoC d'exploitation découvert sans ignorer les alertes critiques.
- [ ] **Cadre ARTEX (audit autonome étendu)** :
  - Autorisation écrite et périmètre (cibles, fenêtres, exclusions) consignés avant tout lancement.
  - Fork identifié épinglé par commit ou digest d'image, exécuté dans un environnement isolé au réseau restreint.
  - Clés LLM et budget d'appels hors dépôt ; constats soumis à la 7-Question Gate avant ticket ou correctif.
  - Aucun déploiement ARTEX par défaut dans les projets clients (`install.sh` ne l'installe pas).

---

## 5. Triage & Validation Anti-Faux-Positifs (7-Question Gate)

Avant de bloquer une livraison ou d'ouvrir un ticket de sécurité sur une alerte, valider les 7 critères :

- [ ] **Preuve reproductible** : Requête, trace ou test démontrant la faille.
- [ ] **Impact réel** : Risque concret (données, privilèges, finance, disponibilité).
- [ ] **Périmètre confirmé** : Actif ou endpoint explicitement dans le périmètre du projet.
- [ ] **Rupture de privilèges** : Franchissement avéré d'une frontière de rôle ou de tenant.
- [ ] **Unicité** : Problème distinct d'un comportement attendu ou d'un doublon déjà tracé.
- [ ] **Conséquences démontrées** : Exploitation prouvée au-delà de la simple théorie.
- [ ] **Hors bruit** : Exclusion des alertes purement informationnelles ou non vérifiées.
- [ ] **Priorisation attribuée** : constat 7/7 classé P0 (critique, bloque fusion), P1 (élevé, bloque release), P2 (planifié) ou P3 (backlog) ; constat rejeté documenté comme faux positif ou risque accepté.
- [ ] **Preuve liée au triage** : requête, trace ou test rouge référencé dans le ticket ou la PR.

---

## 6. Tests de Sécurité Automatisés en CI

- [ ] **Quatre familles couvertes** sous `tests/security/` (voir `.agent/guides/security-testing.md`) :
  - [ ] Contrôle d'accès inter-utilisateurs (BOLA/BFLA) : 403/404 sur ressource d'un autre utilisateur ou tenant, 401 sans session.
  - [ ] Validation stricte des entrées : schéma strict, champ inconnu rejeté, charges d'injection et XSS neutralisées.
  - [ ] Idempotence et intégrité : rejeu `Idempotency-Key`, concurrence, webhook rejoué, montants en unités mineures.
  - [ ] Tokens et sessions : jeton expiré ou altéré refusé, rotation/révocation, cookies `HttpOnly`, `Secure`, `SameSite`.
- [ ] **Exécution bloquante en CI** :
  - [ ] `python3 scripts/check-security-tests.py` passe sans erreur.
  - [ ] `npm run test:security` (Node.js) ou `pytest tests/security` (Python) s'exécute dans la CI et échoue la fusion en cas de test rouge.
  - [ ] Aucun test de sécurité ignoré, commenté ou supprimé pour faire passer la CI.
