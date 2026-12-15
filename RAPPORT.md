# Rapport de TP – CI/CD M1

Nom(s) : Anas Baich
Dépôt : https://github.com/anbc92/vincitasks

## Jour 1 – Contrôle des changements et premier pipeline

### Règles de protection choisies et justification

| Règle activée sur `main` | Risque couvert |
|---|---|
| Restrict deletions | Suppression de la branche principale, par erreur ou volontairement |
| Block force pushes | Réécriture de l'historique et perte de commits déjà validés |
| Require a pull request (1 approbation) | Code mis dans `main` sans relecture, comme pour les deux incidents de production |
| Dismiss stale approvals | Code ajouté après l'approbation et donc jamais relu |
| Require conversation resolution | Fusion alors qu'une remarque n'a pas été traitée |
| Bypass list vide | Contournement des règles, même par le propriétaire du dépôt |

### Preuve du refus de push direct

![Push direct refusé avec l'erreur GH013](docs/captures/j1-push-refuse.png)

Le commit a été créé en local, mais GitHub a refusé le push : toute modification de `main` doit passer par une Pull Request.

### Pipeline

Le pipeline se lance à chaque PR vers `main` :

- un job `Lint (ruff)` ;
- un job de tests qui attend le lint (`needs`) et tourne sur Python 3.11 et 3.12 ;
- le rapport JUnit est conservé même si les tests échouent ;
- le pipeline a seulement le droit de lire le code (`contents: read`).

### Durée du pipeline avant / après cache

| Mesure | Durée |
|---|---|
| Job complet, premier pipeline | à compléter |
| `pip install` sans cache | à compléter |
| `pip install` avec cache, premier passage | à compléter |
| `pip install` avec cache, second passage | à compléter |

### Test cassé volontairement

À compléter.

### Difficultés rencontrées

- Push refusé (erreur 403) : Git utilisait un autre compte GitHub enregistré sur le PC. Résolu en précisant le compte dans l'adresse du dépôt.
- Python 3.14 était installé alors que le TP demande 3.11 ou 3.12. Résolu en installant la 3.12 à côté, avec un environnement virtuel.
- Erreurs d'indentation et fin de fichier perdue dans `routes.py`. Ruff les a signalées, mais pas la disparition du `return` de la route d'import, car aucun test ne la couvre.

## Jour 2 – Build, versionnement et déploiement continu

## Jour 3 – Sécurité dans le pipeline (secrets, SAST, SCA)

## Jour 4 – DAST, non-régression, performance du pipeline
