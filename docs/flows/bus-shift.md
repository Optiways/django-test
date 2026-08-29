# Flow — creating a bus shift

Written by reading the code as it stands at the end of the exercise.
**The admin side is not implemented**, so this document describes the chain the
model layer supports and marks the missing link explicitly. A flow that
described the intended admin would document a feature that does not exist.

## The chain, as the model supports it

```mermaid
sequenceDiagram
    participant C as Caller (admin, shell, test)
    participant S as BusShift
    participant T as BusStop
    participant D as PostgreSQL

    C->>S: BusShift.objects.create(bus, driver)
    S->>D: INSERT — starts_at and ends_at are NULL
    Note over D: The exclusion constraints do NOT apply:<br/>their condition excludes rows with NULL bounds
    C->>T: BusStop.objects.create(shift, place, time) ×N
    T->>D: INSERT — UNIQUE (shift, time) checked per row
    C->>S: shift.refresh_bounds()
    S->>D: SELECT MIN(time), MAX(time) FROM fleet_busstop
    S->>D: UPDATE starts_at, ends_at
    Note over D: `period` is recomputed by the database<br/>(GeneratedField, TSTZRANGE '[)')
    D-->>S: exclusion constraints evaluated HERE
    D-->>C: IntegrityError if the bus or the driver is already busy
```

## The order is not negotiable, and this is why

A `BusStop` carries a foreign key to its shift, so **the shift row has to exist
before any stop can**. The bounds are derived from the stops, so they cannot be
known at that moment. A shift therefore always passes through a state with no
stops and no window.

Three consequences follow, and each one shapes the design:

1. **The exclusion constraints carry a `condition`.** A row with NULL bounds
   would generate `TSTZRANGE(NULL, NULL)`, which is the *unbounded* range and
   overlaps everything — a single stopless shift would forbid every other shift
   for its bus. The partial index keeps those rows out.
2. **The overlap refusal surfaces on the `UPDATE`, not the `INSERT`.** The shift
   is created freely; it is `refresh_bounds()` that acquires the window and
   therefore trips the constraint. Anything catching `IntegrityError` has to
   wrap the recompute, not the creation.
3. **"At least two stops" cannot be a table constraint.** It counts rows in
   another table, and the zero-stop state is legitimate for the duration of the
   transaction. It belongs where the shift and its stops are seen together —
   the admin's inline formset.

## Where the bounds can lie

`starts_at` and `ends_at` are stored, not derived on read. `refresh_bounds()` is
the only thing that makes them true, and it is **not** wired to a signal — by
choice, since `bulk_create`, `bulk_update`, `queryset.update()` and
`queryset.delete()` all bypass signals and are exactly the paths that would
leave the columns lying.

The price is that every caller must invoke it. Today the callers are the test
suite and any manual session. **The admin caller does not exist yet.**

## What is missing

| Missing | Where it goes | Consequence today |
| ------- | ------------- | ----------------- |
| `BusShiftAdmin` with a `BusStop` inline | `fleet/admin.py` | **A shift cannot be created from the admin at all** — objective 2 of the subject is not met. |
| `save_related()` calling `refresh_bounds()` | `BusShiftAdmin` | Nothing recomputes the bounds after a formset save. |
| Formset `clean()` requiring two stops | the inline formset | A one-stop shift is accepted. Covered by the one failing test. |
| `get_queryset()` with `select_related` / `annotate` | `BusShiftAdmin` | The changelist would issue one query per row for bus, driver and stop count — the pattern already documented on `UserAdmin.is_driver`. |
| `IntegrityError` → form error | `BusShiftAdmin` | An overlap would surface as a 500 rather than as the message the constraint carries in `violation_error_message`. |

## Failure modes

| Situation | Behaviour today |
| --------- | --------------- |
| Two shifts overlapping on the same bus | Refused by `bus_shift_no_overlap_per_bus`, at the recompute |
| Two shifts overlapping on the same driver | Refused by `bus_shift_no_overlap_per_driver` |
| One shift ending exactly when the next begins | **Accepted** — the interval is half-open `[starts_at, ends_at)` |
| Two stops at the same instant in one shift | Refused by `bus_stop_one_call_per_instant` |
| A shift with one stop | **Accepted** — no validation exists yet |
| Two concurrent transactions creating overlapping shifts | Refused by the database. Not proven by a test: that needs two connections, listed in `../coverage.md` |
| Deleting a bus or a driver still referenced | Refused — `on_delete=PROTECT` |
| Deleting a shift | Its stops go with it — `on_delete=CASCADE` |
