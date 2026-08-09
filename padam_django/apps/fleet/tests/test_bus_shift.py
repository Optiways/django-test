from datetime import timedelta
from django.core.exceptions import ValidationError
from django.forms.models import inlineformset_factory
from django.test import TestCase
from django.utils import timezone

from padam_django.apps.fleet.admin import BusStopInlineFormSet
from padam_django.apps.fleet.factories import BusFactory, BusShiftFactory, BusStopFactory, DriverFactory
from padam_django.apps.fleet.models import BusShift, BusStop


class BusShiftTestCase(TestCase):


    def setUp(self):
        self.bus = BusFactory()
        self.driver = DriverFactory()
        self.now = timezone.now()

    def test_shift_timing_and_duration_calculation(self):
        shift = BusShiftFactory(bus=self.bus, driver=self.driver)

        stop1_time = self.now
        stop2_time = self.now + timedelta(hours=2)

        BusStopFactory(bus_shift=shift, departure_time=stop1_time)
        BusStopFactory(bus_shift=shift, departure_time=stop2_time)

        shift.refresh_from_db()
        self.assertEqual(shift.departure_time, stop1_time)
        self.assertEqual(shift.arrival_time, stop2_time)
        self.assertEqual(shift.duration, timedelta(hours=2))

    def test_bus_overlap_validation(self):
        shift1 = BusShiftFactory(bus=self.bus, driver=self.driver)
        BusStopFactory(bus_shift=shift1, departure_time=self.now)
        BusStopFactory(bus_shift=shift1, departure_time=self.now + timedelta(hours=3))

        shift1.refresh_from_db()

        # Create shift2 for the same bus that overlaps with shift1
        shift2 = BusShiftFactory(bus=self.bus, driver=DriverFactory())
        BusStopFactory(bus_shift=shift2, departure_time=self.now + timedelta(hours=1))
        BusStopFactory(bus_shift=shift2, departure_time=self.now + timedelta(hours=4))

        shift2.refresh_from_db()

        with self.assertRaises(ValidationError):
            shift2.clean()

    def test_non_overlapping_bus_shifts_allowed(self):
        shift1 = BusShiftFactory(bus=self.bus, driver=self.driver)
        BusStopFactory(bus_shift=shift1, departure_time=self.now)
        BusStopFactory(bus_shift=shift1, departure_time=self.now + timedelta(hours=2))
        shift1.refresh_from_db()

        shift2 = BusShiftFactory(bus=self.bus, driver=DriverFactory())
        BusStopFactory(bus_shift=shift2, departure_time=self.now + timedelta(hours=3))
        BusStopFactory(bus_shift=shift2, departure_time=self.now + timedelta(hours=5))
        shift2.refresh_from_db()

        # clean() should pass without raising ValidationError
        try:
            shift2.clean()
        except ValidationError:
            self.fail("clean() raised ValidationError unexpectedly for non-overlapping shifts.")

    def test_minimum_two_stops_validation(self):

        shift = BusShiftFactory(bus=self.bus, driver=self.driver)
        formset_class = inlineformset_factory(
            BusShift,
            BusStop,
            formset=BusStopInlineFormSet,
            fields=['place', 'name', 'departure_time']
        )
        formset_data = {
            'stops-TOTAL_FORMS': '1',
            'stops-INITIAL_FORMS': '0',
            'stops-MIN_NUM_FORMS': '0',
            'stops-MAX_NUM_FORMS': '1000',
            'stops-0-name': 'Stop 1',
        }
        formset = formset_class(data=formset_data, instance=shift, prefix='stops')
        self.assertFalse(formset.is_valid())

    def test_duplicate_bus_stops_same_place_allowed(self):
        from padam_django.apps.geography.factories import PlaceFactory
        place = PlaceFactory()
        shift = BusShiftFactory(bus=self.bus, driver=self.driver)

        stop1 = BusStopFactory(bus_shift=shift, place=place, departure_time=self.now)
        stop2 = BusStopFactory(bus_shift=shift, place=place, departure_time=self.now + timedelta(hours=1))

        self.assertEqual(shift.stops.count(), 2)
        self.assertEqual(stop1.place, stop2.place)

    def test_delete_bus_shift_with_stops(self):
        shift = BusShiftFactory(bus=self.bus, driver=self.driver)
        BusStopFactory(bus_shift=shift, departure_time=self.now)
        BusStopFactory(bus_shift=shift, departure_time=self.now + timedelta(hours=1))

        shift_id = shift.pk
        shift.delete()

        self.assertFalse(BusShift.objects.filter(pk=shift_id).exists())



