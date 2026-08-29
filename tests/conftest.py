"""Shared fixtures for the suite.

**Every assumption the tests make about the implementation lives here.** If the
models name something differently, this is the only file to adjust — the test
modules speak in fixtures and helpers, never in field names.

Assumed interface, as of writing:

- ``BusShift(bus, driver)`` with ``starts_at`` / ``ends_at`` derived from its
  stops and not set by hand.
- ``BusShift.duration`` returning ``ends_at - starts_at``, or ``None`` while
  either bound is unset.
- ``BusStop(shift, place, time)``, reachable from the shift as ``.stops``.
- A single explicit recompute entry point on ``BusShift`` — see
  ``recompute_bounds`` below.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from helpers import RECOMPUTE_METHOD_NAME, at  # noqa: F401  (re-exported for fixtures)

from padam_django.apps.fleet.models import Bus, BusShift, BusStop, Driver
from padam_django.apps.geography.models import Place
from padam_django.apps.users.models import User

if TYPE_CHECKING:
    from datetime import datetime


@pytest.fixture
def place_factory(db):
    """Return a callable producing distinct places.

    Coordinates are derived from a counter rather than drawn at random: the
    model refuses two places at identical coordinates, and a random draw makes
    that collision a rare, unreproducible failure.
    """
    counter = {"n": 0}

    def _make(name: str | None = None) -> Place:
        counter["n"] += 1
        n = counter["n"]
        return Place.objects.create(
            name=name or f"Place {n}",
            longitude=n / 1000,
            latitude=n / 1000,
        )

    return _make


@pytest.fixture
def bus(db) -> Bus:
    return Bus.objects.create(licence_plate="AA-000-AA")


@pytest.fixture
def other_bus(db) -> Bus:
    return Bus.objects.create(licence_plate="BB-000-BB")


@pytest.fixture
def driver(db) -> Driver:
    user = User.objects.create(username="driver-1")
    return Driver.objects.create(user=user)


@pytest.fixture
def other_driver(db) -> Driver:
    user = User.objects.create(username="driver-2")
    return Driver.objects.create(user=user)


@pytest.fixture
def add_stop(place_factory):
    """Return a callable adding one stop to a shift, at a given time."""

    def _add(shift: BusShift, when: datetime) -> BusStop:
        return BusStop.objects.create(shift=shift, place=place_factory(), time=when)

    return _add


@pytest.fixture
def recompute_bounds():
    """Return a callable refreshing a shift's derived bounds from its stops.

    Routed through one helper so the suite has a single point of contact with
    the recompute entry point.
    """

    def _recompute(shift: BusShift) -> None:
        getattr(shift, RECOMPUTE_METHOD_NAME)()

    return _recompute


@pytest.fixture
def shift_factory(db, bus, driver, add_stop, recompute_bounds):
    """Return a callable creating a shift spanning a given window.

    The shift is built the way the application builds one: the row first, then
    its stops, then the recompute — since a stop cannot reference a shift that
    has no primary key yet.
    """

    def _make(start: datetime, end: datetime, *, on_bus=None, with_driver=None) -> BusShift:
        shift = BusShift.objects.create(bus=on_bus or bus, driver=with_driver or driver)
        add_stop(shift, start)
        add_stop(shift, end)
        recompute_bounds(shift)
        shift.refresh_from_db()
        return shift

    return _make
