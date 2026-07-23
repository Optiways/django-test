import factory
from django.utils import timezone

from . import models


class BusShiftFactory(factory.django.DjangoModelFactory):
    bus = factory.SubFactory("padam_django.apps.fleet.factories.BusFactory")
    driver = factory.SubFactory("padam_django.apps.fleet.factories.DriverFactory")

    class Meta:
        model = models.BusShift


class BusStopFactory(factory.django.DjangoModelFactory):
    bus_shift = factory.SubFactory(BusShiftFactory)
    place = factory.SubFactory("padam_django.apps.geography.factories.PlaceFactory")
    scheduled_at = factory.LazyFunction(timezone.now)
    order = factory.Sequence(lambda n: n + 1)

    class Meta:
        model = models.BusStop
