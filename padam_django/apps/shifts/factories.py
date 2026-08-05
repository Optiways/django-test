import datetime

import factory
from django.utils.timezone import now
from faker import Faker

from . import models

fake = Faker(["fr"])


class BusStopFactory(factory.django.DjangoModelFactory):
    place = factory.SubFactory("padam_django.apps.geography.factories.PlaceFactory")
    arrival_time = factory.Faker(
        "date_time_between", start_date=now().date(), tzinfo=datetime.timezone.utc
    )
    departure_time = factory.LazyAttribute(
        lambda o: o.arrival_time
        + datetime.timedelta(minutes=fake.random_int(min=1, max=3))
    )

    class Meta:
        model = models.BusStop


class BusShiftFactory(factory.django.DjangoModelFactory):
    driver = factory.SubFactory("padam_django.apps.fleet.factories.DriverFactory")
    bus = factory.SubFactory("padam_django.apps.fleet.factories.BusFactory")

    @factory.post_generation
    def stops(self, create: bool, extracted: list, **kwargs: dict):
        if not create or not extracted:
            return
        self.stops.add(*extracted)

    class Meta:
        model = models.BusShift
