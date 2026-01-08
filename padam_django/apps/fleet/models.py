from django.db import models
from django.db.models import Min, Max
from django.core.exceptions import ValidationError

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
    bus = models.ForeignKey(Bus, on_delete=models.PROTECT, related_name='bus_shifts')
    driver = models.ForeignKey(Driver, on_delete=models.PROTECT,  related_name='driver_shifts')

    class Meta:
        verbose_name = "Bus Shift"
        verbose_name_plural = "Bus Shifts"

    def __str__(self):
        return f"Shift: Bus {self.bus.licence_plate}, Driver {self.driver.user.username} (id: {self.pk})"

    def clean(self):
        super().clean()
        if self.pk:
            stop_count = self.stops.count()
            if stop_count < 2:
                raise ValidationError("Un shift doit avoir au moins deux arrêts (départ et arrivée)")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def departure_time(self):
        first_stop = self.stops.order_by('order').first()
        return first_stop.time if first_stop else None

    @property
    def arrival_time(self):
        last_stop = self.stops.order_by('order').last()
        return last_stop.time if last_stop else None

    @property
    def total_duration(self):
        if self.departure_time and self.arrival_time:
            return self.arrival_time - self.departure_time
        return None


class BusStop(models.Model):
    shift = models.ForeignKey(BusShift, on_delete=models.CASCADE, related_name='stops')
    place = models.ForeignKey('geography.Place', on_delete=models.CASCADE, related_name='bus_stops')
    time = models.DateTimeField("Stop time")
    order = models.PositiveIntegerField("Stop order")

    class Meta:
        unique_together = ['shift', 'place', 'time']
        ordering = ['order']

    def clean(self):
        super().clean()
        if not self.time or not self.shift_id:
            return

        current_stops = self.shift.stops.exclude(pk=self.pk) if self.pk else self.shift.stops.all()
        times = list(current_stops.values_list('time', flat=True)) + [self.time]

        departure = min(times)
        arrival = max(times)


        def check_overlap(filter_field, resource, error_label):
            overlapping = (
                BusShift.objects.filter(**{filter_field: resource})
                .exclude(pk=self.shift.pk)
                .annotate(departure=Min('stops__time'), arrival=Max('stops__time'))
                .filter(departure__lt=arrival, arrival__gt=departure)
            )
            if overlapping.exists():
                raise ValidationError(f"{error_label} est déjà assigné pendant cette période")


        check_overlap('bus', self.shift.bus, f"Le bus {self.shift.bus.licence_plate}")
        check_overlap('driver', self.shift.driver, f"Le chauffeur {self.shift.driver.user.username}")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
