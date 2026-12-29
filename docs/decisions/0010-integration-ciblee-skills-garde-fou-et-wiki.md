# 0010 - Intégration Ciblée des Skills d'Ingénierie, du Garde-fou Shell et du Wiki de Connaissance

- **Date** : 2026-12-29
- **Statut** : Accepté
- **Décideurs** : 7Bhil

## Contexte et Problématique

Trois sources externes ont été étudiées : `mattpocock/skills`, `garrytan/gstack` et `karpathy/llm-wiki`.
Le budget de contexte est presque saturé : `AGENTS.md` occupe 9 446 octets sur 10 240 autorisés.
Ajouter les procédures complètes dans `core/RULES.md` ferait dépasser la limite et noierait les invariants critiques.

Deux besoins restent mal couverts : une boucle de diagnostic et de TDD explicite, et un garde-fou déterministe contre les commandes shell destructives.
Le wiki persistant entre en tension avec la règle de mémoire bornée (`current-state.md` sous 40 lignes).

## Options Envisagées

1. **Reprise intégrale des trois dépôts** : import de tous les skills, hooks et guides.
   - Avantages : couverture fonctionnelle maximale.
   - Inconvénients : format lié à Claude Code, dépassement du budget, duplication avec les guides existants.
2. **Intégration ciblée par couches** :
   - Socle permanent minimal dans `core/RULES.md` avec pointeurs conditionnels.
   - Détails chargés à la demande dans les guides et checklists existants.
   - Garanties critiques mécanisées par script déterministe.
   - Wiki limité à un guide optionnel hors de `.agent/memory/`.

## Décision Retenue

Option 2 :

1. **Méthode (`mattpocock/skills`)** :
   - Section diagnostic discipliné et section TDD dans `.agent/guides/testing-strategy.md`.
   - Revue deux axes (Standards + Spec) dans `.agent/checklists/08-cycle-de-travail-et-livraison.md`.
   - Handoff compact via `current-state.md` mis à jour avant passation.
2. **Garde-fou shell et livraison (`garrytan/gstack`)** :
   - Script déterministe `scripts/guard-command.py` (blocage de `rm -rf` hors projet, `DROP TABLE`, force-push sur `main`, écritures disque critiques).
   - Interface agnostique : CLI directe ou mode `--hook` acceptant JSON (`command`, `cmd`, `tool_input.command`) ou texte brut ; chaque agent branche le script via son propre mécanisme, sans fichier propre à un éditeur dans le kit.
   - Gabarit de pull request avec preuves de test et procédure d'annulation.
3. **Base de connaissances (`karpathy/llm-wiki`)** :
   - Guide optionnel `.agent/guides/knowledge-base.md` pour les projets consommateurs.
   - Aucun fichier wiki dans `.agent/memory/` afin de préserver la mémoire bornée.
4. **Preuve** : scénarios ajoutés dans `tests/evals/agent-scenarios.md` et contrôles dans `scripts/run-evals.py` et `scripts/test-kit.sh`.

## Conséquences et Impacts

- **Positives** : budget permanent maîtrisé, procédures chargées uniquement quand la tâche le demande, blocage déterministe des commandes destructives.
- **Négatives / Compromis** : le garde-fou reste heuristique et ne remplace pas les sauvegardes ; il ne bloque pas les commandes exécutées hors du périmètre où le script est branché.
