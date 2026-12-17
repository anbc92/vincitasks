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

Chaque fusion dans `main` produit maintenant une image Docker versionnée. Elle est déployée automatiquement en recette, puis en production après approbation, et un retour arrière est possible à tout moment.

| Pull Request | Contenu |
|---|---|
| [#6](https://github.com/anbc92/vincitasks/pull/6) | Dockerfile et publication de l'image sur GHCR |
| [#7](https://github.com/anbc92/vincitasks/pull/7) | Déploiement en recette et en production, release et retour arrière |

### 1. Image Docker

| Choix | Raison |
|---|---|
| Multi-stage | L'image finale contient seulement les dépendances installées et le code. |
| `requirements.txt` copié avant le code | Si seul le code change, Docker réutilise les dépendances déjà installées. |
| Utilisateur non root (UID 10001) | Une personne qui pirate l'application n'est pas administrateur du conteneur. |
| `gunicorn` | Le serveur de développement de Flask n'est pas fait pour la production. |
| `HEALTHCHECK` en Python | `curl` n'est pas installé dans l'image `slim`. |

![Réponse de /health et utilisateur non root](docs/captures/j2-test-local.png)

**Comparaison des tailles**

| Image de base | Place sur le disque | Taille compressée |
|---|---|---|
| `python:3.12` (complète) | 1,64 Go | 422 Mo |
| `python:3.12-slim` | 196 Mo | 47,4 Mo |

![Taille des deux images](docs/captures/j2-tailles-images.png)

L'image `slim` est environ 8 fois plus légère. Elle se télécharge plus vite à chaque déploiement, et elle contient moins d'outils inutiles, donc moins de failles possibles.

### 2. Publication et différence entre tag et digest

![Image publiée sur GHCR](docs/captures/j2-ghcr.png)

Digest de l'image `1.0.0` :

```
sha256:ef8ec6c6025d51c7510335f3da15281ac81d8ea54f67a57b2bf074bc7d779fa1
```

Un tag est une étiquette lisible, mais on peut la déplacer vers une autre image. Un digest est l'empreinte du contenu de l'image : s'il est identique, c'est exactement la même image.

Je l'ai constaté avec le tag `sha-1040016` : posé une première fois à la fusion de la PR #6, il a été déplacé sur l'image de la `1.0.0`, construite à partir du même commit. C'est pour cela que le pipeline déploie par digest.

### 3. Droits de chaque job

| Job | Permissions |
|---|---|
| `image` | `contents: read`, `packages: write` |
| `deploy-recette` et `deploy-production` | `contents: read`, `packages: read` |
| `release` | `contents: write` |
| `rollback` | `contents: read`, `packages: read` |

Par défaut, les workflows de déploiement n'ont aucun droit (`permissions: {}`). Aucun secret n'est écrit dans le code : la connexion à GHCR utilise le `GITHUB_TOKEN`, un jeton temporaire fourni par GitHub.

### 4. Déploiement en recette puis en production

| Environnement | Règles |
|---|---|
| `recette` | Déploiement automatique, depuis `main` et les tags `v*` |
| `production` | Approbation obligatoire, sans contournement par l'administrateur, depuis `main` et les tags `v*` |

Comme je travaille seul, c'est moi qui approuve la production. En équipe, une autre personne devrait le faire, avec `Prevent self-review` activé.

![Attente d'approbation pour la production](docs/captures/j2-attente-approbation.png)

![Résumé du déploiement en production](docs/captures/j2-resume-deploiement.png)

Le test de fumée appelle `/health` et compare la version reçue à la version attendue. Il détecte donc une application qui ne démarre pas, mais aussi une mauvaise version déployée.

### 5. Version 1.1.0

![Pipeline complet de la version 1.1.0](docs/captures/j2-pipeline-v110.png)

![Release v1.1.0](docs/captures/j2-release.png)

L'ajout du champ `priorite` est un incrément **mineur**, car c'est une nouvelle fonctionnalité compatible avec l'existant : une tâche créée sans priorité reçoit la valeur `normale`, donc les clients actuels n'ont rien à changer. Un correctif (`1.0.1`) ne ferait que réparer un bug, et un incrément majeur (`2.0.0`) annoncerait une rupture.

Une limite à signaler : le champ `priorite` était déjà dans `main` quand j'ai posé le tag `v1.0.0`. Le code de l'application est donc le même dans les deux versions, et la différence entre les deux tags porte sur la chaîne de déploiement.

### 6. Exercice d'incident

| Moment | Heure (UTC) |
|---|---|
| Décision de revenir à la `1.0.0` | 08:06:33 |
| Test de fumée réussi | 08:08:09 |
| **Temps de restauration** | **1 min 36 s** |

![Résumé du retour arrière](docs/captures/j2-retour-arriere.png)

| Étape | Durée approximative |
|---|---|
| Ouvrir GitHub et lancer le workflow | 40 s |
| Attente de l'approbation | 43 s |
| Exécution du job | 13 s |

Le pipeline lui-même est rapide : plus de 85 % du temps vient des actions humaines. Cette mesure ne compte pas le délai pour découvrir la panne.

Deux idées pour le réduire :

1. **Retour arrière automatique** : surveiller `/health` après la mise en production et relancer seul la version précédente en cas d'échec. On supprime le temps de décision et de lancement.
2. **Procédure d'urgence prête** : une fiche avec le lien direct et la dernière version stable, et plusieurs personnes autorisées à approuver, pour ne pas attendre quelqu'un.

### 7. Difficultés rencontrées

- **`curl` sous PowerShell.** La commande y désigne un autre outil. J'ai utilisé `curl.exe`.
- **Commit refusé.** J'ai lancé `git add` avant d'avoir créé `cd.yml`, donc Git n'a rien enregistré. Je vérifie maintenant `git status` avant chaque commit.
- **Mauvais compte avec `gh`.** L'outil était connecté à mon autre compte GitHub. J'ai lancé le retour arrière depuis le site.

## Jour 3 – Sécurité dans le pipeline (secrets, SAST, SCA)

### 1. Inventaire des secrets

| Fichier et ligne | Règle gitleaks | Vrai secret ou faux positif ? | Justification |
|---|---|---|---|
| `app/config.py`, ligne 10 (`STORAGE_SECRET_ACCESS_KEY`) | `generic-api-key` | Vrai secret | Clé d'accès à un stockage, écrite en clair et présente depuis le premier commit |
| `app/config.py`, ligne 8 (`SECRET_KEY`) | Non détecté | Vrai secret | Sert à signer les sessions Flask, trouvé par Bandit (B105) |
| `app/config.py`, ligne 9 (`STORAGE_ACCESS_KEY_ID`) | Non détecté | Vrai secret | Identifiant associé à la clé de stockage, trouvé seulement en relisant le code |

Ces valeurs sont fictives, mais je les traite comme de vrais secrets.

gitleaks et Bandit ne trouvent pas la même chose. gitleaks cherche des valeurs qui ressemblent à une clé, dans tout l'historique Git. Il a raté `SECRET_KEY`, composée de mots courants, et `STORAGE_ACCESS_KEY_ID`, qui ne respecte pas le format exact d'une clé AWS. Bandit regarde les noms de variables comme `SECRET`, mais seulement dans le code Python actuel. Les deux outils se complètent, et une relecture humaine reste nécessaire.

### 2. Procédure en cas de fuite d'un secret

1. **Révoquer le secret immédiatement**, et au plus tard sous 24 heures (règle R1). Tant qu'il est valide, le supprimer du code ne protège de rien.
2. **Prévenir** le RSSI, le responsable de l'application et l'équipe.
3. **Créer un nouveau secret**, stocké dans un gestionnaire de secrets, puis redéployer l'application.
4. **Vérifier les usages frauduleux** : consulter les journaux d'accès depuis la date du premier commit exposé, et chercher des adresses IP, des horaires ou des actions inhabituels.
5. **Retirer le secret du code** et ajouter un contrôle automatique pour que cela ne se reproduise pas.
6. **Documenter l'incident** : cause, durée d'exposition, actions menées.

**Faut-il réécrire l'historique Git ?**

- Avantage : le secret n'est plus visible dans le dépôt pour les nouveaux lecteurs.
- Risques : les identifiants des commits changent, chaque développeur doit récupérer le dépôt à nouveau, et il faut désactiver la protection contre les push forcés.
- Ce que cela ne résout pas : les copies déjà faites (clones, forks, caches) contiennent toujours le secret.

Je ne réécris donc pas l'historique ici. Une fois le secret révoqué, sa présence dans l'historique n'est plus dangereuse.

## Jour 4 – DAST, non-régression, performance du pipeline
