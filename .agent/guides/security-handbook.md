# Guide de Sécurité Offensive & Défensive pour Agents

> **Sources de référence condensées** : `references/Top10`, `references/API-Security`, `references/ASVS`, `references/CheatSheetSeries`.

Ce guide regroupe les règles non négociables qu'un agent senior doit appliquer pour chaque ligne de code touchant aux données, à l'authentification ou aux APIs.

---

## 1. Top Vulnérabilités & Patrons de Défense (Do & Don't)

### API1:2023 / A01:2021 - BOLA / IDOR (Broken Object Level Authorization)
L'attaquant manipule l'ID d'un objet dans une requête (`/api/invoices/1042`) pour accéder aux données d'un tiers.

* **DON'T (Vulnérable)** :
```typescript
//  FAUX : Vérifie que l'utilisateur est connecté, mais pas propriétaire de la facture !
app.get('/api/invoices/:id', authenticateToken, async (req, res) => {
  const invoice = await prisma.invoice.findUnique({ where: { id: req.params.id } });
  if (!invoice) return res.status(404).json({ error: 'Not found' });
  return res.json(invoice);
});
```

* **DO (Sécurisé - Scoping obligatoire)** :
```typescript
//  VRAI : L'accès est restreint par l'organisation ou l'identifiant du token authentifié
app.get('/api/invoices/:id', authenticateToken, async (req, res) => {
  const invoice = await prisma.invoice.findFirst({
    where: {
      id: req.params.id,
      tenantId: req.user.tenantId, // Scoping strict au tenant de la session
    },
  });
  if (!invoice) return res.status(404).json({ error: 'Invoice not found' });
  return res.json(invoice);
});
```

---

### A03:2021 - Injection (SQL, NoSQL, Commande OS)
Concaténer ou interpoler des variables non fiables dans une requête ou une commande système.

* **DON'T (Vulnérable)** :
```typescript
//  FAUX : Injection SQL triviale
const users = await db.query(`SELECT * FROM users WHERE email = '${req.body.email}'`);

//  FAUX : Exécution shell avec entrée non assainie
exec(`convert ${req.body.filename} output.png`);
```

* **DO (Sécurisé - Paramétrage strict & APIs sans shell)** :
```typescript
//  VRAI : Requête paramétrée préparée
const users = await db.query('SELECT * FROM users WHERE email = $1', [req.body.email]);

//  VRAI : Pas de sous-shell bash, passage d'arguments isolés
execFile('convert', [validatedFilename, 'output.png']);
```

---

### API3:2023 - Broken Object Property Level Authorization (Mass Assignment)
Permettre à un client de modifier des champs internes sensibles (`isAdmin`, `role`, `balance`, `verified`).

* **DON'T (Vulnérable)** :
```typescript
//  FAUX : Injection directe du body sans whitelist
await prisma.user.update({
  where: { id: req.user.id },
  data: req.body, // L'attaquant injecte { role: 'ADMIN' }
});
```

* **DO (Sécurisé - Validation stricte par schéma DTO)** :
```typescript
//  VRAI : Seuls les champs explicitement autorisés sont extraits
const UpdateProfileSchema = z.object({
  displayName: z.string().trim().min(2).max(50),
  bio: z.string().max(280).optional(),
}).strict(); // Rejette toute propriété supplémentaire

const payload = UpdateProfileSchema.parse(req.body);
await prisma.user.update({
  where: { id: req.user.id },
  data: payload,
});
```

---

### A10:2021 / API7:2023 - SSRF (Server-Side Request Forgery)
Le serveur effectue un appel HTTP vers une URL fournie par l'utilisateur sans validation d'IP interne (accès possible aux métadonnées cloud `169.254.169.254` ou réseaux internes `10.0.0.0/8`, `127.0.0.1`).

* **DO (Sécurisé)** :
```typescript
//  VRAI : Valider le protocole et bannir les plages IP privées/locales
import ipaddr from 'ipaddr.js';
import dns from 'node:dns/promises';

async function validateSafeUrl(rawUrl: string): Promise<URL> {
  const url = new URL(rawUrl);
  if (!['http:', 'https:'].includes(url.protocol)) {
    throw new ValidationError('Protocole non autorisé');
  }
  const { address } = await dns.lookup(url.hostname);
  const parsed = ipaddr.parse(address);
  if (parsed.range() !== 'unicast') {
    throw new SecurityError('Accès réseau privé ou interne interdit');
  }
  return url;
}
```

