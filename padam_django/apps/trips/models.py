from django.core.exceptions import ValidationError
from django.db import models


class BusStop(models.Model):
    location = models.ForeignKey("geography.Place", on_delete=models.CASCADE)
    shift = models.ForeignKey("BusShift", on_delete=models.CASCADE)


class BusShiftManager(models.Manager):
    def filter_overlapping_shifts(self, departure_time, arrival_time):
        """
        Filter shifts that overlap with the given departure and arrival times.
        """
        return self.filter(
            models.Q(departure_time__lte=arrival_time)
            & models.Q(arrival_time__gte=departure_time)
        )


class BusShift(models.Model):
    objects = BusShiftManager()

    class Meta:
        constraints = [
            # Enforces that for a shift `departure_time < arrival_time`.
            #
            # NOTE: This means we cannot have a shift spread across several days (for instance: a departure in the evening and an arrival in the next morning).
            models.CheckConstraint(
                check=models.Q(departure_time__lt=models.F("arrival_time")),
                name="departure_occurs_before_arrival",
            ),
        ]

    bus = models.ForeignKey("fleet.Bus", on_delete=models.CASCADE)
    driver = models.ForeignKey("fleet.Driver", on_delete=models.CASCADE)

    departure_time = models.TimeField()
    arrival_time = models.TimeField()

    def clean(self):
        overlapping_shifts = BusShift.objects.filter_overlapping_shifts(departure_time=self.departure_time, arrival_time=self.arrival_time)

        # If we are updating a shift, we must exclude it from the queryset as it's overlapping with itself.
        if self.id is not None:
            overlapping_shifts = overlapping_shifts.exclude(id=self.id)

        is_bus_assigned_to_simultaneous_shifts = overlapping_shifts.filter(bus=self.bus).exists()
        is_driver_assigned_to_simultaneous_shifts = overlapping_shifts.filter(driver=self.driver).exists()

        errors = {}

        if is_bus_assigned_to_simultaneous_shifts:
            errors["bus"] = "Bus already assigned to a shift happening at the same time"
        if is_driver_assigned_to_simultaneous_shifts:
            errors["driver"] = "Driver already assigned to a shift happening at the same time"

        if len(errors) > 0:
            raise ValidationError(errors)
