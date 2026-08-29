# Flow — the inherited system

Written by reading the code at `16a6be4`, before any work on `BusShift`.
It describes what the repository does **today**, so that step 2 changes a known
system rather than a presumed one.

## 1. Serving a page

```mermaid
sequenceDiagram
    participant B as Browser
    participant U as padam_django/urls.py
    participant A as django.contrib.admin
    participant M as apps/*/admin.py
    participant O as Django ORM
    participant D as SQLite (db.sqlite3)

    B->>U: GET /admin/...
    U->>A: admin.site.urls
    A->>M: the registered ModelAdmin
    M->>O: queryset
    O->>D: SQL
    D-->>B: rendered admin page
```

`urlpatterns` contains **exactly one route**: `admin/`. There is no view, no
API, no template of the project's own. The entire user-facing surface of this
project is the Django admin — which is why the exercise is judged on it.

Registered admins: `BusAdmin` and `DriverAdmin` (bare `ModelAdmin`),
`PlaceAdmin` (bare), `UserAdmin` (a `list_display` with an `is_driver` column).

## 2. Seeding demo data

```mermaid
sequenceDiagram
    participant C as manage.py create_data
    participant K as django.core.management
    participant S as create_users / create_drivers / create_buses / create_places
    participant B as CreateDataBaseCommand
    participant F as factory-boy + Faker(['fr'])
    participant O as Django ORM

    C->>K: call_command('create_users', number=5)
    K->>S: Command.handle()
    S->>B: super().handle() → _init_options() → self.number
    S->>F: XxxFactory.create_batch(size=self.number)
    F->>O: bulk model creation
```

Counts in `create_data` are **hard-coded**: 5 users, 5 drivers, 10 buses,
30 places. The `-n/--number` option exists on each individual command through
`CreateDataBaseCommand.add_arguments`, but `create_data` does not forward one.

## 3. What this reading revealed

Facts established by reading the code, not defects anyone asked to fix. They
are recorded because step 2 builds on this ground.

- **`create_drivers` does not use the users created by `create_users`.**
  `DriverFactory.user` is a `SubFactory` on `UserFactory`, so each driver
  creates a *new* user. After `create_data`, the database holds 10 users, of
  which 5 are drivers and 5 are related to nothing. Seeding a `BusShift` will
  need drivers, so this matters to step 2.
- **`UserFactory.username` uses `fake.user_name`, which does not guarantee
  uniqueness**, while `AbstractUser.username` is `unique=True`. Two identical
  draws inside one batch raise an `IntegrityError` and the command dies
  mid-way, having already committed part of the batch. It is a low-probability
  failure that will look like flakiness the day it happens. `factory.Sequence`
  or `factory.Faker` with a uniqueness wrapper is the usual answer.
- **`UserAdmin.is_driver` is a per-row property, not an annotation.**
  `User.is_driver` calls `hasattr(self, 'driver')`, which issues one query per
  row on the changelist. On 10 seeded users it is invisible; the pattern is the
  one to avoid when the `BusShift` changelist starts displaying its bus, its
  driver and its stop count. `select_related` / `annotate` in
  `get_queryset` is the shape that scales.

## 4. Failure modes

| Situation | Behaviour today |
| --------- | --------------- |
| `create_users` draws a duplicate username | `IntegrityError`, command aborts, partial data committed — no transaction wraps the batch |
| `create_places` draws duplicate coordinates | `IntegrityError` from `unique_together`; same partial-commit behaviour |
| `manage.py` run without the DB file | Django creates `db.sqlite3` on first connection; a missing migration surfaces only at query time |
| Any error in the admin, `DEBUG = True` | Full traceback rendered to the browser, revealing paths and settings — see `../coverage.md` |

No scenario above is covered by a test: there are none.
