from datetime import datetime, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from padam_django.apps.fleet.factories import BusFactory, DriverFactory
from padam_django.apps.geography.factories import PlaceFactory

from ..factories import BusShiftFactory, BusStopFactory
from ..models import BusShift, BusStop

User = get_user_model()


class BusShiftAdminTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_superuser(
            username="admin",
            email="admin@padam-mobility.fr",
            password="password",
        )
        self.client.force_login(self.user)

        self.bus = BusFactory()
        self.driver = DriverFactory()
        self.place_a = PlaceFactory()
        self.place_b = PlaceFactory()

        self.add_url = reverse("admin:shifts_busshift_add")
        self.base_time = timezone.make_aware(
            datetime(2026, 2, 1, 8, 0),
        )

    def _management_form(self, *, total, initial=0):
        return {
            "stops-TOTAL_FORMS": str(total),
            "stops-INITIAL_FORMS": str(initial),
            "stops-MIN_NUM_FORMS": "0",
            "stops-MAX_NUM_FORMS": "1000",
        }

    def test_admin_can_create_shift_with_two_stops(self):
        data = {
            "bus": self.bus.pk,
            "driver": self.driver.pk,
            **self._management_form(total=2),
            "stops-0-order": "1",
            "stops-0-place": self.place_a.pk,
            "stops-0-scheduled_at_0": "2026-02-01",
            "stops-0-scheduled_at_1": "08:00:00",
            "stops-1-order": "2",
            "stops-1-place": self.place_b.pk,
            "stops-1-scheduled_at_0": "2026-02-01",
            "stops-1-scheduled_at_1": "09:00:00",
        }

        response = self.client.post(self.add_url, data)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(BusShift.objects.count(), 1)
        self.assertEqual(BusStop.objects.count(), 2)

    def test_admin_can_update_shift(self):
        shift = BusShiftFactory(
            bus=self.bus,
            driver=self.driver,
        )
        first_stop = BusStopFactory(
            bus_shift=shift,
            place=self.place_a,
            order=1,
            scheduled_at=self.base_time,
        )
        second_stop = BusStopFactory(
            bus_shift=shift,
            place=self.place_b,
            order=2,
            scheduled_at=self.base_time + timedelta(hours=1),
        )
        change_url = reverse(
            "admin:shifts_busshift_change",
            args=(shift.pk,),
        )

        data = {
            "bus": self.bus.pk,
            "driver": self.driver.pk,
            **self._management_form(total=2, initial=2),
            "stops-0-id": first_stop.pk,
            "stops-0-order": "1",
            "stops-0-place": self.place_a.pk,
            "stops-0-scheduled_at_0": "2026-02-01",
            "stops-0-scheduled_at_1": "08:00:00",
            "stops-1-id": second_stop.pk,
            "stops-1-order": "2",
            "stops-1-place": self.place_b.pk,
            "stops-1-scheduled_at_0": "2026-02-01",
            "stops-1-scheduled_at_1": "10:00:00",
        }

        response = self.client.post(change_url, data)

        self.assertEqual(response.status_code, 302)

        second_stop.refresh_from_db()
        self.assertEqual(
            second_stop.scheduled_at,
            self.base_time + timedelta(hours=2),
        )

    def test_admin_rejects_shift_with_one_stop(self):
        data = {
            "bus": self.bus.pk,
            "driver": self.driver.pk,
            **self._management_form(total=1),
            "stops-0-order": "1",
            "stops-0-place": self.place_a.pk,
            "stops-0-scheduled_at_0": "2026-02-01",
            "stops-0-scheduled_at_1": "08:00:00",
        }

        response = self.client.post(self.add_url, data)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(BusShift.objects.count(), 0)
        self.assertEqual(BusStop.objects.count(), 0)
