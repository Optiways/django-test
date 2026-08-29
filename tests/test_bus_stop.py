"""What a stop is, and what a shift's set of stops may not be.

The subject gives no specification for ``BusStop`` beyond "between 2 and n".
The rules asserted here are the ones the model has to choose deliberately —
each one is a decision, and a decision nobody writes down is one nobody can
review.
"""

from __future__ import annotations

import pytest
from django.db import IntegrityError, transaction
from helpers import at


@pytest.mark.django_db
class TestStopIdentity:
    def test_a_stop_belongs_to_exactly_one_shift(self, shift_factory):
        shift = shift_factory(at(8), at(12))
        assert shift.stops.count() == 2
        assert all(stop.shift_id == shift.pk for stop in shift.stops.all())

    def test_stops_are_listed_in_chronological_order(self, bus, driver, add_stop, recompute_bounds):
        """Insertion order is not itinerary order.

        Without an explicit ordering the admin inline shows stops in the order
        rows happened to be written, which is not the order the bus calls at
        them.
        """
        from padam_django.apps.fleet.models import BusShift

        shift = BusShift.objects.create(bus=bus, driver=driver)
        add_stop(shift, at(12))
        add_stop(shift, at(8))
        add_stop(shift, at(10))
        times = [stop.time for stop in shift.stops.all()]
        assert times == sorted(times)


@pytest.mark.django_db(transaction=True)
class TestCollisionWithinAShift:
    def test_two_stops_at_the_same_time_are_refused(self, shift_factory, add_stop):
        """A bus cannot call at two places at the same instant."""
        shift = shift_factory(at(8), at(12))
        with pytest.raises(IntegrityError), transaction.atomic():
            add_stop(shift, at(8))

    def test_the_same_time_in_two_different_shifts_is_accepted(
        self, shift_factory, add_stop, other_bus, other_driver
    ):
        """The uniqueness is scoped to the shift, not global."""
        first = shift_factory(at(8), at(12))
        second = shift_factory(at(8), at(12), on_bus=other_bus, with_driver=other_driver)
        assert first.stops.count() == 2
        assert second.stops.count() == 2


@pytest.mark.django_db
class TestCardinality:
    def test_a_shift_needs_at_least_two_stops_to_be_valid(self, bus, driver, add_stop):
        """Between 2 and n stops, per the subject.

        This cannot be a table constraint: it counts rows in another table, and
        the shift necessarily exists with zero stops for an instant. It is
        validated where the shift and its stops are seen together in one
        transaction — the admin's inline formset.

        TODO: point this at the real validation entry point once the admin
        formset is written. Until then it asserts only that a single-stop shift
        is refused by whatever the model exposes for validation.
        """
        from django.core.exceptions import ValidationError

        from padam_django.apps.fleet.models import BusShift

        shift = BusShift.objects.create(bus=bus, driver=driver)
        add_stop(shift, at(8))
        with pytest.raises(ValidationError):
            shift.full_clean()

    def test_two_stops_are_enough(self, shift_factory):
        shift = shift_factory(at(8), at(12))
        shift.full_clean()
