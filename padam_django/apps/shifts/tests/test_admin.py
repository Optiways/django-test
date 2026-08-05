from datetime import datetime, timezone

import django.test
from django.contrib.auth.models import Group

from padam_django.apps.fleet.factories import BusFactory, DriverFactory
from padam_django.apps.shifts.factories import BusStopFactory
from padam_django.apps.shifts.models import BusShift
from padam_django.apps.users.factories import UserFactory


def _at(hour: int, minute: int = 0) -> datetime:
    return datetime(2026, 1, 1, hour, minute, tzinfo=timezone.utc)


class TestBusShiftAdminView(django.test.TestCase):
    def setUp(self) -> None:
        self.manager = UserFactory()
        self.manager.groups.add(Group.objects.get(name="Shift managers"))
        self.client.force_login(self.manager)
        self.driver = DriverFactory.create()
        self.bus = BusFactory.create()
        self.stops = [
            BusStopFactory.create(arrival_time=_at(10, 0), departure_time=_at(10, 5)),
            BusStopFactory.create(arrival_time=_at(11, 0), departure_time=_at(11, 5)),
        ]

    def test_add_view_rejects_overlap_without_creating_a_row(self) -> None:
        BusShift.objects.create(driver=self.driver, bus=self.bus).stops.set(self.stops)
        clashing_stops = [
            BusStopFactory.create(arrival_time=_at(10, 15), departure_time=_at(10, 30)),
            BusStopFactory.create(arrival_time=_at(20, 0), departure_time=_at(20, 5)),
        ]

        response = self.client.post(
            "/shift-admin/shifts/busshift/add/",
            {
                "driver": self.driver.pk,
                "bus": self.bus.pk,
                "stops": [stop.pk for stop in clashing_stops],
            },
        )

        self.assertEqual(response.status_code, 200)  # re-rendered form, not a redirect
        self.assertContains(response, "overlapping shift")
        self.assertEqual(BusShift.objects.count(), 1)

    def test_add_view_accepts_valid_shift(self) -> None:
        driver, bus = DriverFactory.create(), BusFactory.create()
        stops = BusStopFactory.create_batch(2)

        response = self.client.post(
            "/shift-admin/shifts/busshift/add/",
            {
                "driver": driver.pk,
                "bus": bus.pk,
                "stops": [stop.pk for stop in stops],
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(BusShift.objects.count(), 1)
