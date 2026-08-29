# Coverage — what the system handles, and what it does not

Hand-written. Seeded at project setup from a reading of the code at
`16a6be4`, before any work on `BusShift` / `BusStop`.

An entry here is a **fact about the code**, not a plan. When a line becomes
false, it moves — in the same commit as the change that made it false.

## Handled today

| Scenario | Where | Evidence |
| -------- | ----- | -------- |
| **The same bus cannot be on two overlapping shifts** | `fleet/models.py` — `bus_shift_no_overlap_per_bus` | `ExclusionConstraint` over a `TSTZRANGE`, enforced by the database. Covered by 5 tests. |
| **The same driver cannot be on two overlapping shifts** | `fleet/models.py` — `bus_shift_no_overlap_per_driver` | Independent of the bus constraint: a shift may share its bus with one shift and its driver with another. |
| **Back-to-back shifts are allowed** | the `'[)'` bound of the generated `period` | A shift ending at 12:00 and one starting at 12:00 do not overlap. No artificial one-minute gap. |
| A shift cannot end before it starts | `bus_shift_starts_before_it_ends` | `CheckConstraint` |
| Two stops at the same instant in one shift are refused | `bus_stop_one_call_per_instant` | `UniqueConstraint(shift, time)` |
| Stops are listed in itinerary order | `BusStop.Meta.ordering` | `['time']` |
| Departure, arrival and duration derive from the stops | `BusShift.refresh_bounds`, `BusShift.duration` | 10 tests assert the invariant after adding, removing and retiming stops |
| Two places at identical coordinates are refused | `geography/models.py` | `unique_together = (("longitude", "latitude"),)`, enforced by a DB index |
| A user is recognised as a driver | `users/models.py` | `User.is_driver` reads the `driver` reverse relation |
| A driver belongs to exactly one user | `fleet/models.py` | `OneToOneField` on `Driver.user` |
| Seeding demo data | `apps/*/management/commands/` | `create_data`, `create_buses`, `create_drivers`, `create_places`, `create_users` |

## Not handled — the subject itself

| Scenario | Status | Reason |
| -------- | ------ | ------ |
| **Creating or editing a shift from Django admin** | **absent** | **Objective 2 of the subject is not met.** No `BusShiftAdmin`, no `BusStop` inline. A shift can only be created from the shell or a test. |
| A shift with fewer than two stops is refused | **absent** | Cannot be a table constraint — it counts rows in another table, and the zero-stop state is legitimate mid-transaction. It belongs in the inline formset's `clean()`. One test is red on this, deliberately. |
| The bounds are recomputed after an admin save | **absent** | `refresh_bounds()` exists and is tested, but nothing calls it from the admin. `save_related()` is the hook. |
| An overlap refusal is rendered as a form error | **absent** | The constraints carry `violation_error_message`; without an admin that catches `IntegrityError`, an overlap would surface as a 500. |
| The shift changelist avoids N+1 | **absent** | No `get_queryset()` with `select_related('bus', 'driver__user')` and `annotate(Count('stops'))`. |

## Not handled — decided, with the reason

| Scenario | Status | Reason |
| -------- | ------ | ------ |
| Concurrent creation of two overlapping shifts | **decided — enforced in the database** | A `clean()`-only check does not survive concurrency: two transactions each validate against a state that excludes the other, and both commit. `SELECT ... FOR UPDATE` does not help either — rows that do not exist yet cannot be locked. Only a database constraint holds. See the decision record below. |
| `SECRET_KEY` read from the environment | **not done** | Hard-coded in `padam_django/settings.py`, along with `DEBUG = True` and the SQLite path. Violates `.claude/rules/configuration.md` knowingly. To be corrected by the developer when the container chain lands, since the settings module must then read the environment. |
| Automated tests | **25 tests, 24 green** | `pytest` + `pytest-django`, run by `make test` in the container. The one red test is the two-stop cardinality rule, which has no implementation yet — red on purpose rather than deleted. |
| Concurrency proven under real parallelism | **not tested** | The exclusion constraints hold by construction, but no test opens two connections to demonstrate it. `TransactionTestCase` plus threads is the shape; listed as a next step. |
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

