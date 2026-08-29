# Django technical test / Backend (English version first, French version below)

The objective of the exercise below is to model a database based on business specifications and to 
design a simple interface for managing bus routes, using Django admin.

To carry out the test, remember to fork this repository. Ideally, open a PR at the end.

## Evaluation criteria

- Code documentation and clarity
- Database modeling
- Django framework mastery

## Technical stack

| Name | Version |
| ------ | ------- |
| Python | 3.9 |
| Django | 4.2.16 |

- This project was created using Python 3.7. You are free to use another version, but this is the one we recommend. 
recommended.
- The database is freely selectable. The project is configured to use `sqlite` by default.

### Start the project

**The host installs a container runtime and nothing else.** No Python, no
package manager, no virtualenv is a prerequisite. Every command below runs
inside the container.

```
make up        # build if needed, start PostgreSQL + the application, wait for health
make migrate   # apply the migrations
make seed      # demo data (10 users, 5 drivers, 10 buses, 30 places)
make superuser # an account to sign in to the admin
```

`make help` lists every target.

#### What is reachable once `make up` returns

| URL | What it serves | Notes |
| --- | -------------- | ----- |
| <http://localhost:8000/admin/> | **The Django admin — the entire user-facing surface of this project.** `urls.py` routes nothing else. | Sign in with the account created by `make superuser`. The seeded users have no usable password. |
| <http://localhost:8000/admin/login/> | The sign-in page, and the container's own `HEALTHCHECK` target | Static assets are served by whitenoise from the application itself, so the admin is styled with `DEBUG=false`. |
| <http://localhost:8001/> | The documentation site (MkDocs) | Started separately with `make docs`. Not part of `make up`. |

Both ports are values, not constants: set `APP_PORT` and `DOCS_PORT` in `.env`
if something already listens on 8000 or 8001. `make up` creates `.env` from
`.env.example` on first run, so a fresh clone needs no manual preparation.

#### The gates

`make ci` is the single definition of green — `format-check`, `lint`,
`typecheck`, `check`, `migrations-check`, `coverage`, `docs-build`. Each is
also runnable alone. `make check` evaluates Django's deployment checklist
against **production** values, not against the relaxed ones the local `.env`
carries so that development works over plain http.

Scripts are available to help you quickly create data and take control of the project. 
in hand:

- `create_data`
- `create_buses`
- `create_drivers`
- `create_places`
- `create_users`

For example:

```
python manage.py create_drivers -n 5
```

## Subject

### Description

A bus trip (`BusShift`) is composed of the following elements:

- A bus: (`Bus`).
- A driver: (`Driver`).
- Between 2 and an infinite number of stops (`BusStop`).
- Departure time is determined by the time at the first stop.
- The arrival time is determined by the time at the last stop.
- The total time required to complete the journey from the departure time to the arrival time can be deducted.

