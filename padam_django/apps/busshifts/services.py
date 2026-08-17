from django.core.exceptions import ValidationError
from django.db import transaction

from .models import BusShift, BusStop

from padam_django.apps.common.helpers import normalize_datetime


class ShiftService:
    @staticmethod
    def _validate_shift_overlap(resource_field, resource_value, departure_time, arrival_time, exclude_pk=None, resource_name="resource"):
        if not resource_value or not departure_time or not arrival_time:
            raise ValidationError("A bus shift must have both departure and arrival times.")

        qs = BusShift.objects.filter(
            **{resource_field: resource_value},
            departure_time__lt=arrival_time,
            arrival_time__gt=departure_time,
        )
        if exclude_pk is not None:
            qs = qs.exclude(pk=exclude_pk)

        if qs.exists():
            raise ValidationError( f"This {resource_name} ({resource_value}) is already assigned during this time range.")

    @staticmethod
    def _validate_driver_availability(driver, departure_time, arrival_time, exclude_pk=None):
        ShiftService._validate_shift_overlap(
            resource_field='driver',
            resource_value=driver,
            departure_time=departure_time,
            arrival_time=arrival_time,
            exclude_pk=exclude_pk,
            resource_name='driver',
        )

    @staticmethod
    def _validate_bus_availability(bus, departure_time, arrival_time, exclude_pk=None):
        ShiftService._validate_shift_overlap(
            resource_field='bus',
            resource_value=bus,
            departure_time=departure_time,
            arrival_time=arrival_time,
            exclude_pk=exclude_pk,
            resource_name='bus',
        )

    @classmethod
    def validate_shift_data(cls, bus, driver, stops_data, exclude_pk=None):
        if not bus:
            raise ValidationError("A Bus must be assigned to the shift.")
        if not driver:
            raise ValidationError("A Driver must be assigned to the shift.")

        BusShift.validate_minimum_stops(len(stops_data))

        stop_datetimes = [stop['stop_datetime'] for stop in stops_data if stop.get('stop_datetime')]
        if len(stop_datetimes) < len(stops_data):
            raise ValidationError("All stops must include a valid date/time.")

        departure_time = min(stop_datetimes)
        arrival_time = max(stop_datetimes)

        ShiftService._validate_driver_availability(driver, departure_time, arrival_time, exclude_pk=exclude_pk)
        ShiftService._validate_bus_availability(bus, departure_time, arrival_time, exclude_pk=exclude_pk)

        return departure_time, arrival_time

    @classmethod
    @transaction.atomic
    def create_bus_shift_with_stops(cls, bus, driver, stops_data):
        departure_time, arrival_time = cls.validate_shift_data(bus, driver, stops_data)

        shift = BusShift.objects.create(
            bus=bus,
            driver=driver,
            departure_time=departure_time,
            arrival_time=arrival_time,
        )

        bus_stops = [
            BusStop(
                bus_shift=shift,
                place=stop['place'],
                stop_datetime=normalize_datetime(stop['stop_datetime']),
            )
            for stop in stops_data
        ]
        BusStop.objects.bulk_create(bus_stops)

        return shift

    @classmethod
    @transaction.atomic
    def recalculate_bus_shift_times(cls, bus_shift_id):
        shift = BusShift.objects.get(pk=bus_shift_id)

        stops_data = list(
            shift.bus_stops.values('place', 'stop_datetime')
        )

        departure_time, arrival_time = cls.validate_shift_data(
            bus=shift.bus,
            driver=shift.driver,
            stops_data=stops_data,
            exclude_pk=shift.pk,
        )

        BusShift.objects.filter(pk=bus_shift_id).update(
            departure_time=departure_time,
            arrival_time=arrival_time,
        )

        shift.refresh_from_db(fields=['departure_time', 'arrival_time'])
        return shift