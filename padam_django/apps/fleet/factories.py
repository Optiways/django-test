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

    @factory.post_generation
    def bus_stops(self,create,extracted,**kwargs):
        if not create:
            return
        if extracted:
            for stop in extracted:
                self.bus_stops.add(stop)
        else:
            bus_stop1 = BusStopFactory(arrival_at=timezone.now())
            bus_stop2 = BusStopFactory(arrival_at=timezone.now() + timedelta(minutes=30))
            self.bus_stops.add(bus_stop1,bus_stop2)