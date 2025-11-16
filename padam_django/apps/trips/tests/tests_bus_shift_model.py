from datetime import time
from unittest import TestCase

from django.core.exceptions import ValidationError

from padam_django.apps.fleet.factories import BusFactory, DriverFactory
from padam_django.apps.geography.factories import PlaceFactory
from ..models import BusShift, BusStop


class BusShiftModelTestCase(TestCase):
    def test_cannot_create_overlapping_shift_with_identical_bus(self):
        bus = BusFactory()

        # Setup a first shift
        first_shift = BusShift(
            bus=bus,
            driver=DriverFactory(),
            departure_time=time(9, 14),
            arrival_time=time(10, 40),
        )

        first_shift.save()

        # Assign a second shift for our bus, overlapping with the first one
        second_shift = BusShift(
            bus=bus,
            driver=DriverFactory(),
            departure_time=time(10, 30),
            arrival_time=time(11, 50),
        )

        # If we try to validate the second shift, we should encounter validation errors.
        with self.assertRaises(ValidationError):
            second_shift.clean()

    def test_cannot_create_overlapping_shift_with_identical_driver(self):
        driver = DriverFactory()

        # Setup a first shift
        first_shift = BusShift(
            bus=BusFactory(),
            driver=driver,
            departure_time=time(9, 14),
            arrival_time=time(10, 30),
        )

        first_shift.save()

        # Assign a second shift to our driver, overlapping with the first one.
        second_shift = BusShift(
            bus=BusFactory(),
            driver=driver,
            departure_time=time(8, 30),
            arrival_time=time(9, 56),
        )

        # If we try to validate the second shift, we should encounter validation errors.
        with self.assertRaises(ValidationError):
            second_shift.clean()

    def test_can_update_a_shift(self):
        shift = BusShift(
            bus=BusFactory(),
            driver=DriverFactory(),
            departure_time=time(13, 10),
            arrival_time=time(14, 32),
        )

        shift.save()

        shift.driver = DriverFactory()

        # Updating only the driver of the shift should trigger any validation error
        shift.clean()
