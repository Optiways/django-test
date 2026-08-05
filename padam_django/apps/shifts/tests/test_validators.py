import django.test
from django.core.exceptions import ValidationError

from padam_django.apps.fleet.factories import BusFactory, DriverFactory
from padam_django.apps.shifts.factories import BusStopFactory
from padam_django.apps.shifts.models import BusShift
from padam_django.apps.shifts.validators import validate_stops

from .utils import _at


class TestValidateStops(django.test.TestCase):
    def setUp(self) -> None:
        self.driver = DriverFactory.create()
        self.bus = BusFactory.create()

    def test_interleaved_shifts_with_no_stop_fully_nested_are_still_detected(
        self,
    ) -> None:
        # Windows overlapping but not fully nested
        BusShift.objects.create(driver=self.driver, bus=self.bus).stops.set(
            [
                BusStopFactory.create(
                    arrival_time=_at(8, 0), departure_time=_at(8, 10)
                ),
                BusStopFactory.create(
                    arrival_time=_at(8, 20), departure_time=_at(8, 30)
                ),
            ]
        )

        clashing_stops = [
            BusStopFactory.create(arrival_time=_at(8, 5), departure_time=_at(8, 15)),
            BusStopFactory.create(arrival_time=_at(8, 25), departure_time=_at(8, 35)),
        ]

        with self.assertRaises(ValidationError):
            validate_stops(self.driver, self.bus, clashing_stops)

    def test_non_overlapping_shifts_are_accepted(self) -> None:
        BusShift.objects.create(driver=self.driver, bus=self.bus).stops.set(
            [
                BusStopFactory.create(
                    arrival_time=_at(8, 0), departure_time=_at(8, 10)
                ),
                BusStopFactory.create(
                    arrival_time=_at(8, 20), departure_time=_at(8, 30)
                ),
            ]
        )

        later_stops = [
            BusStopFactory.create(arrival_time=_at(9, 0), departure_time=_at(9, 10)),
            BusStopFactory.create(arrival_time=_at(9, 20), departure_time=_at(9, 30)),
        ]

        validate_stops(self.driver, self.bus, later_stops)  # does not raise
