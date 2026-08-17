from datetime import datetime

from django.contrib import admin
from django.core.exceptions import ValidationError
from django.test import RequestFactory, TestCase
from django.utils import timezone

from padam_django.apps.busshifts.admin import BusStopInline
from padam_django.apps.busshifts.models import BusShift
from padam_django.apps.busshifts.services import ShiftService

from padam_django.apps.busshifts.factories import BusShiftFactory
from padam_django.apps.fleet.factories import BusFactory, DriverFactory
from padam_django.apps.geography.factories import PlaceFactory
from padam_django.apps.users.factories import UserFactory


class ShiftServiceValidationTests(TestCase):

    def test_validate_shift_data_requires_at_least_two_stops(self):
        bus = BusFactory()
        driver = DriverFactory()
        stops_data = [
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 1, 8, 30, tzinfo=timezone.utc)},
        ]

        with self.assertRaisesMessage(ValidationError, "A bus shift must have at least 2 stops."):
            ShiftService.validate_shift_data(bus, driver, stops_data)

    def test_create_bus_shift_with_two_stops_is_valid(self):
        bus = BusFactory()
        driver = DriverFactory()
        stops_data = [
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 1, 8, 30, tzinfo=timezone.utc)},
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 1, 10, 15, tzinfo=timezone.utc)},
        ]

        bus_shift = ShiftService.create_bus_shift_with_stops(bus, driver, stops_data)

        self.assertEqual(
            bus_shift.departure_time,
            datetime(2024, 1, 1, 8, 30, tzinfo=timezone.utc),
        )
        self.assertEqual(
            bus_shift.arrival_time,
            datetime(2024, 1, 1, 10, 15, tzinfo=timezone.utc),
        )
        self.assertEqual(bus_shift.duration_display, "01 hours and 45 minutes")
        self.assertEqual(bus_shift.bus_stops.count(), 2)

    def test_create_bus_shift_with_more_than_two_stops_is_valid(self):
        bus = BusFactory()
        driver = DriverFactory()
        stops_data = [
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 1, 8, 30, tzinfo=timezone.utc)},
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 1, 10, 15, tzinfo=timezone.utc)},
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 1, 12, 0, tzinfo=timezone.utc)},
        ]

        bus_shift = ShiftService.create_bus_shift_with_stops(bus, driver, stops_data)

        self.assertEqual(
            bus_shift.departure_time,
            datetime(2024, 1, 1, 8, 30, tzinfo=timezone.utc),
        )
        self.assertEqual(
            bus_shift.arrival_time,
            datetime(2024, 1, 1, 12, 0, tzinfo=timezone.utc),
        )
        self.assertEqual(bus_shift.duration_display, "03 hours and 30 minutes")
        self.assertEqual(bus_shift.bus_stops.count(), 3)

    def test_driver_cannot_overlap_another_shift(self):
        driver = DriverFactory()
        bus1, bus2 = BusFactory(), BusFactory()

        BusShiftFactory(
            driver=driver,
            bus=bus1,
            stops_data=[
                {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 2, 13, 0, tzinfo=timezone.utc)},
                {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 2, 15, 0, tzinfo=timezone.utc)},
            ],
        )

        overlapping_stops = [
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 2, 14, 30, tzinfo=timezone.utc)},
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 2, 15, 30, tzinfo=timezone.utc)},
        ]
        with self.assertRaisesMessage(ValidationError, f"This driver ({driver}) is already assigned during this time range."):
            ShiftService.validate_shift_data(bus2, driver, overlapping_stops)

        valid_stops_before = [
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 2, 11, 0, tzinfo=timezone.utc)},
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 2, 12, 0, tzinfo=timezone.utc)},
        ]
        dep, arr = ShiftService.validate_shift_data(bus2, driver, valid_stops_before)
        self.assertEqual(dep, datetime(2024, 1, 2, 11, 0, tzinfo=timezone.utc))
        self.assertEqual(arr, datetime(2024, 1, 2, 12, 0, tzinfo=timezone.utc))

        valid_stops_after = [
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 2, 16, 0, tzinfo=timezone.utc)},
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 2, 18, 30, tzinfo=timezone.utc)},
        ]
        dep, arr = ShiftService.validate_shift_data(bus2, driver, valid_stops_after)
        self.assertEqual(dep, datetime(2024, 1, 2, 16, 0, tzinfo=timezone.utc))
        self.assertEqual(arr, datetime(2024, 1, 2, 18, 30, tzinfo=timezone.utc))

    def test_bus_cannot_overlap_another_shift(self):
        bus = BusFactory()
        driver1, driver2 = DriverFactory(), DriverFactory()

        BusShiftFactory(
            bus=bus,
            driver=driver1,
            stops_data=[
                {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 3, 13, 0, tzinfo=timezone.utc)},
                {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 3, 15, 0, tzinfo=timezone.utc)},
            ],
        )

        overlapping_stops = [
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 3, 14, 30, tzinfo=timezone.utc)},
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 3, 15, 30, tzinfo=timezone.utc)},
        ]
        with self.assertRaisesMessage(ValidationError, f"This bus ({bus}) is already assigned during this time range."):
            ShiftService.validate_shift_data(bus, driver2, overlapping_stops)

        valid_stops_before = [
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 3, 11, 0, tzinfo=timezone.utc)},
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 3, 12, 0, tzinfo=timezone.utc)},
        ]
        dep, arr = ShiftService.validate_shift_data(bus, driver2, valid_stops_before)
        self.assertEqual(dep, datetime(2024, 1, 3, 11, 0, tzinfo=timezone.utc))
        self.assertEqual(arr, datetime(2024, 1, 3, 12, 0, tzinfo=timezone.utc))

        valid_stops_after = [
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 3, 16, 0, tzinfo=timezone.utc)},
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 3, 18, 30, tzinfo=timezone.utc)},
        ]
        dep, arr = ShiftService.validate_shift_data(bus, driver2, valid_stops_after)
        self.assertEqual(dep, datetime(2024, 1, 3, 16, 0, tzinfo=timezone.utc))
        self.assertEqual(arr, datetime(2024, 1, 3, 18, 30, tzinfo=timezone.utc))

    def test_validate_shift_data_requires_bus_and_driver(self):
        bus = BusFactory()
        driver = DriverFactory()
        stops_data = [
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 1, 8, 30, tzinfo=timezone.utc)},
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 1, 10, 0, tzinfo=timezone.utc)},
        ]

        with self.assertRaisesMessage(ValidationError, "A Bus must be assigned to the shift."):
            ShiftService.validate_shift_data(None, driver, stops_data)

        with self.assertRaisesMessage(ValidationError, "A Driver must be assigned to the shift."):
            ShiftService.validate_shift_data(bus, None, stops_data)

    def test_validate_shift_data_rejects_missing_stop_datetime(self):
        bus = BusFactory()
        driver = DriverFactory()
        stops_data = [
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 1, 8, 30, tzinfo=timezone.utc)},
            {'place': PlaceFactory(), 'stop_datetime': None},
        ]

        with self.assertRaisesMessage(ValidationError, "All stops must include a valid date/time."):
            ShiftService.validate_shift_data(bus, driver, stops_data)

    def test_shift_edge_to_edge_times_do_not_overlap(self):
        driver = DriverFactory()
        bus1, bus2 = BusFactory(), BusFactory()

        BusShiftFactory(
            driver=driver,
            bus=bus1,
            stops_data=[
                {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 2, 8, 0, tzinfo=timezone.utc)},
                {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 2, 10, 0, tzinfo=timezone.utc)},
            ],
        )

        exact_edge_stops = [
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 2, 10, 0, tzinfo=timezone.utc)},
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 2, 12, 0, tzinfo=timezone.utc)},
        ]
        dep, arr = ShiftService.validate_shift_data(bus2, driver, exact_edge_stops)
        self.assertEqual(dep, datetime(2024, 1, 2, 10, 0, tzinfo=timezone.utc))
        self.assertEqual(arr, datetime(2024, 1, 2, 12, 0, tzinfo=timezone.utc))

    def test_validate_shift_data_with_exclude_pk_allows_self_update(self):
        driver = DriverFactory()
        bus = BusFactory()

        shift = BusShiftFactory(
            driver=driver,
            bus=bus,
            stops_data=[
                {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 2, 13, 0, tzinfo=timezone.utc)},
                {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 2, 15, 0, tzinfo=timezone.utc)},
            ],
        )

        updated_stops = [
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 2, 13, 30, tzinfo=timezone.utc)},
            {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 2, 15, 30, tzinfo=timezone.utc)},
        ]
        dep, arr = ShiftService.validate_shift_data(bus, driver, updated_stops, exclude_pk=shift.pk)
        self.assertEqual(dep, datetime(2024, 1, 2, 13, 30, tzinfo=timezone.utc))
        self.assertEqual(arr, datetime(2024, 1, 2, 15, 30, tzinfo=timezone.utc))

    def test_recalculate_bus_shift_times_updates_shift_bounds(self):
        driver = DriverFactory()
        bus = BusFactory()

        shift = BusShiftFactory(
            driver=driver,
            bus=bus,
            stops_data=[
                {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 1, 8, 0, tzinfo=timezone.utc)},
                {'place': PlaceFactory(), 'stop_datetime': datetime(2024, 1, 1, 10, 0, tzinfo=timezone.utc)},
            ]
        )

        from padam_django.apps.busshifts.factories import BusStopFactory
        BusStopFactory(
            bus_shift=shift,
            stop_datetime=datetime(2024, 1, 1, 12, 30, tzinfo=timezone.utc),
        )

        updated_shift = ShiftService.recalculate_bus_shift_times(shift.pk)

        self.assertEqual(updated_shift.arrival_time, datetime(2024, 1, 1, 12, 30, tzinfo=timezone.utc))
        self.assertEqual(updated_shift.departure_time, datetime(2024, 1, 1, 8, 0, tzinfo=timezone.utc))

