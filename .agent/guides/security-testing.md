# Guide de Tests de Sécurité Obligatoires

> Guide à charger lors de l'écriture de routes, d'authentification, de paiements, de webhooks ou avant une release.

Chaque comportement exposé dispose de tests de sécurité automatisés exécutés en CI. Un test de sécurité en échec bloque la fusion. Ces tests fournissent la preuve reproductible exigée par la 7-Question Gate.

---

## 1. Quatre familles obligatoires

| Famille | Cas minimums | Assertions attendues |
| :--- | :--- | :--- |
| Contrôle d'accès inter-utilisateurs (BOLA/BFLA) | Utilisateur A sur ressource de B (lire, modifier, supprimer) ; anonyme ; rôle insuffisant | 403 ou 404, aucune donnée de B retournée ; 401 sans session ; élévation de rôle refusée |
| Validation stricte des entrées | JSON malformé, champ inconnu, type incorrect, charge injectable (SQL/NoSQL), XSS, taille excessive | 400/413 avec schéma strict ; champ inconnu rejeté ; payload inoffensif stocké ou rejeté |
| Idempotence et intégrité | Rejeu de la même `Idempotency-Key`, requêtes concurrentes, webhook rejoué, montant recalculé | Une seule écriture, même réponse au rejeu, montant en unités mineures entières, déduplication webhook |
| Tokens et sessions | JWT expiré, signature altérée, algorithme interdit, refresh réutilisé, logout, cookies | 401 sur jeton invalide ; rotation et révocation effectives ; cookies `HttpOnly`, `Secure`, `SameSite` |

Une famille est couverte dès qu'au moins un test exécutable la cible de façon nommée et reproductible. Couvrir aussi les cas d'erreur et les cas limites, pas seulement le chemin nominal.

---

## 2. Convention de placement et d'exécution

- **Emplacement** : `tests/security/` pour les tests dédiés, ou fichiers `*.security.test.*` / `*.security.spec.*`.
- **Node.js / TypeScript** : déclarer le script bloquant dans `package.json` :
  ```json
  {
    "scripts": {
      "test:security": "vitest run tests/security"
    }
  }
  ```
- **Python** : placer les tests sous `tests/security/` et les exécuter avec `pytest tests/security`.
- **Vérification du socle** : `python3 scripts/check-security-tests.py` échoue si une famille manque ou si le point d'exécution CI est absent pour une application Node.js.
- **CI** : les gabarits `.github/workflows/ci.yml` et `.gitlab-ci.yml` exécutent le vérificateur puis les tests de sécurité. Aucun test ignoré (`skip`, `xfail`) n'est accepté pour faire passer la CI.

---

## 3. Squelettes de tests

### 3.1 Contrôle d'accès inter-utilisateurs (TypeScript)

```typescript
import { describe, it, expect } from 'vitest';
import request from 'supertest';
import { app } from '../src/app';
import { createUser, createInvoice, signToken } from './helpers';

describe('SECURITY access control inter-utilisateurs (BOLA)', () => {
  it('refuse un utilisateur A qui lit la facture de B', async () => {
    const alice = await createUser({ orgId: 'org-a' });
    const bob = await createUser({ orgId: 'org-b' });
    const invoice = await createInvoice({ orgId: bob.orgId });

    const res = await request(app)
      .get(`/api/invoices/${invoice.id}`)
      .set('Authorization', `Bearer ${signToken(alice)}`);

    expect(res.status).toBe(404);
    expect(res.body).not.toHaveProperty('id');
  });
});
```

### 3.2 Validation stricte, idempotence et session (Python / pytest)

```python
import pytest
from fastapi.testclient import TestClient

def test_security_validation_interdit_champ_inconnu(client: TestClient, token_member: str):
    res = client.post(
        "/api/payments",
        json={"amountCents": 1000, "role": "admin"},
        headers={"Authorization": f"Bearer {token_member}"},
    )
    assert res.status_code == 400

def test_security_idempotence_rejoue_meme_reponse(client: TestClient, token_member: str):
    headers = {"Authorization": f"Bearer {token_member}", "Idempotency-Key": "k-1"}
    payload = {"amountCents": 1000}
    first = client.post("/api/payments", json=payload, headers=headers)
    second = client.post("/api/payments", json=payload, headers=headers)
    assert first.status_code == second.status_code == 201
    assert first.json()["id"] == second.json()["id"]

def test_security_session_refuse_jeton_expire(client: TestClient, token_expired: str):
    res = client.get("/api/me", headers={"Authorization": f"Bearer {token_expired}"})
    assert res.status_code == 401
```

---

## 4. Anti-patterns proscrits

- Tester le contrôle d'accès avec un seul utilisateur ou sans vérifier la fuite de données.
- Mocker le middleware d'authentification ou l'ORM au point de ne plus tester l'autorisation réelle.
- Confondre 403 et 404 sans vérifier que la réponse ne contient aucune donnée de la ressource protégée.
- Utiliser des montants flottants ou des jeux de données de production non anonymisés.
- Supprimer, ignorer ou assouplir un test de sécurité pour faire passer la CI.
- Consigner un secret réel dans un snapshot ou un journal de test.

---

## 5. Boucle de correction et triage

1. Le test rouge reproduit le constat avant le correctif.
2. Le correctif minimal traite la cause racine.
3. Le test passe et reste en régression dans `tests/security/`.
4. Le constat est validé par la 7-Question Gate et priorisé selon la matrice de `.agent/guides/security-handbook.md` (section 5).
5. Semgrep, le vérificateur de tests de sécurité et la suite complète sont relancés en CI.
