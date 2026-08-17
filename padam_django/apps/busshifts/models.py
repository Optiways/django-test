from django.db import models

from padam_django.apps.fleet.models import Bus, Driver
from padam_django.apps.geography.models import Place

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

    def __str__(self):
        return f"Bus Stop: {self.place.name} (id: {self.pk})"
