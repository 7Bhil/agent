# Guide d'Audit de Surface d'Attaque

> Guide à charger avant d'écrire du code sur une fonctionnalité exposée ou avant une release.

Ce protocole produit un artefact versionné, `docs/security/attack-surface.md`, qui cartographie ce qui est exposé, qui peut y accéder, quelles données circulent et quelles hypothèses de confiance restent à vérifier. Il complète `.agent/guides/security-handbook.md` et la checklist 03.

---

## 1. Déclencheurs

Exécuter l'audit dans deux situations :

1. **Avant d'écrire du code** : toute fonctionnalité ajoutant une route HTTP, un webhook, un rôle, un paiement, un import de fichier, un accès multi-tenant ou une intégration tierce.
2. **Avant une release** : release majeure, changement d'authentification, de modèle de rôles, de réseau ou de fournisseur externe.

L'artefact est mis à jour de façon incrémentale dans chaque PR qui touche un point d'entrée.

---

## 2. Protocole en 6 étapes

### Étape 1 : Inventaire des actifs et points d'entrée

Lister tout ce qui est joignable depuis l'extérieur ou depuis un autre service : routes HTTP, GraphQL, WebSockets, webhooks, files d'attente, tâches planifiées, CLI admin, buckets et URLs signées.

| Actif | Type | Exposition | Données sensibles | Propriétaire |
| :--- | :--- | :--- | :--- | :--- |
| `/api/invoices/:id` | HTTP | Public authentifié | Factures, PII | Équipe facturation |

### Étape 2 : Cartographie des endpoints

Pour chaque point d'entrée, documenter le contrat réel, pas seulement le code nominal.

| Méthode | Route | Authn | Rôle autorisé | Règle de propriété | Entrée validée | Effets de bord |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| GET | `/api/invoices/:id` | JWT | `member`, `admin` | `invoice.orgId == user.orgId` | Schéma strict | Lecture seule |
| POST | `/api/payments` | JWT | `member` | `order.userId == user.id` | Montant en unités mineures | Écriture grand livre |

Contrôles attendus à cette étape :
- Toute route paramétrée par un identifiant possède une règle de propriété explicite (anti-BOLA).
- Chaque rôle autorisé est nommé ; l'absence de rôle déclenche un refus par défaut.
- Les champs acceptés sont listés et les champs internes (`role`, `tenantId`, `balance`) sont interdits en entrée.

### Étape 3 : Matrice des rôles et des permissions

Construire une matrice rôle x action. Vérifier qu'un utilisateur ne peut pas franchir une frontière de rôle ou de tenant.

| Action | Anonyme | Utilisateur | Admin tenant | Super-admin | Règle de propriété |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Lire une facture | Refus | Oui | Oui | Oui | Même `orgId` |
| Modifier un rôle | Refus | Refus | Oui | Oui | Jamais son propre rôle |

### Étape 4 : Flux de données et frontières de confiance

Décrire chaque flux : navigateur -> API -> base -> service tiers, en notant ce qui traverse une frontière de confiance.

| Flux | Source | Destination | Données | Authentification | Chiffrement | Validation |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Paiement | Client | API | Montant, clé d'idempotence | JWT | HTTPS | Schéma strict |
| Webhook | PSP | API | Événement signé | Signature HMAC | HTTPS | Signature + horodatage |

Points de vigilance :
- Webhooks : vérification de signature sur le corps brut, tolérance d'horodatage, protection contre le rejeu, traitement idempotent.
- Paiements : montants en unités mineures entières, écriture en grand livre, clé d'idempotence obligatoire.
- SSRF : toute URL fournie par l'utilisateur passe par une liste blanche et un filtrage des plages privées.
- Secrets : clés et jetons exclusivement en variables d'environnement ou coffre-fort.

### Étape 5 : Hypothèses de confiance et menaces

Formuler explicitement chaque hypothèse de confiance, puis la remettre en cause.

| Hypothèse de confiance | Menace si fausse | Vérification | Statut |
| :--- | :--- | :--- | :--- |
| Le JWT est toujours vérifié avant le service | Accès direct aux données | Middleware global + test 401 | Confirmé |
| Le webhook provient du PSP | Écriture frauduleuse | Signature + test signature invalide | À corriger |
| Le montant envoyé par le client est fiable | Sous-facturation | Recalcul serveur depuis le catalogue | À vérifier |

Chaque hypothèse non vérifiée devient une tâche de correction ou un risque consigné avec décision explicite.

### Étape 6 : Validation et sortie

- Ajouter ou mettre à jour les tests de sécurité couvrant chaque contrôle (voir `.agent/guides/security-testing.md`).
- Vérifier les règles Semgrep applicables dans `.semgrep.yml`.
- Soumettre chaque constat à la 7-Question Gate (`.agent/guides/security-handbook.md`, section 5) avant ticket ou correction.
- Consigner les écarts acceptés (risque faible, hors périmètre, reporté) dans l'artefact avec justification.

---

## 3. Portes de sortie (Definition of Done)

L'audit est terminé lorsque :

- chaque endpoint figure dans le tableau avec authn, rôle, propriété et validation ;
- chaque rôle a été testé face à au moins une tentative de franchissement ;
- chaque flux externe est rattaché à une frontière de confiance et à un contrôle ;
- chaque hypothèse de confiance est marquée Confirmé, À corriger ou Accepté avec justification ;
- les tests de sécurité correspondants existent et passent en CI ;
- aucun constat 7/7 ne reste sans correctif bloquant.

---

## 4. Trame de l'artefact

```markdown
# Surface d'Attaque - <projet / date / version>

## 1. Périmètre
- Composants inclus :
- Composants exclus :

## 2. Points d'entrée et endpoints
| Méthode | Route | Authn | Rôle | Propriété | Validation | Effets |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |

## 3. Rôles et permissions
| Action | Rôle | Propriétaire attendu | Test associé |
| :--- | :--- | :--- | :--- |

## 4. Flux de données et frontières de confiance
| Flux | Source -> Destination | Données | Contrôle | Contrepartie |
| :--- | :--- | :--- | :--- | :--- |

## 5. Hypothèses de confiance
| Hypothèse | Menace | Vérification | Statut |
| :--- | :--- | :--- | :--- |

## 6. Risques acceptés
| Constat | Justification | Décideur | Date de revue |
| :--- | :--- | :--- | :--- |
```
