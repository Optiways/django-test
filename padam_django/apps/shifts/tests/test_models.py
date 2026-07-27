from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from padam_django.apps.fleet.factories import BusFactory, DriverFactory
from padam_django.apps.geography.factories import PlaceFactory

from ..factories import BusShiftFactory, BusStopFactory
from ..models import BusStop


class BusShiftTests(TestCase):
    def setUp(self):
        self.now = timezone.now()

    def test_shift_requires_at_least_two_stops(self):
        shift = BusShiftFactory()
        stops = [
            BusStopFactory.build(
                bus_shift=shift,
                order=1,
                scheduled_at=self.now,
            ),
        ]

        with self.assertRaises(ValidationError):
            shift.validate_bus_shift(stops)

    def test_valid_schedule_is_accepted(self):
        shift = BusShiftFactory()
        stops = [
            BusStopFactory.build(
                bus_shift=shift,
                order=1,
                scheduled_at=self.now,
            ),
            BusStopFactory.build(
                bus_shift=shift,
                order=2,
                scheduled_at=self.now + timedelta(minutes=30),
            ),
        ]

        shift.validate_bus_shift(stops)

    def test_stop_times_must_strictly_increase_with_order(self):
        invalid_second_times = (self.now, self.now - timedelta(minutes=30))

        for second_time in invalid_second_times:
            with self.subTest(second_time=second_time):
                shift = BusShiftFactory()
                stops = [
                    BusStopFactory.build(
                        bus_shift=shift, order=1, scheduled_at=self.now
                    ),
                    BusStopFactory.build(
                        bus_shift=shift, order=2, scheduled_at=second_time
                    ),
                ]

                with self.assertRaises(ValidationError):
                    shift.validate_bus_shift(stops)

    def test_schedule_information_is_derived_from_stops(self):
        shift = BusShiftFactory()

        BusStopFactory(bus_shift=shift, order=1, scheduled_at=self.now)
        BusStopFactory(
            bus_shift=shift, order=2, scheduled_at=self.now + timedelta(minutes=45)
        )
        BusStopFactory(
            bus_shift=shift, order=3, scheduled_at=self.now + timedelta(minutes=90)
        )

        self.assertEqual(shift.departure_at, self.now)
        self.assertEqual(shift.arrival_at, self.now + timedelta(minutes=90))
        self.assertEqual(shift.duration, timedelta(minutes=90))

    def test_bus_cannot_have_overlapping_shifts(self):
        bus = BusFactory()

        existing = BusShiftFactory(bus=bus, driver=DriverFactory())
        BusStopFactory(bus_shift=existing, order=1, scheduled_at=self.now)
        BusStopFactory(
            bus_shift=existing,
            order=2,
            scheduled_at=self.now + timedelta(hours=2),
        )

        candidate = BusShiftFactory(
            bus=bus,
            driver=DriverFactory(),
        )
        candidate_stops = [
            BusStopFactory.build(
                bus_shift=candidate,
                order=1,
                scheduled_at=self.now + timedelta(hours=1),
            ),
            BusStopFactory.build(
                bus_shift=candidate,
                order=2,
                scheduled_at=self.now + timedelta(hours=3),
            ),
        ]

        with self.assertRaises(ValidationError):
            candidate.validate_bus_shift(candidate_stops)

    def test_driver_cannot_have_overlapping_shifts(self):
        driver = DriverFactory()

        existing = BusShiftFactory(
            bus=BusFactory(),
            driver=driver,
        )
        BusStopFactory(
            bus_shift=existing,
            order=1,
            scheduled_at=self.now,
        )
        BusStopFactory(
            bus_shift=existing,
            order=2,
            scheduled_at=self.now + timedelta(hours=2),
        )

        candidate = BusShiftFactory(
            bus=BusFactory(),
            driver=driver,
        )
        candidate_stops = [
            BusStopFactory.build(
                bus_shift=candidate,
                order=1,
                scheduled_at=self.now + timedelta(hours=1),
            ),
            BusStopFactory.build(
                bus_shift=candidate,
                order=2,
                scheduled_at=self.now + timedelta(hours=3),
            ),
        ]

        with self.assertRaises(ValidationError):
            candidate.validate_bus_shift(candidate_stops)

    def test_back_to_back_shifts_are_allowed(self):
        bus = BusFactory()
        driver = DriverFactory()

        existing = BusShiftFactory(
            bus=bus,
            driver=driver,
        )
        BusStopFactory(
            bus_shift=existing,
            order=1,
            scheduled_at=self.now,
        )
        BusStopFactory(
            bus_shift=existing,
            order=2,
            scheduled_at=self.now + timedelta(hours=1),
        )

        candidate = BusShiftFactory(
            bus=bus,
            driver=driver,
        )
        candidate_stops = [
            BusStopFactory.build(
                bus_shift=candidate,
                order=1,
                scheduled_at=self.now + timedelta(hours=1),
            ),
            BusStopFactory.build(
                bus_shift=candidate,
                order=2,
                scheduled_at=self.now + timedelta(hours=2),
            ),
        ]

        candidate.validate_bus_shift(candidate_stops)

    def test_shift_does_not_overlap_itself(self):
        shift = BusShiftFactory()

        stops = [
            BusStopFactory(
                bus_shift=shift,
                order=1,
                scheduled_at=self.now,
            ),
            BusStopFactory(
                bus_shift=shift,
                order=2,
                scheduled_at=self.now + timedelta(hours=1),
            ),
        ]

        shift.validate_bus_shift(stops)


class BusStopTests(TestCase):
    """Business rules and database constraints owned by bus stops."""

    def setUp(self):
        self.now = timezone.now().replace(microsecond=0)

    def test_stop_must_belong_to_a_shift(self):
        stop = BusStop(
            bus_shift=None,
            place=PlaceFactory(),
            scheduled_at=self.now,
            order=1,
        )

        with self.assertRaises(ValidationError):
            stop.full_clean()

    def test_duplicate_order_is_rejected_by_schedule_validation(self):
        shift = BusShiftFactory()
        stops = [
            BusStopFactory.build(
                bus_shift=shift,
                order=1,
                scheduled_at=self.now,
            ),
            BusStopFactory.build(
                bus_shift=shift,
                order=1,
                scheduled_at=self.now + timedelta(minutes=30),
            ),
        ]

        with self.assertRaises(ValidationError):
            shift.validate_bus_shift(stops)

    def test_stop_order_is_unique_within_a_shift(self):
        shift = BusShiftFactory()

        BusStopFactory(
            bus_shift=shift,
            order=1,
        )

        with self.assertRaises(IntegrityError), transaction.atomic():
            BusStopFactory(
                bus_shift=shift,
                order=1,
            )

    def test_same_order_is_allowed_in_different_shifts(self):
        BusStopFactory(
            bus_shift=BusShiftFactory(),
            order=1,
        )
        BusStopFactory(
            bus_shift=BusShiftFactory(),
            order=1,
        )

        self.assertEqual(
            BusStop.objects.filter(order=1).count(),
            2,
        )
