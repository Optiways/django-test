import django.test

from padam_django.apps.fleet.factories import BusFactory, DriverFactory
from padam_django.apps.shifts.factories import BusStopFactory
from padam_django.apps.shifts.forms import BusShiftForm
from padam_django.apps.shifts.models import BusShift

from .utils import _at


class TestBusShiftForm(django.test.TestCase):
    def setUp(self) -> None:
        self.driver = DriverFactory.create()
        self.bus = BusFactory.create()
        self.stops = [
            BusStopFactory.create(arrival_time=_at(10, 0), departure_time=_at(10, 5)),
            BusStopFactory.create(arrival_time=_at(11, 0), departure_time=_at(11, 5)),
        ]
        self.clashing_stops = [
            BusStopFactory.create(arrival_time=_at(10, 15), departure_time=_at(10, 30)),
            BusStopFactory.create(arrival_time=_at(20, 0), departure_time=_at(20, 5)),
        ]

    def _data(self, **overrides) -> dict:
        data = {
            "driver": self.driver.pk,
            "bus": self.bus.pk,
            "stops": [stop.pk for stop in self.stops],
        }
        data.update(overrides)
        return data

    def test_valid_submission_is_valid(self) -> None:
        form = BusShiftForm(data=self._data())
        self.assertTrue(form.is_valid())

    def test_single_stop_is_rejected_with_field_error(self) -> None:
        one_stop = BusStopFactory.create()
        form = BusShiftForm(data=self._data(stops=[one_stop.pk]))
        self.assertFalse(form.is_valid())
        self.assertIn("at least two stops", str(form.errors))

    def test_overlapping_driver_is_rejected_and_creates_nothing(self) -> None:
        BusShift.objects.create(driver=self.driver, bus=BusFactory.create()).stops.set(
            self.clashing_stops
        )

        form = BusShiftForm(data=self._data())

        self.assertFalse(form.is_valid())
        self.assertIn("overlapping shift", str(form.errors))
        self.assertEqual(BusShift.objects.count(), 1)

    def test_overlapping_bus_is_rejected_and_creates_nothing(self) -> None:
        BusShift.objects.create(driver=DriverFactory.create(), bus=self.bus).stops.set(
            self.clashing_stops
        )

        form = BusShiftForm(data=self._data())

        self.assertFalse(form.is_valid())
        self.assertIn("overlapping shift", str(form.errors))
        self.assertEqual(BusShift.objects.count(), 1)

    def test_editing_existing_shift_excludes_itself_from_clash_check(self) -> None:
        shift = BusShift.objects.create(driver=self.driver, bus=self.bus)
        shift.stops.set(self.stops)

        form = BusShiftForm(instance=shift, data=self._data())

        self.assertTrue(form.is_valid())
