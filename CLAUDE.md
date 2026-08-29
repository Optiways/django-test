# padam-django-tech-test — BusShift / BusStop

## What this is

A Django technical interview exercise, forked from `Optiways/padam-django-tech-test`.
The task: model `BusShift` and `BusStop` on top of the existing `Bus`, `Driver`,
`Place` and `User` models, enforce that a bus or a driver can never be on two
overlapping shifts, and make shifts manageable through the Django admin.

The deliverable is a **pull request**, and it is read as a whole: the models,
the admin, the infrastructure around them, and this `.claude/` configuration.
Stated evaluation criteria are code documentation and clarity, database
modelling, and mastery of the Django framework — **Django admin above all**.

## Claude's role here

**Read-only on the code. Sparring partner, never contributor.**
The hard version is `.claude/rules/interview-scope.md`, loaded every session
and backed by `deny` in `.claude/settings.json`. In short: Claude reads,
analyses, proposes in the conversation, flags a doctrine rule about to break —
and writes nothing under `padam_django/`. The developer leads and decides.

## Stack

| Layer | Technology |
| ----- | ---------- |
| Language | Python **3.13** (target). Inherited: `Pipfile` 3.7, README 3.9 — both end-of-life |
| Framework | Django **5.2 LTS** (target). Inherited: 4.2.16, out of support since 7 April 2026 |
| Database | **PostgreSQL 16+** in the container (target). Inherited: SQLite |
| Dev tooling | `django-extensions` (`runserver_plus`), `Werkzeug`, `ipython` |
| Fixtures | `factory-boy` 3.2.0, `Faker` 8.10.1 — used by the `create_*` commands |
| Tests | **none yet** — framework not chosen, no `tests/` |
| Docs | MkDocs site decided, **not yet created** |

Dependencies are pinned in `requirements.txt`. There is no lockfile, and
`Pipfile` is both empty and gitignored — see debt. `python.md` requires
`pyproject.toml` + `uv.lock` as the single manifest, which retires both.

### Version decisions, and why

Securing what is shipped is part of the developer's scope, so the stack moves
off end-of-life runtimes even though the exercise handed 4.2.16 over.

| | Chosen | Support ends | Verified |
| --- | --- | --- | --- |
| Django | **5.2 LTS** — the only LTS currently supported; 6.0 and 6.1 are supported but not LTS | April 2028 | djangoproject.com/download |
| Python | **3.13** — Django 5.2 supports 3.10 → 3.14 | October 2029 | devguide.python.org/versions |
| PostgreSQL | **16 or 17** — Django 5.2 requires ≥ 14 | — | Django 5.2 release notes |

**Cost of the 4.2 → 5.2 upgrade on this codebase: one line.** `USE_L10N` was
removed in Django 5.0 and must be deleted from `settings.py`. `USE_TZ = True`
merely becomes the default and stays valid. `unique_together` is untouched — it
is `index_together` that was removed, and it is not used here. Nothing else in
the deprecation list is exercised: no `pytz`, no `GeoModelAdmin`, no `is_dst`,
no custom form affected by div-based rendering.

Two things the upgrade gives that matter to the exercise:
`UniqueConstraint.violation_error_message` is now always honoured, which is how
a constraint refusal becomes a readable admin message instead of an
`IntegrityError`; and `Model._is_pk_set()` exists for pre-save validation.

Dependency bumps this forces, for the developer to review:
`django-extensions` 3.2.1 → **4.1** (**blocking** — 3.2.1 predates Django 5 and
`runserver_plus` is `make run`), `factory-boy` 3.2.0 → 3.3.x, `Faker` 8.10.1 →
current (whose `unique` providers also fix the seeding fragility below).

## Commands

Every command below was executed, and `.claude/quality-gate.json` records what
each one printed. The two URLs the README hands over were requested, along with
the assets they reference.