The proposed project structure already includes the following models:
- Bus
- Driver
- Place
- User` (extends Django's [AbstractUser] model (https://docs.djangoproject.com/en/3.2/topics/auth/customizing/#substituting-a-custom-user-model))

### Objectives

#### Implement the `BusShift` and `BusStop` models in the existing code base

The implementation of these two models is up to you. The following business constraints 
must be respected:

- The same bus cannot be assigned to several routes at the same time, with overlapping start and end times. 
overlap.
- The same applies to drivers.

#### Provide an interface for managing bus routes

It must be possible for a user to create or modify bus routes (`BusShift`) using django's admin
interface.

**Note**: There are several ways of designing this functionality. Some may be more time-consuming
more time-consuming than others... 



### Tips

- Don't spend more than 4 hours on a subject (the aim is to evaluate your skills, not to reduce your free time to nothing ;-))
- Focus on quality and best practices.
- You can reduce the scope of the project if you're short of time. A draft response is already a good thing.
- Be ready to present the subject, justify your choices and talk about how you would have done the parts you left out.







# Test technique Django / Backend

L'objectif de l'exercice ci-dessous est de modéliser une base de données à partir de spécifications métiers et de 
concevoir une interface simple de gestion de trajets de bus, en utilisant l'admin de Django.

Pour réaliser le test, pensez à fork ce repository. Idéalement, ouvrir une PR à la fin.

## Critères d'évaluation

- Documentation et clarté du code
- Modélisation de la base de donnée
- Maîtrise du framework Django

## Stack Technique

| Nom    | Version |
| ------ | ------- |
| Python | 3.9     |
| Django | 4.2.16  |

 - Le projet à été réalisé en utilisant Python 3.7. Vous êtes libre d'utiliser une autre version mais c'est celle que 
 nous vous conseillons.
 - La base de donnée est au choix. Le projet est configuré pour utiliser `sqlite` par défaut.

### Démarrer le projet

**La machine hôte n'installe qu'un runtime de conteneur.** Ni Python, ni
gestionnaire de paquets, ni virtualenv. Toutes les commandes ci-dessous
s'exécutent dans le conteneur.

```
make up        # build si besoin, démarre PostgreSQL + l'application, attend le healthcheck
make migrate   # applique les migrations
make seed      # données de démo (10 users, 5 drivers, 10 bus, 30 lieux)
make superuser # un compte pour se connecter à l'admin
```

`make help` liste toutes les cibles.

#### Ce qui est accessible une fois `make up` terminé

| URL | Contenu | Remarques |
| --- | ------- | --------- |
| <http://localhost:8000/admin/> | **L'admin Django — toute la surface utilisateur du projet.** `urls.py` ne route rien d'autre. | Se connecter avec le compte créé par `make superuser` : les utilisateurs seedés n'ont pas de mot de passe utilisable. |
| <http://localhost:8000/admin/login/> | La page de connexion, et la cible du `HEALTHCHECK` du conteneur | Les fichiers statiques sont servis par whitenoise depuis l'application, donc l'admin reste stylé avec `DEBUG=false`. |
| <http://localhost:8001/> | Le site de documentation (MkDocs) | Démarré séparément par `make docs`, pas par `make up`. |

Les deux ports sont des valeurs, pas des constantes : ajuster `APP_PORT` et
`DOCS_PORT` dans `.env` si 8000 ou 8001 sont déjà pris. `make up` crée `.env`
depuis `.env.example` au premier lancement — un clone frais ne demande aucune
préparation manuelle.

Des scripts sont à votre disposition pour vous permettre de rapidement créer de la donnée et de prendre le projet en 
main:

 - `create_data`
 - `create_buses`
 - `create_drivers`
 - `create_places`
 - `create_users`

Par exemple:

```
python manage.py create_drivers -n 5
```

## Sujet

### Description

Un trajet en bus (`BusShift`) est composé des éléments suivants:

- Un bus: (`Bus`).
- Un chauffeur: (`Driver`).
- Entre 2 et une infinité d'arrêts (`BusStop`).
- L'heure de départ est déterminée par l'heure de passage au premier arrêt.
- L'heure d'arrivée est déterminée par l'heure de passage au dernier arrêt.
- Il est possible de déduire le temps total nécessaire pour effectuer le trajet depuis l'heure de départ et l'heure d'arrivée.

La structure de projet qui vous est proposée comprends déjà les models suivants:
 - `Bus`
 - `Driver`
 - `Place`
 - `User` (étends le model [AbstractUser de Django](https://docs.djangoproject.com/en/3.2/topics/auth/customizing/#substituting-a-custom-user-model))

### Objectifs

#### Implémenter les modèles `BusShift` and `BusStop` à la base de code existante

L'implémentation de ces deux modèles est libre et laissée à votre appréciation. Les contraintes métiers suivantes 
doivent être respectées:

 - Un même bus ne peut être assigné, en même temps, à plusieurs trajets dont les heures de début et fin se 
 chevaucheraient.
 - Il en va de même pour les chauffeurs.

#### Fournir une interface de gestion des trajets de bus

Il doit être possible, pour un utilisateur, de créer ou de modifier des trajets de bus (`BusShift`) en utilisant l'admin
de django.

**Note**: Il existe plusieurs solutions pour concevoir cette fonctionnalité. Certaines seront peut être plus couteuse
en temps que d'autres ... 

### Conseils

 - Ne passez pas plus de 4 heures sur un sujet (le but est d'évaluer vos compétences, pas de réduire votre temps libre à néant ;-))
 - Privilégier la qualité et les bonnes pratiques.
 - Vous pouvez réduire le périmètre du projet si vous manquez de temps. Une ébauche de réponse est déjà une bonne chose.
 - Soyez prêt à présenter le sujet, à justifier vos choix et à parler de comment vous auriez fait les parties que vous avez laisser de côté.
