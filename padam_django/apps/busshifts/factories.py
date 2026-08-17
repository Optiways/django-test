import factory
from faker import Faker
from datetime import timedelta
from django.utils import timezone

from . import models
from .services import ShiftService
from padam_django.apps.fleet.factories import BusFactory, DriverFactory
from padam_django.apps.geography.factories import PlaceFactory

fake = Faker(['fr'])


class BusShiftFactory(factory.django.DjangoModelFactory):
    
    bus = factory.SubFactory(BusFactory)
    driver = factory.SubFactory(DriverFactory)

    class Meta:
        model = models.BusShift

    @classmethod
    def _create(cls, model_class, *args, **kwargs):
        bus = kwargs.pop('bus')
        driver = kwargs.pop('driver')
        stops_data = kwargs.pop('stops_data', None)

        if not stops_data:
            num_stops = fake.random_int(min=2, max=5)
            base_time = timezone.now().replace(hour=8, minute=0, second=0, microsecond=0) + timedelta(days=fake.random_int(1, 30))

            stops_data = []
            for i in range(num_stops):
                stop_time = base_time + timedelta(hours=i, minutes=fake.random_int(0, 59))
                stops_data.append({
                    'place': PlaceFactory(),
                    'stop_datetime': stop_time,
                })

        return ShiftService.create_bus_shift_with_stops(
            bus=bus,
            driver=driver,
            stops_data=stops_data,
        )

class BusStopFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = models.BusStop

    place = factory.SubFactory(PlaceFactory)
    stop_datetime = factory.LazyFunction(timezone.now)
    bus_shift = factory.SubFactory(BusShiftFactory)