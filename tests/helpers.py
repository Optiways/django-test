"""Helpers the test modules import directly.

Kept out of ``conftest.py`` because pytest injects fixtures, not functions:
a plain helper has to be imported, and ``tests/`` is not a package.
"""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from django.utils import timezone

if TYPE_CHECKING:
    from padam_django.apps.fleet.models import BusShift

# The related_name from BusStop back to BusShift. Adjust here if it differs.
STOPS_RELATED_NAME = "stops"

# The method that recomputes a shift's bounds from its stops. The design puts
# the recompute in ONE explicit place rather than in a signal, because
# bulk_create, bulk_update, queryset.update() and queryset.delete() all bypass
# signals. Adjust the name here if the implementation calls it something else.
RECOMPUTE_METHOD_NAME = "refresh_bounds"


def at(hour: int, minute: int = 0, day: int = 1) -> datetime:
    """Build a timezone-aware datetime in January 2026.

    The suite never reads the clock: a test whose result depends on the hour it
    runs at is a test nobody trusts.

    Args:
        hour: Hour of day, 0-23.
        minute: Minute of the hour.
        day: Day of January 2026, so several days can be exercised.

    Returns:
        An aware datetime in the project's timezone.
    """
    return timezone.make_aware(datetime(2026, 1, day, hour, minute))


def assert_bounds_match_stops(shift: BusShift) -> None:
    """Assert the denormalisation invariant holds for one shift.

    ``starts_at`` must equal the earliest stop's time and ``ends_at`` the
    latest. This is the oracle the whole design rests on: the bounds are stored
    rather than derived on read, so they can drift, and every path that changes
    stops has to keep them true.

    Raises:
        AssertionError: If either bound disagrees with the shift's stops.
    """
    times = sorted(getattr(shift, STOPS_RELATED_NAME).values_list("time", flat=True))
    shift.refresh_from_db()
    if not times:
        assert shift.starts_at is None and shift.ends_at is None, (
            "A shift with no stop must carry no bounds"
        )
        return
    assert shift.starts_at == times[0], (
        f"starts_at {shift.starts_at} is not the first stop {times[0]}"
    )
    assert shift.ends_at == times[-1], f"ends_at {shift.ends_at} is not the last stop {times[-1]}"
