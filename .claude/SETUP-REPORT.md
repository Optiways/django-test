# Setup report — 2026-08-29

## What the repository showed

A fork of `Optiways/padam-django-tech-test` at `16a6be4`. Django 4.2.16,
four flat apps under `padam_django/apps/`, SQLite, four migrations.
`BusShift` and `BusStop` do not exist — they are the exercise.

Gaps found against the shared doctrine, all confirmed by reading:

| Gap | Rule broken |
| --- | ----------- |
| No container, no compose; everything runs on the host in a virtualenv | `environment.md` |
| `make migrate` documented in the README, absent from the Makefile | `verification.md` |
| `SECRET_KEY` hard-coded, `DEBUG = True` committed, DB path fixed | `configuration.md` |
| `.env.example` present but declares zero variables | `configuration.md` |
| No tests, no framework, no coverage | `testing.md` |
| No `mkdocs.yml`, no `docs/flows/`, no `docs/coverage.md` | `code-flow.md`, `mkdocs.md` |
| No CI workflow | `ci.md` (inert until one exists) |
| `.idea/` committed *and* gitignored; `Pipfile` gitignored while empty | `generated-artifacts.md` |
| Python version contradictory: `Pipfile` 3.7 vs README 3.9, both EOL or near | `dependencies.md` |
| Flat Django layout, no hexagonal layering | `architecture.md` — **accepted exception** |

## What the developer decided

| Question | Answer |
| -------- | ------ |
| Claude's write access to `padam_django/**` | **Denied outright.** Proposals are delivered as code blocks; the developer types them. `git blame` must show the Django work is theirs. |
| `settings.py` configuration debt | The developer corrects it; Claude proposes the diff only. |
| Container chain | **Full chain** via `project-scaffold` — Dockerfile prod + derived dev image, compose, Makefile, CI. |
| Dev database engine | **Postgres in the container**, for dev/prod parity and because it makes an `ExclusionConstraint` possible. |
| Overlap constraint | **Left open.** DB-level exclusion vs application `clean()` is the developer's modelling call. |
| Tests | The developer writes them. Claude completes a suite **only on explicit request** — `ask`, never `allow`. |
| Gold book | `docs/coverage.md` seeded now; the `BusShift` flow written from the code, after the code exists. |
| MkDocs site | Yes, built and served in the container. |
| Session transcripts | **Committed** — the process is part of the deliverable. |
| MCP | None now. Postgres read-only wanted **once the container exists**. |
| Working method | The developer leads: Claude renders analysis, waits for the plan, comments and suggests, then executes. |
| Worst failures | Business constraint not held; unconvincing Django admin; configuration that does not match reality. |

## What was written

| File | Nature |
| ---- | ------ |
| `.claude/rules/interview-scope.md` | New rule, always loaded. Read-only on the code, propose-then-write on infrastructure, developer leads. |
| `CLAUDE.md` | Replaced the template placeholder. Stack, real architecture, unverified command table, ten concrete debts. |
| `docs/README.md` | Folder README, per the documentation rule. |
| `docs/coverage.md` | Seeded from a reading of the code: handled, not handled, and the test scenarios the suite must cover. |
| `.claude/settings.json` | `permissions` block: deny on `padam_django/**` and on mutating git, ask on tests and infrastructure, allow on docs and read-only analysis. |
| `.claude/quality-gate.json` | Every command marked `pending` or `absent`. **Nothing is claimed verified, because nothing was run.** |
| `.gitignore` | `docs/sessions/` un-ignored, with the reason written in place. |

## Verified by running

- `python3 .claude/tools/which-rules.py` — rule loading confirmed.
- `python3 .claude/tools/check-template.py .` — structural check.
- JSON validity of `settings.json` and `quality-gate.json`.

Nothing else. **No project command was executed**: the repository only runs on
the host, which the doctrine forbids, and the container that would run it does
not exist yet.

## Left open

1. **Overlap enforcement**: DB `ExclusionConstraint` or application validation.
2. **Adjacency**: does a shift ending at 10:00 overlap one starting at 10:00?
3. **Python version** for the container image — neither 3.7 nor 3.9 is a good
   answer today.
4. **Test framework**: `pytest-django` or Django's own runner.
5. **Coverage thresholds** (80 / 70 in `thresholds.json`) are violated by a
   repository with zero tests. Confirm or lower once a suite exists.
6. **`.idea/` and `Pipfile`**: untrack, or leave as inherited.
7. **This report is gitignored** (`.claude/SETUP-REPORT.md` in `.gitignore`)
   while the pull request is meant to expose the configuration. Decide whether
   to un-ignore it.
8. **MCP Postgres** server: to be written once the container exists.
