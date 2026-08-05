import random

from padam_django.apps.common.management.base import CreateDataBaseCommand
from padam_django.apps.shifts.factories import BusShiftFactory, BusStopFactory


class Command(CreateDataBaseCommand):

    help = "Create a few shifts"

    def handle(self, *args, **options):
        super().handle(*args, **options)
        self.stdout.write(
            f"Creating {self.number} shifts and {self.number ** 2} stops ..."
        )
        stops = BusStopFactory.create_batch(size=self.number**2)
        # Doing this to have different stops, not ideal
        for ind in range(self.number):
            BusShiftFactory.create(stops=random.sample(stops, self.number))
