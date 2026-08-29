# Coverage — what the system handles, and what it does not

Hand-written. Seeded at project setup from a reading of the code at
`16a6be4`, before any work on `BusShift` / `BusStop`.

An entry here is a **fact about the code**, not a plan. When a line becomes
false, it moves — in the same commit as the change that made it false.

## Handled today

| Scenario | Where | Evidence |
| -------- | ----- | -------- |
| Two places at identical coordinates are refused | `geography/models.py` | `unique_together = (("longitude", "latitude"),)`, enforced by a DB index |
| A user is recognised as a driver | `users/models.py` | `User.is_driver` reads the `driver` reverse relation |
| A driver belongs to exactly one user | `fleet/models.py` | `OneToOneField` on `Driver.user` |
| Seeding demo data | `apps/*/management/commands/` | `create_data`, `create_buses`, `create_drivers`, `create_places`, `create_users` |

## Not handled — the subject itself

| Scenario | Status | Reason |
| -------- | ------ | ------ |
| A bus shift exists at all | **absent** | `BusShift` is not implemented. This is objective 1 of the exercise. |
| A shift has stops, ordered, with passing times | **absent** | `BusStop` is not implemented. |
| Departure / arrival derived from first and last stop | **absent** | Depends on `BusStop`. |
| **The same bus on two overlapping shifts is refused** | **absent** | The core business constraint. Nothing in the schema or the application prevents it today. |
| **The same driver on two overlapping shifts is refused** | **absent** | Same. |
| Creating or editing a shift from Django admin | **absent** | Objective 2. `BusAdmin` and `DriverAdmin` are bare `ModelAdmin`. |
| A shift with fewer than two stops is refused | **absent** | The subject requires between 2 and n stops; no model carries the rule. |

## Not handled — decided, with the reason

| Scenario | Status | Reason |
| -------- | ------ | ------ |
| Concurrent creation of two overlapping shifts | **decision pending** | A `clean()`-only check does not survive concurrency: two transactions each validate against a state that excludes the other. Postgres has been chosen as the dev engine, which makes an `ExclusionConstraint` over a time range possible. Whether to pay its modelling cost is the developer's call and is not yet taken. |
| `SECRET_KEY` read from the environment | **not done** | Hard-coded in `padam_django/settings.py`, along with `DEBUG = True` and the SQLite path. Violates `.claude/rules/configuration.md` knowingly. To be corrected by the developer when the container chain lands, since the settings module must then read the environment. |
| Automated tests | **none exist** | No test framework, no `tests/`, no coverage measurement in the repository as inherited. The suite is the developer's to write; this file lists the scenarios it must cover. |
| Authorization on shift management | **not addressed** | Management happens through Django admin, whose `is_staff` gate is the only check. `.claude/rules/security.md` asks for an explicit role or ownership check per mutating endpoint; the admin is accepted as the boundary for this deliverable. |
| Structured logging, tracing | **not addressed** | `.claude/rules/observability.md` is not honoured: Django's default logging is in place, unstructured. Out of scope for a 4-hour exercise, recorded so it is not mistaken for an oversight. |

## Scenarios a test suite must cover

Listed here because the tests are written by the developer; this is the
checklist, not a claim that any of it passes.

- Two shifts, same bus, **identical** time window → refused.
- Two shifts, same bus, **partially overlapping** windows → refused.
- Two shifts, same bus, **adjacent** windows (one ends exactly when the other
  starts) → accepted. The boundary is a decision: state it, then test it.
- Two shifts, same driver, overlapping → refused.
- Two shifts, **different** buses and drivers, overlapping → accepted.
- A shift with one stop → refused.
- Stops out of chronological order → behaviour defined and asserted.
- Departure and arrival reflect the first and last stop after a stop is added,
  removed, or retimed.
- The admin surfaces the refusal as a form error, not a 500.

## Stack security — decided, not yet applied

The inherited runtimes are out of support. Securing what is shipped is in
scope, so the versions move; dates verified against the upstream sources, not
recalled.