class BusShiftAdminFormsetTests(TestCase):

    def test_admin_inline_formset_blocks_driver_overlap(self):
        driver = DriverFactory()
        bus = BusFactory()
        bus2 = BusFactory()
        user = UserFactory(is_staff=True, is_superuser=True)
        place1, place2 = PlaceFactory(), PlaceFactory()

        BusShiftFactory(
            driver=driver,
            bus=bus,
            stops_data=[
                {'place': place1, 'stop_datetime': datetime(2024, 1, 2, 9, 0, tzinfo=timezone.utc)},
                {'place': place2, 'stop_datetime': datetime(2024, 1, 2, 11, 0, tzinfo=timezone.utc)},
            ],
        )

        request = RequestFactory().get('/')
        request.user = user

        new_shift = BusShift(driver=driver, bus=bus2)
        inline = BusStopInline(BusShift, admin.site)
        formset_class = inline.get_formset(request=request)

        formset = formset_class(
            data={
                'busstop_set-TOTAL_FORMS': '2',
                'busstop_set-INITIAL_FORMS': '0',
                'busstop_set-MIN_NUM_FORMS': '0',
                'busstop_set-MAX_NUM_FORMS': '1000',
                'busstop_set-0-place': str(place1.pk),
                'busstop_set-0-stop_datetime_0': '2024-01-02',
                'busstop_set-0-stop_datetime_1': '10:00:00',
                'busstop_set-1-place': str(place2.pk),
                'busstop_set-1-stop_datetime_0': '2024-01-02',
                'busstop_set-1-stop_datetime_1': '12:00:00',
            },
            instance=new_shift,
            prefix='busstop_set',
        )

        self.assertFalse(formset.is_valid())
        self.assertIn(
            'This driver',
            str(formset.non_form_errors()),
        )

    def test_admin_inline_formset_blocks_bus_overlap(self):
        bus = BusFactory()
        driver = DriverFactory()
        driver2 = DriverFactory()
        user = UserFactory(is_staff=True, is_superuser=True)
        place1, place2 = PlaceFactory(), PlaceFactory()

        BusShiftFactory(
            bus=bus,
            driver=driver,
            stops_data=[
                {'place': place1, 'stop_datetime': datetime(2024, 1, 4, 9, 0, tzinfo=timezone.utc)},
                {'place': place2, 'stop_datetime': datetime(2024, 1, 4, 11, 0, tzinfo=timezone.utc)},
            ],
        )

        request = RequestFactory().get('/')
        request.user = user

        new_shift = BusShift(bus=bus, driver=driver2)
        inline = BusStopInline(BusShift, admin.site)
        formset_class = inline.get_formset(request=request)

        formset = formset_class(
            data={
                'busstop_set-TOTAL_FORMS': '2',
                'busstop_set-INITIAL_FORMS': '0',
                'busstop_set-MIN_NUM_FORMS': '0',
                'busstop_set-MAX_NUM_FORMS': '1000',
                'busstop_set-0-place': str(place1.pk),
                'busstop_set-0-stop_datetime_0': '2024-01-04',
                'busstop_set-0-stop_datetime_1': '10:00:00',
                'busstop_set-1-place': str(place2.pk),
                'busstop_set-1-stop_datetime_0': '2024-01-04',
                'busstop_set-1-stop_datetime_1': '12:00:00',
            },
            instance=new_shift,
            prefix='busstop_set',
        )

        self.assertFalse(formset.is_valid())
        self.assertIn(
            'This bus',
            str(formset.non_form_errors()),
        )
