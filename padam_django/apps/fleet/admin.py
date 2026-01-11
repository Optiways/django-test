from django.contrib import admin
from django.core.exceptions import ValidationError
from django.db.models import Min, Max

from . import models


@admin.register(models.Bus)
class BusAdmin(admin.ModelAdmin):
    list_display = ("id", "licence_plate")
    search_fields = ("licence_plate",)


@admin.register(models.Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ("id", "user")
    search_fields = ("user__username", "user__first_name", "user__last_name")


class BusStopInline(admin.TabularInline):
    model = models.BusStop
    extra = 0
    min_num = 2  # Require at least 2 stops
    fields = ("order", "place", "arrival_time")
    ordering = ("order",)


@admin.register(models.BusShift)
class BusShiftAdmin(admin.ModelAdmin):
    inlines = [BusStopInline]

    list_display = (
        "id",
        "bus",
        "driver",
        "departure_time",
        "arrival_time",
        "duration",
        "stop_count",
    )
    list_filter = ("bus", "driver")
    search_fields = (
        "bus__licence_plate",
        "driver__user__username",
        "driver__user__first_name",
        "driver__user__last_name",
    )

    def save_related(self, request, form, formsets, change):
        """
        Save inlines (BusStops) first, then validate:
        - at least 2 stops
        - stops are in chronological order (order number must match time sequence)
        - no overlapping shifts for same bus / same driver
        """
        super().save_related(request, form, formsets, change)

        shift: models.BusShift = form.instance

        agg = shift.stops.aggregate(start=Min("arrival_time"), end=Max("arrival_time"))
        start, end = agg["start"], agg["end"]

        # Validate minimum stops
        if shift.stop_count < 2 or not start or not end:
            raise ValidationError("A bus shift must have at least 2 stops with arrival times.")

        # Validate chronological order
        stops_by_order = list(shift.stops.order_by('order'))
        stops_by_time = list(shift.stops.order_by('arrival_time'))
        
        if stops_by_order != stops_by_time:
            raise ValidationError(
                "Stop sequence numbers must match chronological order. "
                "Lower stop numbers must have earlier arrival times."
            )

        # Check for overlapping bus assignments
        conflicting_bus = (
            models.BusShift.objects.filter(bus=shift.bus)
            .exclude(pk=shift.pk)
            .annotate(s=Min("stops__arrival_time"), e=Max("stops__arrival_time"))
            .filter(s__lte=end, e__gte=start)
        )

        if conflicting_bus.exists():
            raise ValidationError({
                'bus': "This bus is already assigned to an overlapping shift."
            })

        # Check for overlapping driver assignments
        conflicting_driver = (
            models.BusShift.objects.filter(driver=shift.driver)
            .exclude(pk=shift.pk)
            .annotate(s=Min("stops__arrival_time"), e=Max("stops__arrival_time"))
            .filter(s__lte=end, e__gte=start)
        )

        if conflicting_driver.exists():
            raise ValidationError({
                'driver': "This driver is already assigned to an overlapping shift."
            })