import django.test
from django.db.utils import IntegrityError

from padam_django.apps.geography.factories import PlaceFactory
from padam_django.apps.shifts.models import BusStop

from .utils import _at


class BusStopTest(django.test.TestCase):
    def setUp(self) -> None:
        self.place = PlaceFactory.create()

    def test_bus_stop_departure_time_must_be_smaller_than_arrival(self) -> None:
        with self.assertRaises(IntegrityError):
            BusStop.objects.create(
                place=self.place, arrival_time=_at(15, 0), departure_time=_at(14, 0)
            )