## Decision — where the shift's time bounds live

`BusShift` carries **real `start_at` / `end_at` columns**, recomputed from its
stops, rather than properties derived on read.

**Why.** The bounds have to be columns for Postgres to index them, and they have
to be indexed for an `ExclusionConstraint` to exist. That constraint is the only
mechanism that survives two concurrent transactions creating overlapping
shifts — a `clean()` check does not, and neither does row locking, since the
conflicting row does not exist yet. It also puts the business rule **on the
model, in the `Meta`**, where someone opening the file reads it, instead of
burying it in a validation method. Time bounds use a **half-open interval
`[start, end)`**, so a shift ending at 12:00 and one starting at 12:00 do not
overlap — no arbitrary one-minute gap.

**What it costs.** The columns can lie. `start_at` must equal the earliest
stop's time and `end_at` the latest; any code path that changes stops without
recomputing them breaks that. The paths that bypass a `post_save` signal are
known and named: `bulk_create`, `bulk_update`, `queryset.update()` and
`queryset.delete()`. The mitigation is one explicit recompute method on
`BusShift`, called from the admin's `save_related()` and from any service, with
`editable=False` on both fields so the admin never offers them for entry.

**How the cost is watched.** The invariant is checkable — a query returning any
shift whose bounds disagree with its stops. That oracle is covered by tests.
Exhaustive exploration of operation sequences is deferred; see below.

**Alternative rejected.** Making `start_at` / `end_at` operator input, with
stops required to fall inside, removes the desynchronisation risk entirely — but
inverts the subject, which states that departure is determined by the first
stop.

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
| **Property-based testing of the denormalisation invariant** | The chosen model stores `start_at` / `end_at` on `BusShift` and maintains them, so a code path that changes stops without recomputing makes them lie. The tests cover the known paths; they cannot cover the ones nobody thought of, which is exactly what this risk is. Out of the exercise's budget — a new dependency and a longer CI run for a class of bug that the explicit-recompute design already makes unlikely. | Hypothesis generating **sequences of operations** (add a stop, retime one, remove one, bulk-create several) and asserting the bounds oracle after each. The oracle already exists as a test helper, so the missing piece is only the generator. Plus two-connection concurrency tests using `TransactionTestCase` and threads, to prove the exclusion constraint under real parallelism rather than in a single process. |
| **Generated changelog and release automation** | `release.md` asks for a `CHANGELOG.md` generated from the commit history and a version derived from the commits. The commits are already written as Conventional Commits, so the input exists — but a `cliff.toml` with no release pipeline behind it is configuration that serves nothing today, and the exercise has no releases to cut. | A `cliff.toml` grouping by type, a `make changelog` target running git-cliff in the container, and a release workflow that tags and promotes the image CI built rather than rebuilding it. |
| **Git hooks (pre-commit)** | The CI gate runs in the container via `make ci`. Wiring `pre-commit` on top of it duplicates the definition for a time budget that does not allow verifying both. | A `.pre-commit-config.yaml` whose hooks are thin callers of the same `make` targets, so the gate has one definition. |
| **Observability** | No structured logging, no correlation id, no spans. `.claude/rules/observability.md` is entirely unhonoured. | JSON log formatter, request-id middleware, OpenTelemetry instrumentation on the ORM and the admin views. |
| **Explicit authorization** | Django admin's `is_staff` is the only gate on shift management. `.claude/rules/security.md` asks for a role or ownership check per mutating action, with a test asserting the 403. | Per-model permissions, `has_change_permission` overrides, and denial tests. |
| **An HTTP API** | The subject asks for the admin, nothing else. | DRF or Django Ninja over the same domain rules. |
