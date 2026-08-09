import factory
from faker import Faker

from . import models


fake = Faker(['fr'])


class DriverFactory(factory.django.DjangoModelFactory):
    user = factory.SubFactory('padam_django.apps.users.factories.UserFactory')

    class Meta:
        model = models.Driver


class BusFactory(factory.django.DjangoModelFactory):
    licence_plate = factory.LazyFunction(fake.license_plate)

    class Meta:
        model = models.Bus


class BusShiftFactory(factory.django.DjangoModelFactory):
    bus = factory.SubFactory(BusFactory)
    driver = factory.SubFactory(DriverFactory)

    class Meta:
        model = models.BusShift


class BusStopFactory(factory.django.DjangoModelFactory):
    place = factory.SubFactory('padam_django.apps.geography.factories.PlaceFactory')
    bus_shift = factory.SubFactory(BusShiftFactory)
    name = factory.LazyFunction(fake.street_name)
    departure_time = factory.LazyFunction(fake.date_time)

    class Meta:
        model = models.BusStop