---

## 2. En-têtes HTTP de Sécurité Obligatoires (Helmet & CORS)

```typescript
import helmet from 'helmet';
import cors from 'cors';

// 1. Headers de sécurité stricts
app.use(helmet({
  contentSecurityPolicy: {
    directives: {
      defaultSrc: ["'self'"],
      scriptSrc: ["'self'"],
      objectSrc: ["'none'"],
      frameAncestors: ["'none'"], // Anti-Clickjacking
      upgradeInsecureRequests: [],
    },
  },
  crossOriginEmbedderPolicy: true,
  hsts: { maxAge: 31536000, includeSubDomains: true, preload: true },
}));

// 2. CORS restrictif : pas d'étoile (*) en production
app.use(cors({
  origin: process.env.ALLOWED_ORIGINS?.split(',') ?? 'https://app.monprojet.com',
  credentials: true,
  methods: ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'],
  allowedHeaders: ['Content-Type', 'Authorization'],
}));
```

---

## 3. Stockage Sécurisé des Mots de Passe & Sessions

- **Hashage des mots de passe** : Utiliser exclusivement `argon2id` (ou `bcrypt` avec un coût >= 12). Ne jamais utiliser SHA-256, SHA-512 ou MD5 sans salage/itération lente.
- **Cookies de Session** :
  ```typescript
  res.cookie('token', token, {
    httpOnly: true,  // Protège contre le vol via XSS
    secure: true,    // HTTPS uniquement
    sameSite: 'lax', // Protection CSRF
    maxAge: 3600000, // 1 heure
  });
  ```
- **Gestion des Secrets** : Valider toutes les variables d'environnement critiques au démarrage de l'application via un schéma (ex: `zod` ou `envalid`) et planter immédiatement si une variable manque (*Fail Fast*).

---

## 4. Tests d'Intrusion Dynamiques par Agents (Strix et ARTEX)

En complément des analyses statiques (Semgrep, linters) qui analysent le code source à froid, un agent d'ingénierie senior intègre des tests d'intrusion dynamiques (DAST) via **Strix** :

1. **Reconnaissance et exploitation réelle (PoC)** :
   - Strix exécute des agents autonomes pour cartographier la surface d'attaque et valider concrètement l'exploitabilité des failles (BOLA, injection, CSRF) via des Proofs-of-Concept exécutables.
2. **Exécution dans le cycle CI/CD (`.github/workflows/strix-security.yml`)** :
   - Exécution ciblée sur le différentiel (`--scope-mode diff`) lors de chaque pull request.
   - Isolation stricte des tests dans des environnements conteneurisés éphémères.
3. **Traitement prioritaire** :
   - Tout rapport généré sous `agent_runs/` avec une vulnérabilité confirmée doit être résolu avant la fusion du code sur `developp`.

### 4.1 Cadre d'Usage d'ARTEX (Pentest Autonome Étendu)

**ARTEX** (`Autumn-27/ARTEX`, supprimé le 2026-10-08 ; forks communautaires) est une plateforme de tests d'intrusion autonomes pilotée par LLM : backend Go, console Next.js intégrée, PostgreSQL, SDK `norma`, licence AGPL-3.0. Il n'est ni installé, ni déployé par `install.sh`.

Conditions non négociables avant tout usage :

1. **Autorisation écrite** : mandat explicite du propriétaire des cibles, périmètre (domaines, IP, plages horaires, exclusions) consigné dans le dossier d'audit. Aucune cible tierce n'est autorisée.
2. **Source épinglée et isolée** : l'upstream officiel n'existe plus. Utiliser un fork identifié avec un commit ou un digest d'image épinglé, audité, exécuté dans un environnement jetable dont le réseau est restreint au périmètre.
3. **Clés LLM hors dépôt** : fournisseur de modèle configuré par variables d'environnement, jamais commité, avec budget d'appels plafonné.
4. **Preuves et triage** : chaque constat (requête HTTP, réponse, capture) passe la 7-Question Gate (section 5) avant ouverture de ticket ou correction. Un constat sans preuve reproductible est rejeté.
5. **Conformité AGPL-3.0** : toute redistribution ou intégration dans un produit distribué respecte les obligations copyleft du fork utilisé.

**Positionnement** : Strix reste l'outil par défaut pour un contrôle différentiel léger en CI sur une pull request. ARTEX s'envisage pour des audits étendus et encadrés (reconnaissance, surface web, campagnes multi-étapes) avec mandat écrit.

