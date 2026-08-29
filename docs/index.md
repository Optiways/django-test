# Padam — BusShift

Modelling of bus shifts (`BusShift`) and their stops (`BusStop`), managed
through the Django admin.

## Where to look

| If you want to know | Read |
| ------------------- | ---- |
| What the system handles, and what it deliberately does not | [Coverage](coverage.md) |
| Who calls what, in what order, and on failure | [Flows](flows/existing-system.md) |
| How to run any of it | the `Makefile` — `make help` lists every target |

## Running it

Everything runs in a container. The host installs a container runtime and
nothing else: no Python, no package manager, no toolchain.

```
make up        # database + application, waits for health
make migrate   # apply the migrations
make seed      # demo data
make superuser # an account to reach /admin/
```

The application answers on `http://localhost:8000/admin/`, the documentation on
`http://localhost:8001` after `make docs`.

`make ci` is the single definition of green.

## What this documentation is not

It does not restate what a signature already says. It carries the two things a
docstring cannot: the **sequence** of calls, and the **gap** — the scenario
nobody handled. A scenario absent from the coverage page is indistinguishable
from one nobody thought about, so absence is itself the failure mode.
