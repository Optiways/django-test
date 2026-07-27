from datetime import datetime
from typing import Optional

from django.db import models
from django.db.models import Count, DateTimeField, OuterRef, Q, Subquery


class BusShiftQuerySet(models.QuerySet):
    """Provide reusable bus shift queries."""

    def for_bus_or_driver(self, *, bus_id: int, driver_id: int):
        """Filter shifts assigned to the given bus or driver.

        Args:
            bus_id: Bus primary key.
            driver_id: Driver primary key.

        Returns:
            Bus shifts assigned to either resource.
        """
        return self.filter(Q(bus_id=bus_id) | Q(driver_id=driver_id))

    def with_departure_and_arrival(self) -> "BusShiftQuerySet":
        """Annotate shifts with their first and last stop times.

        Returns:
            Bus shifts annotated with their departure and arrival times.

        Notes:
            Slicing [:1] keeps the QuerySet lazy and adds LIMIT 1, [0] executes it.
        """
        from .models import BusStop

        stops = BusStop.objects.filter(bus_shift_id=OuterRef("pk"))
        first_stop = stops.order_by("order")
        last_stop = stops.order_by("-order")

        return self.annotate(
            _departure_at=Subquery(
                first_stop.values("scheduled_at")[:1],
                output_field=DateTimeField(),
            ),
            _arrival_at=Subquery(
                last_stop.values("scheduled_at")[:1],
                output_field=DateTimeField(),
            ),
        )

    def with_stop_count(self) -> "BusShiftQuerySet":
        """Annotate shifts with their number of stops.

        Returns:
            Bus shifts annotated with their stop count.
        """
        return self.annotate(stop_count=Count("stops"))


class BusShiftManager(models.Manager.from_queryset(BusShiftQuerySet)):
    """Provide business-level queries for bus shifts."""

    def conflicting_with(
        self,
        *,
        bus_id: int,
        driver_id: int,
        departure: datetime,
        arrival: datetime,
        exclude_pk: Optional[int] = None,
    ):
        """Return shifts conflicting with resources and a time period.

        Args:
            bus_id: Bus primary key.
            driver_id: Driver primary key.
            departure: Beginning of the candidate shift.
            arrival: End of the candidate shift.
            exclude_pk: Shift pk to exclude when editing.

        Returns:
            Bus shifts overlapping the given period for the bus or driver.
        """
        queryset = (
            self.get_queryset()
            .for_bus_or_driver(
                bus_id=bus_id,
                driver_id=driver_id,
            )
            .with_departure_and_arrival()
            .with_stop_count()
            .filter(
                stop_count__gte=2,
                _departure_at__lt=arrival,
                _arrival_at__gt=departure,
            )
        )

        if exclude_pk is not None:
            queryset = queryset.exclude(pk=exclude_pk)

        return queryset
