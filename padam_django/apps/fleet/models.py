from django.db import models
from .utils import time_slots_overlap
from django.core.exceptions import ValidationError
from datetime import datetime, date, timedelta

class Driver(models.Model):
    user = models.OneToOneField('users.User', on_delete=models.CASCADE, related_name='driver')

    def __str__(self):
        return f"Driver: {self.user.username} (id: {self.pk})"


class Bus(models.Model):
    licence_plate = models.CharField("Name of the bus", max_length=10, unique=True)

    class Meta:
        verbose_name_plural = "Buses"

    def __str__(self):
        return f"Bus: {self.licence_plate} (id: {self.pk})"


class BusShift(models.Model):
    bus = models.OneToOneField('fleet.bus', on_delete=models.CASCADE, related_name='bus')
    driver = models.OneToOneField('fleet.driver', on_delete=models.CASCADE, related_name='driver')

    stops = models.ManyToManyField(
        'geography.BusStop',
        through='fleet.BusShiftStop',
        related_name='shifts'
    )

    def first_shift_stop(self):
        return self.shift_stops.order_by("order").first()

    def last_shift_stop(self):
        return self.shift_stops.order_by("order").last()

    def departure_time(self):
        first = self.first_shift_stop()
        return first.time if first else None

    def arrival_time(self):
        last = self.last_shift_stop()
        return last.time if last else None

    def duration(self):

        start = self.departure_time()
        end = self.arrival_time()

        if not start or not end:
            return None

        start_dt = datetime.combine(date.today(), start)
        end_dt = datetime.combine(date.today(), end)

        # Cas simple : trajet dans la même journée
        if end_dt < start_dt:
            end_dt += timedelta(days=1)

        return end_dt - start_dt

    class Meta:
        verbose_name_plural = "BusShifts"

    def clean(self):
        super().clean()

        if not self.pk:
            return

        if self.shift_stops.count() < 2:
            raise ValidationError(
                "Un shift doit avoir au moins 2 arrêts."
            )

        start = self.departure_time()
        end = self.arrival_time()

        if not start or not end:
            return

        for other in BusShift.objects.exclude(pk=self.pk):
            other_start = other.departure_time()
            other_end = other.arrival_time()

            if not other_start or not other_end:
                continue

            if time_slots_overlap(start, end, other_start, other_end):
                if other.bus_id == self.bus_id:
                    raise ValidationError(
                        "Ce bus est déjà assigné à un autre trajet sur ce créneau."
                    )
                if other.driver_id == self.driver_id:
                    raise ValidationError(
                        "Ce chauffeur est déjà assigné à un autre trajet sur ce créneau."
                    )


class BusShiftStop(models.Model):
    shift = models.ForeignKey(
        'fleet.BusShift',
        on_delete=models.CASCADE,
        related_name='shift_stops'
    )
    stop = models.ForeignKey(
        'geography.BusStop',
        on_delete=models.CASCADE
    )

    order = models.PositiveIntegerField("Order in the shift")
    time = models.TimeField("Passing time")

    class Meta:
        ordering = ["order"]
        unique_together = (
            ("shift", "order"),
            ("shift", "stop"),
        )

    def __str__(self):
        return f"{self.shift_id} → {self.stop} @ {self.time}"
