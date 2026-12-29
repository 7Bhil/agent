# 0011 - Intégration Documentaire d'ARTEX (Cadre d'Usage du Pentest Autonome)

- **Date** : 2026-12-29
- **Statut** : Accepté
- **Décideurs** : 7Bhil

## Contexte et Problématique

ARTEX est un framework open-source de tests d'intrusion autonomes piloté par LLM : backend Go, console Next.js intégrée, PostgreSQL, SDK `norma`, licence AGPL-3.0. Le dépôt d'origine `Autumn-27/ARTEX` a été supprimé le 2026-10-08 après des usages abusifs documentés (CERT-EU, Microsoft, Reuters). Seuls des forks communautaires non officiels subsistent, notamment `RuoJi6/ARTEX` et `BaaRai/ARTEX`, ainsi que des archives comme `Hinln/ARTEX`.

Le kit couvre déjà le DAST en CI via Strix (ADR 0007) et le triage anti-faux-positifs (ADR 0009), mais ne fixe aucun cadre pour les plateformes autonomes de plus grande ampleur.

Trois contraintes bloquent une reprise directe : le budget de contexte borné, la pureté zéro dépendance du kit, et le risque juridique ou supply chain (fork non officiel, AGPL-3.0, usage détourné connu).

## Options Envisagées

1. **Installation et gabarit d'exécution ARTEX dans le kit** (`docker-compose`, workflow, déploiement par `install.sh`) :
   - Avantages : lancement homogène.
   - Inconvénients : stack lourde (Go, PostgreSQL, clés LLM), dépendance à un fork non maintenu officiellement, obligations AGPL-3.0, risque de mauvaise utilisation sur cibles hors périmètre.
2. **Ignorer ARTEX** :
   - Avantages : aucun ajout.
   - Inconvénients : l'agent reste sans doctrine face à un outil largement utilisé, y compris à des fins malveillantes.
3. **Intégration documentaire ciblée** :
   - Ajout d'un cadre d'usage dans `.agent/guides/security-handbook.md` et de points de contrôle dans `.agent/checklists/03-securite-applicative-et-api.md`.
   - Aucun script d'exécution, aucun déploiement, zéro dépendance ajoutée.

## Décision Retenue

Option 3 :

1. **Guide** : section 4 enrichie d'un sous-ensemble ARTEX (autorisation écrite, fork épinglé et isolé, clés LLM hors dépôt, preuves soumises à la 7-Question Gate, conformité AGPL-3.0), avec positionnement explicite face à Strix.
2. **Checklist** : section 4 de la checklist 03 complétée par les contrôles ARTEX.
3. **Évaluations** : scénario SEC-06 et contrôle `run-evals.py` vérifiant la présence du cadre dans le guide et la checklist.
4. **Hors périmètre** : aucun `docker-compose`, workflow CI, ni ajout dans `install.sh` pour ARTEX.

## Conséquences et Impacts

- **Positives** : doctrine explicite pour un outil sensible, budget de contexte maîtrisé, aucune dépendance ni exposition supply chain ajoutée au kit.
- **Négatives / Compromis** : le respect du cadre repose sur les instructions d'agent et la revue, pas sur un blocage mécanique ; aucun support outillé pour ARTEX n'est fourni.
- **Vigilance** : les forks étant communautaires et l'upstream disparu, toute utilisation réelle impose un audit et un épinglage de version. L'usage d'ARTEX reste interdit sans autorisation écrite sur les cibles.
