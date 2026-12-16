# Rapport de TP – CI/CD M1

Nom(s) : Anas Baich

Dépôt : https://github.com/anbc92/vincitasks

## Jour 1 – Contrôle des changements et premier pipeline

Au départ, le code de VinciTasks partait directement sur `main`, sans relecture ni test automatique. À la fin de ce TP, toute modification passe par une Pull Request relue et testée par un pipeline.

| Pull Request | Contenu |
|---|---|
| [#1](https://github.com/anbc92/vincitasks/pull/1) | `CODEOWNERS` et modèle de Pull Request |
| [#2](https://github.com/anbc92/vincitasks/pull/2) | Champ `priorite` et deux tests, relue par `kemia44` |
| [#3](https://github.com/anbc92/vincitasks/pull/3) | Pipeline : lint, matrice Python, cache et rapport de tests |
| [#4](https://github.com/anbc92/vincitasks/pull/4) | Test cassé volontairement puis réparé, et rapport complété |

### 1. Règles de protection choisies et justification

| Règle activée sur `main` | Risque couvert |
|---|---|
| Restrict deletions | La branche de référence ne peut pas être supprimée, même par erreur. |
| Block force pushes | Personne ne peut réécrire l'historique et faire disparaître des commits validés. |
| Require a pull request, 1 approbation | Du code jamais relu ne peut plus arriver dans `main`. |
| Dismiss stale approvals | On ne peut pas faire approuver une version, puis en pousser une autre sans nouvelle relecture. |
| Approval of the most recent push | La dernière version du code est toujours validée par quelqu'un d'autre que son auteur. |
| Require conversation resolution | Une remarque de relecture ne peut pas être ignorée avant la fusion. |
| Require status checks to pass (lint, tests 3.11 et 3.12) | Du code qui échoue au lint ou aux tests ne peut pas être fusionné, même s'il a été approuvé. Les deux incidents de production venaient de code jamais testé. |
| Require branches to be up to date | Deux PR valides séparément peuvent casser `main` une fois réunies : la PR est retestée avec la dernière version de `main`. |
| Bypass list vide | Les règles s'appliquent à tout le monde, y compris au propriétaire du dépôt. |

J'ai d'abord laissé le nombre d'approbations à 0, car GitHub n'autorise pas l'auteur d'une PR à l'approuver. La règle « Approval of the most recent push » imposait déjà l'accord d'une autre personne. J'ai ensuite passé le nombre d'approbations à 1 pour que cette exigence soit explicite.

![Règles de Pull Request sur main](docs/captures/j1-regles-pr.png)

![Les trois checks obligatoires](docs/captures/j1-checks-obligatoires.png)

Exemple de relecture : `kemia44` a approuvé la PR #2 avant sa fusion.

![PR priorite approuvée](docs/captures/j1-revue-priorite.png)

### 2. Preuve du refus de push direct

![Push direct refusé avec l'erreur GH013](docs/captures/j1-push-refuse.png)

Le commit a bien été créé sur mon PC, mais GitHub a refusé de le recevoir : `Changes must be made through a pull request`. La protection est appliquée par le serveur, donc elle ne dépend pas de la configuration de chaque développeur. J'ai ensuite annulé ce commit en local.

### 3. Fonctionnement du pipeline

Le pipeline se lance à chaque PR vers `main` et après chaque fusion.

| Choix | Raison |
|---|---|
| Job `Lint (ruff)` en premier, puis les tests avec `needs: lint` | Si le lint échoue, les tests ne sont pas lancés pour rien. |
| Matrice Python 3.11 et 3.12 | Vérifier que l'application marche sur les deux versions. |
| Rapport JUnit archivé avec `if: always()` | Garder le rapport même en cas d'échec, car c'est là qu'il est utile. |
| `permissions: contents: read` | Le pipeline peut lire le code, mais pas le modifier. |
| `concurrency` avec annulation | Un nouveau commit arrête l'exécution précédente, devenue inutile. |

### 4. Durée du pipeline avant / après cache

| Exécution | Durée totale | Détail des jobs |
|---|---|---|
| Premier pipeline, un seul job, sans cache | 12 s | `test` : 8 s |
| Pipeline final sur la PR #3 | 39 s | Lint : 11 s, Tests 3.11 : 21 s, Tests 3.12 : 12 s |
| Pipeline final sur `main` après fusion | 47 s | non relevé |

Les trois jobs au vert sur la PR #3 :

![Pipeline au vert](docs/captures/j1-pipeline-vert.png)

| Étape `pip install` | Durée |
|---|---|
| Sans cache (Python 3.12) | 3 s |
| Avec cache, premier passage (Python 3.11) | 4 s |
| Avec cache, second passage (Python 3.11) | 4 s |

Je n'observe pas de gain. Le cache évite seulement de retélécharger les paquets : pip doit quand même les installer à chaque fois, car chaque job démarre sur une machine neuve. VinciTasks a peu de dépendances, donc le téléchargement est déjà très court.

L'écart d'une seconde n'est pas significatif : les durées sont arrondies à la seconde, et la mesure sans cache a été faite sur une autre version de Python. Le cache deviendrait utile sur un projet avec des dépendances plus nombreuses ou plus lourdes.

Le pipeline final est plus long que le premier, car il fait plus de choses : trois jobs au lieu d'un, chacun sur une machine neuve, et les tests attendent la fin du lint.

### 5. Test cassé volontairement

Dans `test_health`, j'ai remplacé le statut attendu `ok` par `ko`. Le lint est resté vert, mais les tests ont échoué sur les deux versions de Python. La ligne du log qui donne la cause :

```
FAILED tests/test_tasks.py::test_health - AssertionError: assert 'ok' == 'ko'
```

**Temps pour le savoir : 38 secondes** entre le déclenchement du pipeline, à l'ouverture de la PR, et le premier job de tests en échec.

Cette durée compte pour l'équipe, car le développeur a encore sa modification en tête et peut la corriger tout de suite. Si la réponse arrivait une heure plus tard, il serait passé à autre chose, et d'autres personnes auraient pu continuer à travailler à partir d'un code cassé. Un pipeline trop lent risque aussi d'être contourné.

![Fusion de la PR #4 bloquée par les tests en échec](docs/captures/j1-pr-bloquee.png)

Les deux jobs de tests sont obligatoires (`Required`) et en échec, donc le bouton de fusion est désactivé. L'approbation manquait aussi à ce moment-là. J'ai ensuite annulé la modification avec `git revert`.

### 6. Difficultés rencontrées

- **Push refusé, erreur 403.** Git utilisait un autre compte GitHub enregistré sur mon PC. J'ai précisé le bon compte dans l'adresse du dépôt.
- **Mauvaise version de Python.** J'avais la 3.14, alors que le TP demande la 3.11 ou la 3.12. J'ai installé la 3.12 à côté et créé un environnement virtuel.
- **Erreurs d'indentation dans `routes.py`.** Des décalages au collage empêchaient Python de lire le fichier. Ruff m'a donné les lignes à corriger.
- **Une erreur que les tests n'ont pas vue.** La dernière ligne de la route d'import avait disparu, et les 6 tests passaient quand même, car aucun ne vérifie cette route. Un pipeline vert prouve seulement que ce qui est testé fonctionne.

## Jour 2 – Build, versionnement et déploiement continu

## Jour 3 – Sécurité dans le pipeline (secrets, SAST, SCA)

## Jour 4 – DAST, non-régression, performance du pipeline
