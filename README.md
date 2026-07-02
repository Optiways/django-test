# Solution — Padam Mobility Django Technical Test

## What was implemented

This solution adds a `transport` Django app on top of the provided codebase, implementing `BusShift` and `BusStop` models with a full admin interface, factories, and management commands. No existing file was modified except the `Makefile` (new targets only) and `requirements.txt` (`psycopg2-binary` added).

---

## Architecture

```
padam_django/
├── apps/
│   ├── common/        # Base management command (provided)
│   ├── fleet/         # Bus, Driver models (provided)
│   ├── geography/     # Place model (provided)
│   ├── users/         # Custom User model (provided)
│   └── transport/     # ← new
│       ├── expressions.py   # TsTzRange Func for PostgreSQL range queries
│       ├── models.py        # BusShift, BusStop
│       ├── admin.py         # BusShiftAdmin with BusStopInline
│       ├── factories.py     # BusShiftFactory, BusStopFactory
│       └── management/commands/create_shifts.py
├── settings.py        # Original settings (SQLite, untouched)
└── settings_local.py  # Local override: PostgreSQL + transport app
```

### Models

**`BusShift`** — a scheduled journey assigned to one bus and one driver.

| Field | Type | Notes |
|---|---|---|
| `bus` | FK → `fleet.Bus` | PROTECT — cannot delete a bus with shifts |
| `driver` | FK → `fleet.Driver` | PROTECT — cannot delete a driver with shifts |
| `departure_time` | DateTimeField | Scheduled start (first stop time) |
| `arrival_time` | DateTimeField | Scheduled end (last stop time) |
| `duration` | property | `arrival_time - departure_time` |

**`BusStop`** — an ordered stop within a shift.

| Field | Type | Notes |
|---|---|---|
| `shift` | FK → `BusShift` | CASCADE |
| `place` | FK → `geography.Place` | PROTECT |
| `arrival_time` | DateTimeField | Scheduled time at this stop |
| `order` | PositiveIntegerField | Position in the route |

### Overlap constraints — two layers

Business rules: the same bus and the same driver cannot each be assigned to two shifts with overlapping time windows.

1. **Python `clean()`** — raises `ValidationError` with a field-level message before any DB write, so the Django admin surfaces the error inline.
2. **PostgreSQL `ExclusionConstraint`** — DB-level guarantee via `TSTZRANGE` + `btree_gist` extension. Integrity holds even for writes that bypass Django (scripts, migrations, direct SQL).

---

## Prerequisites

| Tool | Version |
|---|---|
| Python | 3.12 |
| Docker + Docker Compose | any recent version |
| uv | latest |

---

## Setup

### 1. Clone and install dependencies

```bash
git clone <repo>
cd padam-mobility-django-test
make install
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env and fill in your PostgreSQL credentials
```

### 3. Start the database

```bash
docker compose up -d
```

### 4. Apply migrations

```bash
make migrate
```

### 5. Create a superuser

```bash
make create-superuser
```

### 6. (Optional) Seed sample data

```bash
make create-data
# Runs create_data (users, drivers, buses, places) then create_shifts
```

### 7. Start the development server

```bash
make run
# Visit http://127.0.0.1:8000/admin/
```

---

## Available `make` targets

| Target | Description |
|---|---|
| `make install` | Install Python dependencies via pip |
| `make migrate` | Apply all database migrations |
| `make run` | Start the development server |
| `make create-superuser` | Create a Django admin superuser |
| `make create-data` | Seed the full dataset (buses, drivers, places, users, shifts) |
| `make create-shifts` | Seed bus shifts only |

Individual data commands also available: `make create-buses`, `make create-drivers`, `make create-places`, `make create-users`.

---

## Design decisions

### Why a separate `transport` app?
Scheduling/routing is a distinct bounded context from fleet management. Keeping it in its own app respects the Single Responsibility Principle and makes it independently testable and deployable.

### Why store `departure_time` / `arrival_time` on `BusShift`?
The spec derives these from the first and last `BusStop`. Storing them on `BusShift` as well is a deliberate denormalisation that enables efficient DB-level `ExclusionConstraint` queries without scanning all stops on every write. The admin enforces consistency: the shift window is set by the user and stop times fall within it.

### Why `ExclusionConstraint` over application-level locking?
Application-level checks (`clean()`) are user-friendly but not race-condition safe. Two concurrent requests could each pass the Python check and then both write. The PostgreSQL `ExclusionConstraint` is atomic and handles this at the engine level. Both layers are kept: Python for UX, DB for integrity.

### Why `btree_gist`?
PostgreSQL's native `EXCLUDE USING gist` only supports range types by default. The `btree_gist` extension adds GiST operator classes for scalar types (integers, foreign keys), which is required to combine a `tstzrange` overlap check with an equality check on `bus_id` / `driver_id` in the same constraint.

### Why `PROTECT` on foreign keys?
Deleting a bus or driver that has historical shifts would silently destroy scheduling records. `PROTECT` forces an explicit decision (reassign or archive shifts first) rather than a cascading data loss.

---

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

*From your Python 3.7 virtualenv*:

```
make install
make migrate
make run
```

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

*Depuis votre virtualenv Python 3.7*:

```
make install
make migrate
make run
```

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
