from datetime import datetime, timedelta

from django.db import models

from padam_django.apps.fleet.models import Bus, Driver
from padam_django.apps.geography.models import Place


class BusStop(models.Model):
    place = models.ForeignKey(Place, on_delete=models.CASCADE, related_name="bus_stop")
    arrival_time = models.DateTimeField()
    departure_time = models.DateTimeField()

    class Meta:
        db_table = "bus_stop"
        ordering = ["arrival_time"]
        constraints = [
            models.CheckConstraint(
                check=models.Q(arrival_time__lt=models.F("departure_time")),
                name="bus_stop_arrival_time__lt_departure_time",
            )
        ]

    def __str__(self) -> str:
        return f"{self.place.name} - {self.arrival_time} - {self.departure_time}"


class BusShift(models.Model):
    driver = models.ForeignKey(
        Driver, on_delete=models.CASCADE, related_name="bus_shift"
    )
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name="bus_shift")
    stops = models.ManyToManyField(BusStop)

    class Meta:
        db_table = "bus_shift"
        permissions = (("can_manage_shifts", "Can manage shifts"),)

    @property
    def start_time(self) -> datetime:
        return self.stops.order_by("departure_time").first().departure_time

    @property
    def end_time(self) -> datetime:
        return self.stops.order_by("arrival_time").last().arrival_time

    @property
    def duration(self) -> timedelta:
        return self.end_time - self.start_time
