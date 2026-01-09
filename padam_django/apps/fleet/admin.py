from django.contrib import admin
from . import models
from .models import BusShift, BusShiftStop

class BusShiftStopInline(admin.TabularInline):
    model = BusShiftStop
    extra = 2
    min_num = 2
    validate_min = True
    ordering = ("order",)

    autocomplete_fields = ("stop",)

@admin.register(models.Bus)
class BusAdmin(admin.ModelAdmin):
    search_fields = ("licence_plate",)


@admin.register(models.Driver)
class DriverAdmin(admin.ModelAdmin):
    search_fields = ("user__username", "user__email")

@admin.register(models.BusShift)
class BusShiftAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "bus",
        "driver",
        "departure_time_display",
        "arrival_time_display",
        "duration_display",
    )

    inlines = [BusShiftStopInline]

    autocomplete_fields = ("bus", "driver")

    def departure_time_display(self, obj):
        return obj.departure_time()
    departure_time_display.short_description = "Départ"

    def arrival_time_display(self, obj):
        return obj.arrival_time()
    arrival_time_display.short_description = "Arrivée"

    def duration_display(self, obj):
        duration = obj.duration()
        return duration if duration else "-"
    duration_display.short_description = "Durée"

@admin.register(models.BusShiftStop)
class BusShiftStopAdmin(admin.ModelAdmin):
    pass