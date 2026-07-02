from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import RangeBoundary, RangeOperators
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _

from .expressions import TsTzRange


class BusShift(models.Model):
    """A scheduled bus journey assigned to one bus and one driver."""

    bus = models.ForeignKey(
        'fleet.Bus',
        on_delete=models.PROTECT,
        related_name='shifts',
        verbose_name=_('Bus'),
    )
    driver = models.ForeignKey(
        'fleet.Driver',
        on_delete=models.PROTECT,
        related_name='shifts',
        verbose_name=_('Driver'),
    )
    departure_time = models.DateTimeField(_('Departure time'))
    arrival_time = models.DateTimeField(_('Arrival time'))

    class Meta:
        verbose_name = _('Bus Shift')
        verbose_name_plural = _('Bus Shifts')
        constraints = [
            # DB-level guarantee: a bus cannot serve two overlapping shifts.
            # btree_gist extension is required (added in the initial migration).
            ExclusionConstraint(
                name='no_overlapping_bus_shifts',
                expressions=[
                    (TsTzRange('departure_time', 'arrival_time', RangeBoundary()), RangeOperators.OVERLAPS),
                    ('bus', RangeOperators.EQUAL),
                ],
            ),
            # DB-level guarantee: a driver cannot serve two overlapping shifts.
            ExclusionConstraint(
                name='no_overlapping_driver_shifts',
                expressions=[
                    (TsTzRange('departure_time', 'arrival_time', RangeBoundary()), RangeOperators.OVERLAPS),
                    ('driver', RangeOperators.EQUAL),
                ],
            ),
        ]

    def __str__(self):
        return f'BusShift #{self.pk}: {self.bus} / {self.driver}'

    @property
    def duration(self):
        return self.arrival_time - self.departure_time

    def clean(self):
        errors = {}

        if not self.departure_time or not self.arrival_time:
            return

        if self.arrival_time <= self.departure_time:
            errors['arrival_time'] = _('Arrival time must be after departure time.')
        else:
            if self._has_bus_overlap():
                errors['bus'] = _('This bus is already assigned to an overlapping shift.')
            if self._has_driver_overlap():
                errors['driver'] = _('This driver is already assigned to an overlapping shift.')

        if errors:
            raise ValidationError(errors)

    def _has_bus_overlap(self) -> bool:
        return (
            BusShift.objects
            .filter(
                bus=self.bus,
                departure_time__lt=self.arrival_time,
                arrival_time__gt=self.departure_time,
            )
            .exclude(pk=self.pk)
            .exists()
        )

    def _has_driver_overlap(self) -> bool:
        return (
            BusShift.objects
            .filter(
                driver=self.driver,
                departure_time__lt=self.arrival_time,
                arrival_time__gt=self.departure_time,
            )
            .exclude(pk=self.pk)
            .exists()
        )


class BusStop(models.Model):
    """An ordered stop within a BusShift, linking a place to a scheduled time."""

    shift = models.ForeignKey(
        BusShift,
        on_delete=models.CASCADE,
        related_name='stops',
        verbose_name=_('Shift'),
    )
    place = models.ForeignKey(
        'geography.Place',
        on_delete=models.PROTECT,
        related_name='bus_stops',
        verbose_name=_('Place'),
    )
    arrival_time = models.DateTimeField(_('Arrival time'))
    order = models.PositiveIntegerField(_('Order'))

    class Meta:
        verbose_name = _('Bus Stop')
        verbose_name_plural = _('Bus Stops')
        ordering = ['order']
        constraints = [
            models.UniqueConstraint(
                fields=['shift', 'order'],
                name='unique_busstop_shift_order',
            ),
        ]

    def __str__(self):
        return f'Stop #{self.order}: {self.place} at {self.arrival_time:%Y-%m-%d %H:%M}'
