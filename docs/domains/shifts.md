# Shifts

## Domain

### Models

- `BusStop`: defines arrival + departure time from a `Place`
- `BusShift`: driver and bus assigned to a list of `BusStop`

Possible improvements (depending on business logic):
- Make `BusStop` a true JOIN table connecting `Place` and `BusShift`
if a `BusStop` can only belong to one `BusShift`.
- Remove `date` logic and keep only `time` if a `BusShift` is expected
to run the same on different day (could also add logic differentiating
weekdays/weekends/holidays/etc.)
- Add check that `arrival_time`/`departure_time` on `BusStop` objects
is coherent with average bus speed and location of stops.

### Signals

- `create_shift_managers_group`: creates Shift managers group
and assigns `can_manage_shifts` permission. Runs when migrations
for `shifts` app have run. Caveat: will run after each new migration.
Should be updated to run only once after relevant migration has gone
through. Perhaps a separate data migration would be a better choice.
- `validate_bus_shift_stops`: uses `validate_stops` validator
when updating/deleting/clearing a `BusShift`. Currently subject to
a possible TOCTOU race condition. Could be fixed with a `select_for_update()`
and `transaction.atomic()` in the form save path, but won't be effective
on SQLite, so did not implement.

### Admin

* Separate admin panel allowing access to `Shift managers` group (RBAC logic) only to
`BusStop` and `BusShift` objects with permission to edit/add, but not
delete (sensitive action). Can be updated depending on business logic.
* Main admin panel could let `staff` users access the objects if 
users were granted the auto-created permission on the model (`view_busshift`)
outside of the group. Not particularly problematic for this test.
* In a real-life case, an actual front-end interface would be better
suited to allowing users to perform this task, hence the choice to
separate the admin sites. The form aspect to modify `BusStop` objects
from a `BusShift` could be improved.

### Validators

* `validate_stops` is used both by the signal and the admin panel
form to have a single source of truth. Using `Min/Max` annotations
to avoid running N+1 queries. `ValidationError` in the validator applies to
admin panel whilst signal catches it and raises `IntegrityError` for
DB-level.

### Commands

* `create_shifts`: creates bus shifts with associated stops

Improvements:
* Add command to create user in `ShiftManager` group.

## Run

Access the shift admin panel in local at `http://localhost:8000/shift-admin`.
You need a `superuser` or `shift manager` account to connect.

Run tests:
```commandline
python3 manage.py tests padam_django.apps.shifts
```

Create `N` shifts (with `N^2` stops, 
`N` of those randomly assigned to each shift):
```commandline
python3 manage.py create_shifts -n N
```
