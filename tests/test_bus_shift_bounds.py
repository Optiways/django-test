"""The denormalisation invariant, and what the bounds are worth.

``starts_at`` and ``ends_at`` are stored rather than derived on read, which is
what makes the overlap constraint possible — and what makes them able to lie.
These tests are the oracle: they assert the bounds still agree with the stops
after each kind of change.
"""

from __future__ import annotations

import pytest
from helpers import assert_bounds_match_stops, at


@pytest.mark.django_db
class TestDerivedFromStops:
    def test_a_shift_without_stops_has_no_bounds(self, bus, driver):
        """A shift necessarily exists before its stops do.

        A stop carries a foreign key to its shift, so the shift row must be
        written first. There is therefore always an instant where a shift has
        no stop and no bounds — which is why "at least two stops" cannot be a
        table constraint.
        """
        from padam_django.apps.fleet.models import BusShift

        shift = BusShift.objects.create(bus=bus, driver=driver)
        assert shift.starts_at is None
        assert shift.ends_at is None

    def test_bounds_are_the_first_and_last_stop(self, shift_factory):
        shift = shift_factory(at(8), at(12))
        assert shift.starts_at == at(8)
        assert shift.ends_at == at(12)

    def test_bounds_ignore_the_order_stops_were_added_in(
        self, bus, driver, add_stop, recompute_bounds
    ):
        """Chronology comes from the times, not from insertion order."""
        from padam_django.apps.fleet.models import BusShift

        shift = BusShift.objects.create(bus=bus, driver=driver)
        add_stop(shift, at(12))
        add_stop(shift, at(8))
        add_stop(shift, at(10))
        recompute_bounds(shift)
        assert_bounds_match_stops(shift)

    def test_adding_an_earlier_stop_moves_the_departure(
        self, shift_factory, add_stop, recompute_bounds
    ):
        shift = shift_factory(at(8), at(12))
        add_stop(shift, at(6))
        recompute_bounds(shift)
        assert_bounds_match_stops(shift)

    def test_adding_a_later_stop_moves_the_arrival(self, shift_factory, add_stop, recompute_bounds):
        shift = shift_factory(at(8), at(12))
        add_stop(shift, at(15))
        recompute_bounds(shift)
        assert_bounds_match_stops(shift)

    def test_removing_the_first_stop_moves_the_departure(
        self, shift_factory, add_stop, recompute_bounds
    ):
        shift = shift_factory(at(8), at(12))
        add_stop(shift, at(10))
        shift.stops.order_by("time").first().delete()
        recompute_bounds(shift)
        assert_bounds_match_stops(shift)

    def test_retiming_a_stop_moves_the_bounds(self, shift_factory, recompute_bounds):
        shift = shift_factory(at(8), at(12))
        stop = shift.stops.order_by("time").first()
        stop.time = at(7)
        stop.save()
        recompute_bounds(shift)
        assert_bounds_match_stops(shift)


@pytest.mark.django_db
class TestDuration:
    def test_duration_is_the_span_between_first_and_last_stop(self, shift_factory):
        shift = shift_factory(at(8, 30), at(12, 0))
        assert shift.duration.total_seconds() == 3.5 * 3600

    def test_duration_is_unknown_while_the_shift_has_no_stops(self, bus, driver):
        from padam_django.apps.fleet.models import BusShift

        shift = BusShift.objects.create(bus=bus, driver=driver)
        assert shift.duration is None

    def test_intermediate_stops_do_not_change_the_duration(
        self, shift_factory, add_stop, recompute_bounds
    ):
        """Only the extremes count — an added stop in between is not extra time."""
        shift = shift_factory(at(8), at(12))
        before = shift.duration
        add_stop(shift, at(10))
        recompute_bounds(shift)
        shift.refresh_from_db()
        assert shift.duration == before
