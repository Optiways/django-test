from padam_django.apps.common.management.base import CreateDataBaseCommand
from padam_django.apps.transport.factories import BusShiftFactory


class Command(CreateDataBaseCommand):

    help = 'Create sample bus shifts with stops'

    def handle(self, *args, **options):
        super().handle(*args, **options)
        self.stdout.write(f'Creating {self.number} bus shifts ...')
        BusShiftFactory.create_batch(size=self.number)
        self.stdout.write(self.style.SUCCESS(f'Successfully created {self.number} bus shifts.'))
