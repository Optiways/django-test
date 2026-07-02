import random
from datetime import timedelta

import factory
from django.utils import timezone

from padam_django.apps.fleet.factories import BusFactory, DriverFactory
from padam_django.apps.geography.factories import PlaceFactory

from .models import BusShift, BusStop


class BusShiftFactory(factory.django.DjangoModelFactory):
    bus = factory.SubFactory(BusFactory)
    driver = factory.SubFactory(DriverFactory)
    departure_time = factory.LazyFunction(
        lambda: timezone.now() - timedelta(
            days=random.randint(0, 60),
            hours=random.randint(0, 23),
        )
    )
    arrival_time = factory.LazyAttribute(
        lambda obj: obj.departure_time + timedelta(hours=random.randint(1, 8))
    )

    class Meta:
        model = BusShift

    @factory.post_generation
    def stops(self, create, extracted, **kwargs):
        """Create three evenly-spaced stops: departure, midpoint, arrival."""
        if not create:
            return
        mid_time = self.departure_time + (self.arrival_time - self.departure_time) / 2
        BusStop.objects.bulk_create([
            BusStop(shift=self, place=PlaceFactory(), arrival_time=self.departure_time, order=1),
            BusStop(shift=self, place=PlaceFactory(), arrival_time=mid_time, order=2),
            BusStop(shift=self, place=PlaceFactory(), arrival_time=self.arrival_time, order=3),
        ])


class BusStopFactory(factory.django.DjangoModelFactory):
    shift = factory.SubFactory(BusShiftFactory)
    place = factory.SubFactory(PlaceFactory)
    arrival_time = factory.LazyAttribute(lambda obj: obj.shift.departure_time)
    order = factory.Sequence(lambda n: n + 1)

    class Meta:
        model = BusStop
