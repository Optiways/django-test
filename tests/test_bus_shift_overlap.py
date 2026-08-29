"""The business rule the exercise is built around.

A bus cannot be on two shifts at once, and neither can a driver. These two are
**independent** constraints, not one constraint on the pair: a shift may share
its bus with one shift and its driver with another.

Every test here reaches the database. A refusal proven by ``full_clean()``
alone proves nothing about two concurrent transactions, which is the case the
constraint exists for.
"""

from __future__ import annotations

import pytest
from django.db import IntegrityError, transaction
from helpers import at


@pytest.mark.django_db(transaction=True)
class TestSameBus:
    def test_identical_window_is_refused(self, shift_factory):
        shift_factory(at(8), at(12))
        with pytest.raises(IntegrityError), transaction.atomic():
            shift_factory(at(8), at(12))

    def test_partial_overlap_is_refused(self, shift_factory):
        shift_factory(at(8), at(12))
        with pytest.raises(IntegrityError), transaction.atomic():
            shift_factory(at(11), at(14))

    def test_enclosed_window_is_refused(self, shift_factory):
        shift_factory(at(8), at(18))
        with pytest.raises(IntegrityError), transaction.atomic():
            shift_factory(at(10), at(12))

    def test_back_to_back_shifts_are_accepted(self, shift_factory):
        """One ends exactly when the next begins.

        The interval is half-open — ``[starts_at, ends_at)`` — so 12:00 belongs
        to the second shift and to no other. Without that, chaining a driver's
        day would need an arbitrary one-minute gap between every shift.
        """
        shift_factory(at(8), at(12))
        shift_factory(at(12), at(16))

    def test_shifts_on_different_days_are_accepted(self, shift_factory):
        shift_factory(at(8, day=1), at(12, day=1))
        shift_factory(at(8, day=2), at(12, day=2))


@pytest.mark.django_db(transaction=True)
class TestSameDriver:
    def test_overlapping_window_on_another_bus_is_refused(self, shift_factory, other_bus):
        """The driver constraint holds independently of the bus."""
        shift_factory(at(8), at(12))
        with pytest.raises(IntegrityError), transaction.atomic():
            shift_factory(at(10), at(14), on_bus=other_bus)

    def test_back_to_back_shifts_are_accepted(self, shift_factory, other_bus):
        shift_factory(at(8), at(12))
        shift_factory(at(12), at(16), on_bus=other_bus)


@pytest.mark.django_db(transaction=True)
class TestIndependence:
    def test_overlap_is_allowed_when_bus_and_driver_both_differ(
        self, shift_factory, other_bus, other_driver
    ):
        shift_factory(at(8), at(12))
        shift_factory(at(8), at(12), on_bus=other_bus, with_driver=other_driver)

    def test_a_shift_may_share_its_bus_with_one_shift_and_its_driver_with_another(
        self, shift_factory, other_bus, other_driver
    ):
        """Sharing is only forbidden when it happens at the same time.

        This is the case a constraint written on the (bus, driver) pair would
        get wrong: the pairs all differ, yet neither resource is double-booked.
        """
        shift_factory(at(8), at(12))
        shift_factory(at(14), at(16), on_bus=other_bus, with_driver=other_driver)
        shift_factory(at(18), at(20), with_driver=other_driver)
