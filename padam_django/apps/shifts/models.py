from datetime import datetime, timedelta
from typing import Optional

from django.db import models


class BusShift(models.Model):
    bus = models.ForeignKey('fleet.Bus', on_delete=models.PROTECT, related_name='shifts')
    driver = models.ForeignKey('fleet.Driver', on_delete=models.PROTECT, related_name='shifts')

    class Meta:
        verbose_name = "Bus shift"
        verbose_name_plural = "Bus shifts"

    def __str__(self) -> str:
        return f"BusShift: {self.bus} / {self.driver} (id: {self.pk})"

    @property
    def departure_at(self) -> Optional[datetime]:
        """Return the datetime of the first stop."""
        first_stop = self.stops.order_by("order").first()
        return first_stop.scheduled_at if first_stop else None

    @property
    def arrival_at(self) -> Optional[datetime]:
        """Return the datetime of the last stop."""
        last_stop = self.stops.order_by("order").last()
        return last_stop.scheduled_at if last_stop else None

    @property
    def duration(self) -> Optional[timedelta]:
        """Return the duration between departure and arrival."""
        departure, arrival = self.departure_at, self.arrival_at
        if departure is None or arrival is None:
            return None
        return arrival - departure


class BusStop(models.Model):
    bus_shift = models.ForeignKey(BusShift, on_delete=models.CASCADE, related_name='stops')
    place = models.ForeignKey('geography.Place', on_delete=models.PROTECT, related_name='bus_stops')
    scheduled_at = models.DateTimeField("Scheduled at")
    order = models.PositiveSmallIntegerField("Order")

    class Meta:
        verbose_name = "Bus stop"
        verbose_name_plural = "Bus stops"
        ordering = ['order']
        constraints = [
            models.UniqueConstraint(
                fields=['bus_shift', 'order'],
                name='shifts_bus_stop_unique_order_per_shift'
            ),
        ]

    def __str__(self) -> str:
        return f"BusStop: {self.place} @ {self.scheduled_at} (order {self.order})"
