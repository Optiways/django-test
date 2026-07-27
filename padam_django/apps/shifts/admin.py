from django.contrib import admin
from django.forms.models import BaseInlineFormSet

from .models import BusShift, BusStop


class BusStopInlineFormSet(BaseInlineFormSet):
    def clean(self) -> None:
        super().clean()

        if any(self.errors):
            return

        stops = []

        for form in self.forms:
            if not form.cleaned_data:
                continue

            if form.cleaned_data.get("DELETE"):
                continue

            stop = form.instance
            stop.bus_shift = self.instance
            stops.append(stop)

        self.instance.validate_bus_shift(stops)


class BusStopInline(admin.TabularInline):
    model = BusStop
    formset = BusStopInlineFormSet
    extra = 2
    fields = ("order", "place", "scheduled_at")
    autocomplete_fields = ("place",)
    ordering = ("order",)


@admin.register(BusShift)
class BusShiftAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "bus",
        "driver",
        "departure_at_display",
        "arrival_at_display",
        "duration_display",
    )
    list_select_related = ("bus", "driver__user")
    autocomplete_fields = ("bus", "driver")
    search_fields = (
        "bus__licence_plate",
        "driver__user__username",
        "driver__user__email",
    )
    show_full_result_count = False
    inlines = (BusStopInline,)

    def get_queryset(self, request):
        return super().get_queryset(request).with_departure_and_arrival()

    @admin.display(
        description="Departure",
        ordering="_departure_at",
    )
    def departure_at_display(self, obj: BusShift):
        return obj.departure_at

    @admin.display(
        description="Arrival",
        ordering="_arrival_at",
    )
    def arrival_at_display(self, obj: BusShift):
        return obj.arrival_at

    @admin.display(description="Duration")
    def duration_display(self, obj: BusShift):
        return obj.duration


@admin.register(BusStop)
class BusStopAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "bus_shift",
        "order",
        "place",
        "scheduled_at",
    )
    list_select_related = (
        "bus_shift__bus",
        "bus_shift__driver__user",
        "place",
    )
    autocomplete_fields = ("bus_shift", "place")
    search_fields = (
        "place__name",
        "bus_shift__bus__licence_plate",
        "bus_shift__driver__user__username",
    )
    show_full_result_count = False
    ordering = ("bus_shift", "order")
