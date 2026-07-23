from datetime import datetime, timedelta
from typing import Optional

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Count, Min, Max, Q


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

    def validate_bus_shift(self, stops: list["BusStop"]) -> None:
        """Validate the shift schedule and resource availability.

        Args:
            stops: Stops associated with the shift.

        Raises:
            ValidationError: If the schedule is invalid or overlaps another shift.
        """
        ordered_stops = self._validate_stops(stops)

        self._validate_resource_availability(
            departure=ordered_stops[0].scheduled_at,
            arrival=ordered_stops[-1].scheduled_at,
        )

    @staticmethod
    def _validate_stops(stops: list["BusStop"]) -> list["BusStop"]:
        """Validate and sort the shift stops.

        Args:
            stops: Stops associated with the shift.

        Returns:
            Stops sorted by order.

        Raises:
            ValidationError: If the stop count, orders, or times are invalid.
        """
        if len(stops) < 2:
            raise ValidationError("A bus shift must have at least two stops.")

        orders = [stop.order for stop in stops]

        if len(orders) != len(set(orders)):
            raise ValidationError("Stop order must be unique within a bus shift.")

        ordered_stops = sorted(stops, key=lambda stop: stop.order)

        for previous, current in zip(ordered_stops, ordered_stops[1:]):
            if current.scheduled_at <= previous.scheduled_at:
                raise ValidationError("Stop times must follow the stop order.")

        return ordered_stops

    def _validate_resource_availability(self, *, departure: datetime, arrival: datetime) -> None:
        """Validate bus and driver availability for the shift period.

        Args:
            departure: Shift departure time.
            arrival: Shift arrival time.

        Raises:
            ValidationError: If the bus or driver has an overlapping shift.
        """
        overlapping_shifts = (
            BusShift.objects
            .filter(Q(bus_id=self.bus_id)| Q(driver_id=self.driver_id))
            .exclude(pk=self.pk)
            .annotate(
                stop_count=Count("stops"),
                candidate_departure=Min("stops__scheduled_at"),
                candidate_arrival=Max("stops__scheduled_at"),
            )
            .filter(
                stop_count__gte=2,
                candidate_departure__lt=arrival,
                candidate_arrival__gt=departure,
            )
        )

        errors = {}

        if overlapping_shifts.filter(bus_id=self.bus_id).exists():
            errors["bus"] = "This bus is already assigned to another shift"

        if overlapping_shifts.filter(driver_id=self.driver_id).exists():
            errors["driver"] = "This driver is already assigned to another shift"

        if errors:
            raise ValidationError(errors)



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