---

## 5. Protocole d'Audit & Validation Anti-Faux-Positifs (7-Question Gate)

Inspiré des méthodologies d'audit offensif structuré (type Claude-BugHunter), ce protocole évite le bruit, les alertes théoriques et les faux positifs lors des revues de sécurité.

### Cycle d'audit en 5 phases
1. **Recon** : Identifier les points d'entrée exposés (routes HTTP, webhooks, tâches planifiées, services tiers).
2. **Map & Rank** : Cartographier les paramètres critiques, les frontières d'authentification et les actifs à fort enjeu (paiement, PII, administration).
3. **Hunt** : Tester systématiquement les classes de failles prioritaires (BOLA/IDOR, injections, Mass Assignment, SSRF, OAuth/JWT).
4. **Validate** : Soumettre chaque constat à la *7-Question Gate* ci-dessous.
5. **Report & Fix** : Documenter la preuve reproductible (requête, trace ou test unitaire) et appliquer le correctif.

### La 7-Question Gate (Filtre de triage obligatoire)
Avant de déclarer une vulnérabilité bloquante ou d'ouvrir un ticket de sécurité, le constat doit passer les 7 vérifications suivantes :

1. **Preuve reproductible** : Existe-t-il une requête HTTP, un appel de fonction ou un test automatisé démontrant le comportement ?
2. **Impact réel** : La faille correspond-elle à un risque concret (fuite de données, élévation de privilèges, perte financière, déni de service) ?
3. **Périmètre confirmé** : L'actif, le service ou l'endpoint concerné fait-il partie du périmètre applicatif maîtrisé ?
4. **Rupture de frontière de privilèges** : L'exploitation franchit-elle réellement une frontière d'autorisation entre deux rôles ou tenants distincts ?
5. **Unicité** : Le problème est-il distinct d'un comportement documenté, d'un risque déjà accepté ou d'un doublon connu ?
6. **Conséquences démontrées** : L'impact est-il prouvé au-delà d'une simple hypothèse théorique ?
7. **Hors bruit informationnel** : Le constat évite-t-il les alertes de faible valeur sans vecteur d'exploitation (ex: en-tête mineur isolé, sortie brute de scanner non vérifiée) ?

### Verdict de triage
- **7/7 validés** : Vulnérabilité confirmée. Créer le test de régression et corriger avant fusion.
- **Un critère échoue** : Rejeter le constat (faux positif ou hors périmètre) pour ne pas bloquer la livraison.
- **Cas limite** : Escalader en revue humaine rapide pour décision go/no-go.

### Sources et boucle de triage unifiée
Tous les signaux de sécurité convergent vers la même boucle :

1. **Collecte** : règles Semgrep (`.semgrep.yml`), tests de sécurité (`tests/security/`), audit de dépendances, Gitleaks, Strix/ARTEX si activés, revue manuelle.
2. **Reproduction** : confirmer le constat par une requête, une trace ou un test rouge local avant toute correction.
3. **7-Question Gate** : appliquer les 7 critères sans exception ; un échec classe le constat en faux positif, hors périmètre ou risque accepté documenté.
4. **Priorisation** : attribuer une priorité P0 à P3 au constat validé selon la matrice ci-dessous.
5. **Correction et preuve** : corriger la cause racine, ajouter un test de régression dans `tests/security/`, relancer Semgrep, le vérificateur `scripts/check-security-tests.py` et la CI.
6. **Clôture** : tracer la règle ou le test d'origine, la décision de triage et le commit de correction.

### Priorisation des constats validés (7/7)

| Priorité | Critères | Délai et action |
| :--- | :--- | :--- |
| **P0 Critique** | BOLA/BFLA exploitable, contournement d'authentification ou de session, webhook forgeable, secret exposé, écriture financière arbitraire | Corrige avant fusion ; bloque la release |
| **P1 Élevée** | Validation d'entrée manquante exploitable, SSRF/injection avec impact démontré, idempotence absente sur paiement ou webhook | Corrige avant release |
| **P2 Moyenne** | Impact conditionné à un prérequis ou défense en profondeur incomplète | Ticket planifié avec échéance |
| **P3 Faible** | Durcissement, information sans vecteur d'exploitation démontré | Backlog |

Références opérationnelles : `.agent/guides/attack-surface-audit.md` (cartographie), `.agent/guides/security-testing.md` (tests obligatoires), `.agent/checklists/03-securite-applicative-et-api.md`.
