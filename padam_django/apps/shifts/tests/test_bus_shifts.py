import django.test
from django.db.utils import IntegrityError

from padam_django.apps.fleet.factories import BusFactory, DriverFactory
from padam_django.apps.shifts.factories import BusStopFactory
from padam_django.apps.shifts.models import BusShift


class TestBusShift(django.test.TestCase):
    def setUp(self) -> None:
        self.stops = BusStopFactory.create_batch(10)
        self.driver = DriverFactory.create()
        self.bus = BusFactory.create()
        self.shift = BusShift.objects.create(
            driver=self.driver,
            bus=self.bus,
        )
        self.stops = sorted(self.stops, key=lambda stop: stop.arrival_time)
        self.shift.stops.set(self.stops)

    def test_bus_shift_has_correct_stops(self) -> None:
        self.assertEqual(len(self.shift.stops.all()), len(self.stops))
        self.assertEqual(list(self.shift.stops.all()), self.stops)

    def test_bus_shift_start_time_is_first_stop_departure(self) -> None:
        self.assertEqual(self.shift.start_time, self.stops[0].departure_time)

    def test_bus_shift_end_time_is_last_stop_arrival(self) -> None:
        self.assertEqual(self.shift.end_time, self.stops[-1].arrival_time)

    def test_bus_shift_duration_is_difference_between_start_and_end(self) -> None:
        self.assertEqual(
            self.shift.duration, self.shift.end_time - self.shift.start_time
        )

    def test_bus_shift_cannot_be_assigned_to_already_driving_driver(self) -> None:
        other_bus = BusFactory.create()
        other_stops = [
            BusStopFactory.create(arrival_time=self.stops[0].arrival_time),
            BusStopFactory.create(
                departure_time=self.stops[2].departure_time,
                arrival_time=self.stops[2].arrival_time,
            ),
        ]
        other_shift = BusShift.objects.create(
            driver=self.driver,
            bus=other_bus,
        )
        with self.assertRaises(IntegrityError):
            other_shift.stops.set(other_stops)

    def test_bus_shift_cannot_be_assigned_to_already_running_bus(self) -> None:
        other_driver = DriverFactory.create()
        other_stops = [
            BusStopFactory.create(arrival_time=self.stops[0].arrival_time),
            BusStopFactory.create(
                departure_time=self.stops[2].departure_time,
                arrival_time=self.stops[2].arrival_time,
            ),
        ]
        other_shift = BusShift.objects.create(driver=other_driver, bus=self.bus)
        with self.assertRaises(IntegrityError):
            other_shift.stops.set(other_stops)

    def test_bus_shift_must_have_two_or_more_stops(self) -> None:
        stop = BusStopFactory.create()
        shift = BusShift.objects.create(
            driver=self.driver,
            bus=self.bus,
        )
        with self.assertRaises(IntegrityError):
            shift.stops.set([stop])

    def test_bus_shift_update_cannot_remove_stop_if_less_than_two(self) -> None:
        with self.assertRaises(IntegrityError):
            self.shift.stops.set([self.stops[0]])

    def test_bus_shift_can_be_assigned_if_no_shift_running(self) -> None:
        other_driver = DriverFactory.create()
        other_bus = BusFactory.create()
        shift = BusShift.objects.create(
            driver=other_driver,
            bus=other_bus,
        )
        shift.stops.set(self.stops)
        self.assertEqual(len(shift.stops.all()), len(self.stops))