| | Inherited | State | Target | Support ends |
| --- | --- | --- | --- | --- |
| Django | 4.2.16 | **unsupported since 7 April 2026** | 5.2 LTS | April 2028 |
| Python | 3.9 (README) / 3.7 (`Pipfile`) | **EOL 31 Oct 2025 / 27 Jun 2023** | 3.13 | October 2029 |
| PostgreSQL | none — SQLite | no dev/prod parity | 16 or 17 | Django 5.2 requires >= 14 |
| `django-extensions` | 3.2.1 | predates Django 5 — **blocks `runserver_plus`** | 4.1 | — |
| `factory-boy` / `Faker` | 3.2.0 / 8.10.1 (2021) | untested against Django 5 | current | — |

Migration cost measured against this codebase, not assumed: **one line**.
`USE_L10N = True` (`settings.py:125`) was removed in Django 5.0. `USE_TZ = True`
becomes the default and stays valid. `unique_together` in
`geography/models.py:12` is unaffected — `index_together` is the removed one,
and it is not used. No other Django 5.0 removal is exercised by this code.

## Fragilities established by reading the code

Not part of the exercise; recorded because step 2 builds on this ground.
Full reasoning in `flows/existing-system.md`.

| Fragility | Consequence |
| --------- | ----------- |
| `UserFactory.username` uses `fake.user_name`, which is not unique, against a `unique=True` column | A seeding batch can die on `IntegrityError` after partially committing. Will read as flakiness. |
| `create_drivers` creates its own users through a `SubFactory` instead of reusing those from `create_users` | After `create_data`: 10 users, 5 drivers, 5 users related to nothing. |
| No transaction wraps a seeding batch | A failure halfway leaves the database in a partial state. |
| `Bus.licence_plate` carries the verbose name `"Name of the bus"` | The admin and every generated form label the plate field "Name of the bus". Commit `d0aab9f` fixed the typo in the attribute name and left the label behind. One string, visible on the screen the exercise is judged on. |
| `UserFactory` never calls `set_password` | Seeded users have an unusable password and cannot log in. Fixtures for display only — a superuser must be created separately to reach the admin. |
| `UserAdmin` does not extend `django.contrib.auth.admin.UserAdmin` | No password form, no permission fieldsets, no staff-safe creation flow in the user admin. |
| `CreateDataBaseCommand.number` is typed `int \| None` | `__init__` sets it to `None`, `_init_options` fills it, so every `create_batch(size=self.number)` is a type error. Six of them, silenced in `pyproject.toml` with a pointer here. One annotation on the base command removes the silencing. |
| `UserAdmin.is_driver` resolves per row | One query per changelist row. Harmless at 10 users; the pattern to avoid when the `BusShift` changelist displays bus, driver and stop count. |

## Deliberately deferred — to raise in the pull request

Not oversights. Each was considered, costed against the exercise's time budget,
and set aside. They are listed so the reviewer sees the decision rather than
the absence.

| Deferred | Why | What it would take |
| -------- | --- | ------------------ |
| **Hexagonal / DDD layering** | `.claude/rules/architecture.md` asks for `domain` / `application` / `infrastructure`. Rewriting four Django apps into that shape costs more than the exercise is worth and would obscure the Django idiom being evaluated. | A `domain/` package holding `BusShift` as a pure entity with the overlap rule, a repository port, and a Django adapter implementing it. The models become persistence, not business. |
| **Git hooks (pre-commit)** | The CI gate runs in the container via `make ci`. Wiring `pre-commit` on top of it duplicates the definition for a time budget that does not allow verifying both. | A `.pre-commit-config.yaml` whose hooks are thin callers of the same `make` targets, so the gate has one definition. |
| **Observability** | No structured logging, no correlation id, no spans. `.claude/rules/observability.md` is entirely unhonoured. | JSON log formatter, request-id middleware, OpenTelemetry instrumentation on the ORM and the admin views. |
| **Explicit authorization** | Django admin's `is_staff` is the only gate on shift management. `.claude/rules/security.md` asks for a role or ownership check per mutating action, with a test asserting the 403. | Per-model permissions, `has_change_permission` overrides, and denial tests. |
| **An HTTP API** | The subject asks for the admin, nothing else. | DRF or Django Ninja over the same domain rules. |
