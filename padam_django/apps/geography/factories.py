from django.utils import timezone
import factory
from faker import Faker
from datetime import timedelta
from . import models


fake = Faker(['fr'])


class PlaceFactory(factory.django.DjangoModelFactory):
    name = factory.LazyFunction(fake.street_name)

    longitude = factory.LazyFunction(fake.longitude)
    latitude = factory.LazyFunction(fake.latitude)

    class Meta:
        model = models.Place

class BusStopFactory(factory.django.DjangoModelFactory):
    name = factory.LazyFunction(fake.street_name)
    place = factory.SubFactory(PlaceFactory)
    arrival_at= factory.LazyFunction(lambda: timezone.now() + timedelta(minutes=fake.random_int(min=1,max=300)))
    
    class Meta:
        model = models.BusStop
        
    