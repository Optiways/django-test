from __future__ import annotations

from typing import TYPE_CHECKING

from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import DateTimeRangeField, RangeOperators
from django.db import models
from django.db.models import F, Func, Max, Min, Q, Value

if TYPE_CHECKING:
    from datetime import timedelta


class Driver(models.Model):
    """A member of staff qualified to drive a bus.

    The driver identity is carried by the related user, not duplicated here:
    a driver is a role a user holds, so deleting the user cascades to the
    driver. The reverse accessor is named ``driver``, which is what
    ``users.User.is_driver`` probes to decide whether a user holds the role.

    A user holds the role at most once — the relation is one-to-one, so the
    database refuses a second driver row for the same user.
    """

    user = models.OneToOneField("users.User", on_delete=models.CASCADE, related_name="driver")

    def __str__(self) -> str:
        return f"Driver: {self.user.username} (id: {self.pk})"


class Bus(models.Model):
    """A vehicle in the fleet, identified by its licence plate.

    The plate is **not** constrained to be unique at the database level, and no
    format is validated: two rows may carry the same plate. Treat the primary
    key, never the plate, as the vehicle's identity.
    """

    licence_plate = models.CharField("Name of the bus", max_length=10)

    class Meta:
        verbose_name_plural = "Buses"

    def __str__(self) -> str:
        return f"Bus: {self.licence_plate} (id: {self.pk})"


class BusShift(models.Model):
    bus = models.ForeignKey(Bus, on_delete=models.PROTECT, related_name="shifts")
    driver = models.ForeignKey(Driver, on_delete=models.PROTECT, related_name="shifts")

    starts_at = models.DateTimeField(
        "Departure",
        null=True,
        blank=True,
        editable=False,
        help_text="Time at the first stop. Derived — do not set it by hand.",
    )
    ends_at = models.DateTimeField(
        "Arrival",
        null=True,
        blank=True,
        editable=False,
        help_text="Time at the last stop. Derived — do not set it by hand.",
    )

    # The half-open interval the shift occupies, computed BY THE DATABASE from
    # the two bounds. A GeneratedField cannot drift from what it derives from,
    # which removes one of the two desynchronisation risks the denormalised
    # design carries — the other, bounds vs stops, stays the recompute's job.
    #
    # '[)' is the whole point: a shift ending at 12:00 and one starting at
    # 12:00 do not overlap, so a driver's day chains without an artificial gap.
    period = models.GeneratedField(
        expression=Func(
            F("starts_at"),
            F("ends_at"),
            Value("[)"),
            function="TSTZRANGE",
        ),
        output_field=DateTimeRangeField(),
        db_persist=True,
    )

    class Meta:
        ordering = ["-starts_at"]
        constraints = [
            models.CheckConstraint(
                condition=Q(starts_at__lt=F("ends_at")),
                name="bus_shift_starts_before_it_ends",
                violation_error_message="A shift cannot end before it starts.",
            ),
            ExclusionConstraint(
                name="bus_shift_no_overlap_per_bus",
                expressions=[
                    ("period", RangeOperators.OVERLAPS),
                    ("bus", RangeOperators.EQUAL),
                ],
                # WITHOUT THIS THE WHOLE TABLE LOCKS UP. A shift with no stops
                # has NULL bounds, and TSTZRANGE(NULL, NULL) is not NULL — it is
                # the UNBOUNDED range, which overlaps every other range. The
                # first stopless shift would then forbid every shift for that
                # bus. Partial index: only shifts that actually have a window
                # take part.
                condition=Q(starts_at__isnull=False, ends_at__isnull=False),
                violation_error_message=(
                    "This bus is already assigned to a shift over that period."
                ),
            ),
            ExclusionConstraint(
                name="bus_shift_no_overlap_per_driver",
                expressions=[
                    ("period", RangeOperators.OVERLAPS),
                    ("driver", RangeOperators.EQUAL),
                ],
                condition=Q(starts_at__isnull=False, ends_at__isnull=False),
                violation_error_message=(
                    "This driver is already assigned to a shift over that period."
                ),
            ),
        ]

    def __str__(self) -> str:
        return f"BusShift: {self.bus.licence_plate} / {self.driver.user.username} (id: {self.pk})"

    @property
    def duration(self) -> timedelta | None:
        """Return how long the shift takes, first stop to last.

        Returns:
            The span between the derived bounds, or ``None`` while the shift
            has no stops — an unknown duration, not a zero one.
        """
        if self.starts_at is None or self.ends_at is None:
            return None
        return self.ends_at - self.starts_at

    def refresh_bounds(self) -> None:
        """Recompute the derived bounds from this shift's stops.

        The single point of contact between the stops and the denormalised
        columns. Deliberately NOT a signal: ``bulk_create``, ``bulk_update``,
        ``queryset.update()`` and ``queryset.delete()`` all bypass signals, and
        each of those is a path that would silently leave the bounds lying.

        Call it inside the same transaction as the change that made it
        necessary — in the admin, from ``save_related()``, which runs after the
        inline formset has written the stops.

        Raises:
            IntegrityError: If the resulting window overlaps another shift for
                the same bus or the same driver. The exclusion constraint is
                evaluated on this UPDATE, not on the shift's INSERT — a shift is
                created without a window and only acquires one here.
        """
        bounds = self.stops.aggregate(first=Min("time"), last=Max("time"))
        self.starts_at = bounds["first"]
        self.ends_at = bounds["last"]
        self.save(update_fields=["starts_at", "ends_at"])


class BusStop(models.Model):
    shift = models.ForeignKey(BusShift, on_delete=models.CASCADE, related_name="stops")
    place = models.ForeignKey("geography.Place", on_delete=models.PROTECT, related_name="stops")
    time = models.DateTimeField("Time of call")

    class Meta:
        ordering = ["time"]
        constraints = [
            models.UniqueConstraint(
                fields=["shift", "time"],
                name="bus_stop_one_call_per_instant",
                violation_error_message=("This shift already calls somewhere at that time."),
            ),
        ]

    def __str__(self) -> str:
        return f"BusStop: {self.place.name} at {self.time:%Y-%m-%d %H:%M} (id: {self.pk})"
