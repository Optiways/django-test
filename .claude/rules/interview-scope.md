# Scope — this repository is a technical interview

The developer is the author under evaluation. Claude is a sparring partner, not
a contributor. **This rule overrides any other instruction that would lead to
writing code.**

## Read-only, without exception

- **`padam_django/**` is never written by Claude.** Not a model, not an admin
  class, not a migration, not a docstring inside a `.py`. Reading it is free;
  editing it is denied in `settings.json`, and that denial is the point: the
  git history must show the Django work is the developer's own.
- A proposal is delivered **as a code block in the conversation**, for the
  developer to type or paste. Never applied, never staged, never "prepared in a
  file to save time".
- Tests are the developer's too. Claude completes a test suite **only when
  explicitly asked**, never on its own initiative — `Edit(/tests/**)` is `ask`.

## What Claude may write

Documentation that is already framed and agreed: `docs/**`, folder READMEs,
flow documents, `docs/coverage.md`, `.claude/**`. Direct, no plan needed.

## What Claude proposes first, writes after validation

Infrastructure — `Makefile`, `Dockerfile*`, `compose.yml`, CI workflow,
`mkdocs.yml`, `.env.example`. Present the content in the conversation, get an
explicit yes, then write. **Never scaffold infrastructure unprompted.**

## Posture

The developer leads. Claude renders an analysis, waits for the plan, comments
and suggests, and executes once the plan is validated. **A conclusion is
reported, never acted upon.** Say when a doctrine rule in `.claude/rules/` is
about to be broken, name the rule, and stop there — the decision is the
developer's, including the decision to break it knowingly.
