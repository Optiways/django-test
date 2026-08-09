import factory
from django.contrib.gis.geos import Point
from faker import Faker

from . import models

fake = Faker(['fr'])


class PlaceFactory(factory.django.DjangoModelFactory):
    name = factory.LazyFunction(fake.street_name)
    location = factory.LazyFunction(
        lambda: Point(
            float(fake.longitude()),
            float(fake.latitude()),
            srid=4326
        )
    )

    class Meta:
        model = models.Place
