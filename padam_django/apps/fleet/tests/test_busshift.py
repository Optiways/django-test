from datetime import datetime, timedelta
from django.test import TestCase
from django.core.exceptions import ValidationError
from django.utils import timezone

from padam_django.apps.fleet.models import Bus, Driver, BusShift, BusStop
from padam_django.apps.geography.models import Place
from padam_django.apps.users.models import User


class BusShiftValidationTest(TestCase):

    def setUp(self):
        self.base_time = timezone.make_aware(datetime(1995, 9, 1, 9, 0, 0))

        self.hogwarts = Place.objects.create(
            name='Hogwarts Castle',
            latitude=57.1103,
            longitude=-3.9403
        )
        self.hogsmeade = Place.objects.create(
            name='Hogsmeade Village',
            latitude=57.1200,
            longitude=-3.9500
        )
        self.diagon_alley = Place.objects.create(
            name='Diagon Alley',
            latitude=51.5074,
            longitude=-0.1278
        )
        self.kings_cross = Place.objects.create(
            name="King's Cross Station",
            latitude=51.5308,
            longitude=-0.1238
        )

    def create_driver(self, username, password='hogwarts123'):
        user = User.objects.create_user(username=username, password=password)
        return Driver.objects.create(user=user)

    def create_bus(self, plate):
        return Bus.objects.create(licence_plate=plate)

    def create_shift_with_stops(self, bus, driver, stop_data):
        shift = BusShift.objects.create(bus=bus, driver=driver)
        for place, time_offset, order in stop_data:
            BusStop.objects.create(
                shift=shift,
                place=place,
                time=self.base_time + time_offset,
                order=order
            )
        return shift

    def test_minimum_two_stops_required(self):
        """Test : Un shift doit avoir au moins 2 arrêts"""
        hagrid = self.create_driver('rubeus.hagrid')
        knight_bus = self.create_bus('KNIGHT-BUS')
        journey = BusShift.objects.create(bus=knight_bus, driver=hagrid)

        BusStop.objects.create(
            shift=journey,
            place=self.hogwarts,
            time=self.base_time,
            order=1
        )

        with self.assertRaises(ValidationError) as context:
            journey.clean()

        self.assertIn("au moins deux arrêts", str(context.exception))

    def test_bus_overlap_detection(self):
        """Test : Un bus ne peut pas avoir deux shifts qui se chevauchent"""
        harry = self.create_driver('harry.potter')
        ron = self.create_driver('ron.weasley')
        hogwarts_express = self.create_bus('HOGWARTS-EXP')

        self.create_shift_with_stops(
            hogwarts_express,
            harry,
            [
                (self.kings_cross, timedelta(hours=0), 1),
                (self.hogwarts, timedelta(hours=6), 2)
            ]
        )

        conflicting_trip = BusShift.objects.create(bus=hogwarts_express, driver=ron)
        overlapping_stop = BusStop(
            shift=conflicting_trip,
            place=self.diagon_alley,
            time=self.base_time + timedelta(hours=3),
            order=1
        )

        with self.assertRaises(ValidationError) as context:
            overlapping_stop.clean()

        self.assertIn("bus", str(context.exception).lower())
        self.assertIn("assigné", str(context.exception).lower())

    def test_driver_overlap_detection(self):
        """Test : Un chauffeur ne peut pas avoir deux shifts qui se chevauchent"""
        hermione = self.create_driver('hermione.granger')
        thestral_carriage = self.create_bus('THESTRAL-01')
        hippogriff_carriage = self.create_bus('HIPPOGRIFF-01')

        self.create_shift_with_stops(
            thestral_carriage,
            hermione,
            [
                (self.hogsmeade, timedelta(hours=0), 1),
                (self.hogwarts, timedelta(hours=4), 2)
            ]
        )

        impossible_route = BusShift.objects.create(bus=hippogriff_carriage, driver=hermione)
        double_booking = BusStop(
            shift=impossible_route,
            place=self.diagon_alley,
            time=self.base_time + timedelta(hours=2),
            order=1
        )

        with self.assertRaises(ValidationError) as context:
            double_booking.clean()

        self.assertIn("chauffeur", str(context.exception).lower())
        self.assertIn("assigné", str(context.exception).lower())
