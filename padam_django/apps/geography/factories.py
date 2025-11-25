import factory
from faker import Faker

from . import models


fake = Faker(['fr'])


class PlaceFactory(factory.django.DjangoModelFactory):
    name = factory.LazyFunction(fake.street_name)

    longitude = factory.LazyFunction(fake.longitude)
    latitude = factory.LazyFunction(fake.latitude)

    class Meta:
        model = models.Place

class BusStopFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = models.BusStop
        
    place = factory.SubFactory(PlaceFactory)