| Task | Command | State |
| ---- | ------- | ----- |
| Start | `make up` | verified — `db` and `app` reach `healthy` |
| Migrate | `make migrate` | verified |
| Seed | `make seed` | verified |
| Test | `make test` | verified — **24 pass, 1 red on purpose** (the two-stop rule) |
| Lint | `make lint`, `make format-check` | verified — `All checks passed!` |
| Types | `make typecheck` | 2 errors in `users/admin.py`, function attributes on `is_driver` |
| Deploy checks | `make check` | verified — judged against **production** values |
| Docs | `make docs`, `make docs-build` | verified — served on :8001, `--strict` |
| Gate | `make ci` | composes the above |

`make help` lists every target. Nothing runs on the host.

## Architecture — as it actually is

A conventional Django project, **not hexagonal**. `padam_django/` holds the
settings and the URLconf; `padam_django/apps/` holds four flat apps:

| App | Contains |
| --- | -------- |
| `fleet` | `Bus` (licence plate), `Driver` (`OneToOne` → `User`) |
| `geography` | `Place` (name, lat/lon, unique together on coordinates) |
| `users` | `User(AbstractUser)`, `AUTH_USER_MODEL`, `is_driver` property |
| `common` | shared base for the `create_*` management commands |

Business logic lives in models and admin classes. `.claude/rules/architecture.md`
asks for `domain` / `application` / `infrastructure` layering; **this project
does not have it, deliberately** — the exercise is judged on Django idiom, and
a hexagonal shell over four models would obscure exactly what is being
evaluated. `BusShift` and `BusStop` belong in `fleet`, next to `Bus` and
`Driver`. This is a stated exception, not an oversight.

## Scope

**In scope:** `BusShift` and `BusStop` with their migrations; the overlap
constraint for bus and driver; a Django admin that creates and edits a shift
with its stops; the container chain (Dockerfile, compose, Makefile, CI); the
MkDocs site; `docs/coverage.md` and the `BusShift` flow document.

**Out of scope:** any HTTP API, any frontend, authentication beyond Django
admin, i18n, observability tooling, deployment. Each of these is recorded in
`docs/coverage.md` with its reason rather than left silent.

## Points of attention

- **The overlap constraint is the exercise.** A `clean()` check alone does not
  hold under concurrency: two transactions each validate against a state that
  excludes the other, and both commit. Postgres allows an `ExclusionConstraint`
  over a `tstzrange` with `btree_gist`, which does hold. The cost is a
  denormalised time range on the shift plus a `BtreeGistExtension` migration.
  **The decision is open and belongs to the developer** — see `docs/coverage.md`.
- **The adjacency boundary is a decision, not a detail.** A shift ending at
  10:00 and one starting at 10:00: overlapping or not? Whichever is chosen,
  it must be stated and tested.
- **`padam_django/settings.py` breaks `configuration.md` on three counts** —
  `SECRET_KEY` hard-coded, `DEBUG = True` committed, database path fixed. The
  developer corrects it; Claude proposes the diff and never applies it.
- **`.env.example` exists but declares no variable.** `environment.md` calls
  that file the contract; an empty contract is worse than none.
- **`make migrate` is documented and does not exist.** The README lies today.
- **`python manage.py check --deploy --fail-level WARNING` will fail while
  `settings.py` is unchanged** — that is the point, but it means the gate can
  only join `make ci` after the settings module reads the environment.
- **`src/` layout is a stated exception.** `python.md` requires it; moving
  `manage.py` and `padam_django/` costs more than it returns here.
- **`.idea/` is committed *and* listed in `.gitignore`.** The ignore rule does
  nothing for files already tracked.
- **`Pipfile` is gitignored** (`/Pipfile`) while `requirements.txt` is tracked —
  a dependency declaration that no one on another machine receives.
- Upstream history uses plain subjects ("Update dependencies"). Conventional
  Commits start with this branch; the fork's past is not rewritten.

## Documentation state

`docs/coverage.md` is current. Two flow documents exist, both written from the
code: `docs/flows/existing-system.md` for what was inherited, and
`docs/flows/bus-shift.md` for the shift creation chain — which names the admin
link as missing rather than describing an admin that does not exist.
`docs/sessions/` transcripts are committed on purpose: the process is part of
the deliverable.

---

Shared engineering doctrine lives in `.claude/rules/` and is not restated here.
