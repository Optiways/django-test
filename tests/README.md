# `tests/` — the suite

## What this folder is for

Behavioural tests of the application, run by `make test` inside the dev
container. Never on the host.

## What belongs here

One module per behaviour under test, named after the behaviour rather than
after the class it happens to exercise. Fixtures shared by more than one module
live in `conftest.py`.

## What must never land here

- **Tests of private methods.** A test that breaks on a behaviour-preserving
  refactor is a bad test. Exercise the public interface — the model's contract,
  the admin's form, the constraint's refusal.
- **Network, clock or randomness.** Inject them. A suite whose result depends on
  the hour it runs at is a suite nobody trusts by Friday.
- Assertions on more than one concept per test. The name states the case and the
  expectation; if the name needs an "and", it is two tests.

## Conventions

- `pytest`, with fixtures over setup methods. `pytest-django`'s `db` fixture, or
  the `django_db` marker, for anything touching the database.
- A test asserting a **refusal** matters more than one asserting a success: the
  business rules in this project are all about what must not be possible.
- Datetimes are timezone-aware — `USE_TZ` is on. A naive datetime raises a
  warning that will eventually become an error.
- Constraint tests must reach the database. A constraint is not proven by a
  `full_clean()` that never issued an `INSERT`.

## State

**The models under test do not exist yet.** These modules import `BusShift` and
`BusStop` from `padam_django.apps.fleet.models`, so the suite fails to collect
until they are written. That is intended: no red test, no implementation.

The assumed interface is written at the top of `conftest.py`. If the
implementation names things differently, that file is the only place to adjust.
