import factory
from faker import Faker
from datetime import timedelta
from django.utils import timezone
from . import models
from ..geography.factories import BusStopFactory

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
    class Meta:
        model = models.BusShift
        
    bus = factory.SubFactory(BusFactory)
    driver = factory.SubFactory(DriverFactory)
    departure_time = factory.LazyFunction(lambda: timezone.now())
    arrival_time = factory.LazyAttribute(
        lambda obj: obj.departure_time + timedelta(hours=2)
    )

    @factory.post_generation
    def bus_stop(self,create,extracted,**kwargs):
        if not create:
            return
        if extracted:
            for stop in extracted:
                self.bus_stop.add(stop)
        else:
            self.bus_stop.add(BusStopFactory(),BusStopFactory())