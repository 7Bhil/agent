# Guide Optionnel : Base de Connaissances Markdown Maintenue par l'Agent

> **Source** : `karpathy/llm-wiki` (gist). Guide optionnel, à n'activer que pour un projet qui accumule de la connaissance dans le temps.

Ce guide décrit un wiki markdown persistant que l'agent compile et maintient entre les sources brutes et l'utilisateur.
Il ne remplace pas le RAG quand une recherche vectorielle est nécessaire ; il évite de redécouvrir et de reconstruire la même synthèse à chaque question.

---

## 1. Quand l'Activer

- Veille, recherche, lecture longue, documentation métier, analyses comparatives.
- Les sources s'accumulent et les mêmes questions reviennent.
- Ne pas l'activer pour un petit dépôt de code : `BRAIN.md`, `.agent/memory/`, les ADR et `git log` suffisent.

---

## 2. Séparation Stricte avec la Mémoire du Kit

| Emplacement | Rôle | Règle |
| :--- | :--- | :--- |
| `.agent/memory/` | Contexte de session et préférences | Mémoire bornée, `current-state.md` sous 40 lignes. Ne jamais y mettre le wiki. |
| `docs/decisions/` | Décisions architecturales | ADR numérotés et immuables. |
| `knowledge/raw/` | Sources brutes immuables | L'agent lit sans jamais modifier. |
| `knowledge/wiki/` | Pages markdown générées par l'agent | L'agent crée, met à jour et relie les pages. |

Le wiki vit dans un dossier dédié du projet consommateur, versionné dans Git.

---

## 3. Trois Couches

1. **Sources brutes** (`knowledge/raw/`) : articles, notes, transcriptions, données. Immuables.
2. **Wiki** (`knowledge/wiki/`) : pages entités, concepts, sources, synthèses, comparatifs. L'agent en est le seul rédacteur.
3. **Schéma** : section dédiée dans `AGENTS.md` ou fichier de conventions local qui fixe l'arborescence, le format des pages et les workflows.

---

## 4. Opérations

### 4.1 Ingest
Pour chaque source ajoutée : lire la source, écrire une page résumé, mettre à jour les pages entités et concepts liées, mettre à jour `index.md`, ajouter une entrée dans `log.md`.
Une source peut toucher une dizaine de pages. Traiter les sources une par une quand la précision prime.

### 4.2 Query
Lire `index.md`, ouvrir les pages pertinentes, répondre avec citations des pages ou des sources.
Toute réponse réutilisable (comparatif, synthèse, connexion nouvelle) est enregistrée comme nouvelle page du wiki.

### 4.3 Lint
Passage périodique pour repérer : contradictions entre pages, affirmations périmées, pages orphelines, concepts mentionnés sans page dédiée, renvois manquants, lacunes comblables par une recherche.

---

## 5. Index et Journal

- `knowledge/wiki/index.md` : catalogue par catégorie, chaque page avec lien, résumé d'une ligne et métadonnées utiles. L'agent le met à jour à chaque ingest.
- `knowledge/wiki/log.md` : journal chronologique en ajout seul. Format d'entrée : `## [AAAA-MM-JJ] ingest | Titre de la source`. Parsable avec `grep "^## \[" log.md | tail -5`.

---

## 6. Format de Page Recommandé

```markdown
---
titre: Nom du concept
type: concept
sources: [source-1, source-2]
maj: AAAA-MM-JJ
---

# Nom du concept

Résumé factuel en quelques phrases.

## Points clés
- ...

## Contradictions et limites
- ...

## Liens
- [Page liée](../wiki/page-liee.md)
```

---

## 7. Garde-fous

- Ne jamais écrire dans `knowledge/raw/`.
- Chaque affirmation importante cite sa source ou sa page.
- Ne pas dupliquer `git log` dans `log.md` : le journal ne concerne que le wiki.
- Signaler une contradiction au lieu de l'effacer silencieusement.
- Le wiki reste optionnel : l'installateur du kit ne le crée pas par défaut.
