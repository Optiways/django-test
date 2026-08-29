# `docs/flows/` — the call chains

## What this folder is for

One document per feature, answering what no docstring can: **who calls what, in
what order, and what happens when it fails.** A function is agnostic by nature;
the problem it answers lives in the chain, and the chain is what costs an
afternoon during an incident.

## What belongs here

`<feature>.md`, written **from the code, by reading it**. A flow written from
intent describes the feature that was meant to be built, which is the one that
never breaks.

## What must never land here

- A flow describing code that does not exist yet. It is a plan, and it belongs
  in the pull request description.
- A diagram nobody re-read against the source. No tool will ever report that a
  flow lies — CI only checks that the site builds and that links resolve.

## Conventions

- Mermaid for the sequence; prose for the failure modes.
- Every unhandled branch links to its line in `../coverage.md`.
- Updated in the **same commit** as the behaviour it describes.
- Scaffold one with `/code-flow <feature>`.
