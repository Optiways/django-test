from django.core.exceptions import ValidationError
from django.db import models
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver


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
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='shifts')
    driver = models.ForeignKey(Driver, on_delete=models.CASCADE, related_name='shifts')
    departure_time = models.DateTimeField("Departure time", null=True, blank=True, editable=False)
    arrival_time = models.DateTimeField("Arrival time", null=True, blank=True, editable=False)
    duration = models.DurationField("Duration", null=True, blank=True, editable=False)

    def __str__(self):
        return f"BusShift #{self.pk} - Bus: {self.bus.licence_plate} (Driver: {self.driver.user.username})"

    def update_times(self):
        """Calculate and update departure_time, arrival_time, and duration from related stops."""
        stops = self.stops.filter(departure_time__isnull=False).order_by('departure_time')
        first_stop = stops.first()
        last_stop = stops.last()

        if first_stop and last_stop and first_stop != last_stop:
            self.departure_time = first_stop.departure_time
            self.arrival_time = last_stop.departure_time
            self.duration = self.arrival_time - self.departure_time
        elif first_stop:
            self.departure_time = first_stop.departure_time
            self.arrival_time = first_stop.departure_time
            self.duration = self.arrival_time - self.departure_time
        else:
            self.departure_time = None
            self.arrival_time = None
            self.duration = None

        self.save(update_fields=['departure_time', 'arrival_time', 'duration'])

    def clean(self):
        super().clean()
        if self.bus_id and self.departure_time and self.arrival_time:
            overlapping = BusShift.objects.filter(
                bus=self.bus,
                departure_time__lt=self.arrival_time,
                arrival_time__gt=self.departure_time,
            ).exclude(pk=self.pk)
            if overlapping.exists():
                raise ValidationError({'bus': "This bus is already assigned to another shift during this time window."})


class BusStop(models.Model):
    place = models.ForeignKey(
        'geography.Place',
        on_delete=models.CASCADE,
        related_name='bus_stops',
    )

    bus_shift = models.ForeignKey(
        BusShift,
        on_delete=models.CASCADE,
        related_name='stops',
        null=True,
        blank=True,
    )
    name = models.CharField("Name of the stop", max_length=50)
    # If departure_time is null then this BusStop will be the dropoff location.
    # Otherwise it will be the pickup location.
    departure_time = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Stop: {self.name} ({self.departure_time})"


@receiver([post_save, post_delete], sender=BusStop)
def update_shift_times_on_stop_change(sender, instance, **kwargs):
    if instance.bus_shift_id:
        shift = BusShift.objects.filter(pk=instance.bus_shift_id).first()
        if shift:
            shift.update_times()


