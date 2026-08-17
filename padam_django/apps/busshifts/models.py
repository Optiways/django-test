from django.core.exceptions import ValidationError
from django.db import models

from padam_django.apps.fleet.models import Bus, Driver
from padam_django.apps.geography.models import Place
from padam_django.apps.common.helpers import normalize_datetime

class BusShift(models.Model):
    bus = models.ForeignKey(Bus, on_delete=models.PROTECT, related_name='bus_shifts')
    driver = models.ForeignKey(Driver, on_delete=models.PROTECT, related_name='bus_shifts')
    departure_time = models.DateTimeField("Departure time", null=True, blank=True)
    arrival_time = models.DateTimeField("Arrival time", null=True, blank=True)

    class Meta:
        verbose_name = "Bus Shift"
        verbose_name_plural = "Bus Shifts"
        indexes = [
            models.Index(fields=['bus', 'departure_time', 'arrival_time']),
            models.Index(fields=['driver', 'departure_time', 'arrival_time']),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(arrival_time__gte=models.F('departure_time')),
                name='busshift_arrival_after_departure',
            ),
        ]

    @property
    def duration(self):
        if self.departure_time and self.arrival_time:
            return self.arrival_time - self.departure_time
        return None

    @property
    def duration_display(self):
        duration = self.duration
        if not duration:
            return "-"
        total_minutes = int(duration.total_seconds() // 60)
        hours, minutes = divmod(total_minutes, 60)
        return f"{hours:02d} hours and {minutes:02d} minutes"
    
    def sync_times(self):
        from .services import ShiftService
        updated_shift = ShiftService.recalculate_bus_shift_times(self.pk)
        self.departure_time = updated_shift.departure_time
        self.arrival_time = updated_shift.arrival_time
    
    @staticmethod
    def validate_minimum_stops(stop_count):
        if stop_count < 2:
            raise ValidationError("A bus shift must have at least 2 stops.")

    def clean(self):
        super().clean()
        from .services import ShiftService

        if not self.bus:
            raise ValidationError("A Bus must be assigned to the shift.")
        if not self.driver:
            raise ValidationError("A Driver must be assigned to the shift.")

        # On update
        if self.pk is not None:
            stops_data = list(self.bus_stops.values('place', 'stop_datetime'))
            if stops_data:
                departure_time, arrival_time = ShiftService.validate_shift_data(
                    bus=self.bus,
                    driver=self.driver,
                    stops_data=stops_data,
                    exclude_pk=self.pk,
                )
                self.departure_time = departure_time
                self.arrival_time = arrival_time

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"Bus Shift: {self.bus.licence_plate} driven by {self.driver.user.username} (id: {self.pk})"


class BusStop(models.Model):
    place = models.ForeignKey(Place, on_delete=models.PROTECT, related_name='bus_stops')
    stop_datetime = models.DateTimeField("Stop datetime")
    bus_shift = models.ForeignKey(BusShift, on_delete=models.CASCADE, related_name='bus_stops')

    class Meta:
        verbose_name = "Bus Stop"
        verbose_name_plural = "Bus Stops"
        indexes = [
            models.Index(fields=['bus_shift', 'stop_datetime']),
        ]

    def clean(self):
        super().clean()
        self.stop_datetime = normalize_datetime(self.stop_datetime)

    def save(self, *args, **kwargs):
        self.full_clean()        
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Bus Stop: {self.place.name} (id: {self.pk})"
