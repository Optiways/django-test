
from django.db import models


class Driver(models.Model):
    user = models.OneToOneField('users.User', on_delete=models.CASCADE, related_name='driver')

    def __str__(self):
        return f"Driver: {self.user.username} (id: {self.pk})"


class Bus(models.Model):
    licence_plate = models.CharField("Name of the bus", max_length=10)

    class Meta:
        verbose_name_plural = "Buses"

    def __str__(self):
        return f"Bus: {self.licence_plate} (id: {self.pk})"


class BusShift(models.Model):
    """A bus journey with a specific bus and driver."""
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='shifts')
    driver = models.ForeignKey(Driver, on_delete=models.CASCADE, related_name='shifts')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Bus Shift"
        verbose_name_plural = "Bus Shifts"

    def __str__(self):
        return f"Shift #{self.pk}: {self.bus.licence_plate} - {self.driver.user.username}"

    @property
    def departure_time(self):
        """Get time at first stop."""
        first_stop = self.stops.first()
        return first_stop.arrival_time if first_stop else None

    @property
    def arrival_time(self):
        """Get time at last stop."""
        last_stop = self.stops.last()
        return last_stop.arrival_time if last_stop else None

    @property
    def duration(self):
        """Calculate total journey duration."""
        if self.departure_time and self.arrival_time:
            return self.arrival_time - self.departure_time
        return None

    @property
    def stop_count(self):
        """Number of stops in this shift."""
        return self.stops.count()


class BusStop(models.Model):
    """A stop within a bus shift."""
    bus_shift = models.ForeignKey(
        BusShift,
        on_delete=models.CASCADE,
        related_name='stops'
    )
    place = models.ForeignKey('geography.Place', on_delete=models.CASCADE)
    arrival_time = models.DateTimeField("Arrival time at this stop")
    order = models.PositiveIntegerField("Stop sequence number")

    class Meta:
        ordering = ['bus_shift', 'order']
        unique_together = ['bus_shift', 'order']
        verbose_name = "Bus Stop"
        verbose_name_plural = "Bus Stops"

    def __str__(self):
        return f"Stop #{self.order}: {self.place.name} at {self.arrival_time.strftime('%H:%M')}"