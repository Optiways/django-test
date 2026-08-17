from django.contrib import admin
from django.core.exceptions import ValidationError
from django.forms.models import BaseInlineFormSet
from django.utils import timezone

from . import models
from .services import ShiftService

class BusStopInlineFormSet(BaseInlineFormSet):
    def _get_valid_forms(self):
        return [
            form for form in self.forms
            if form.is_valid() and form.cleaned_data and not form.cleaned_data.get('DELETE', False)
        ]

    def _get_stops_data(self, valid_forms):
        return [
            {
                'place': form.cleaned_data.get('place'),
                'stop_datetime': self._clean_stop_datetime(form.cleaned_data.get('stop_datetime')),
            }
            for form in valid_forms
        ]

    def _clean_stop_datetime(self, stop_datetime):
        if isinstance(stop_datetime, str):
            value = stop_datetime.replace('Z', '+00:00')
            stop_datetime = timezone.datetime.fromisoformat(value)
        return stop_datetime

    def clean(self):
        super().clean()

        if any(self.errors):
            return

        stops_data = self._get_stops_data(self._get_valid_forms())
        
        try:
            ShiftService.validate_shift_data(
                bus=self.instance.bus,
                driver=self.instance.driver,
                stops_data=stops_data,
                exclude_pk=self.instance.pk,
            )
        except ValidationError as exc:
            raise ValidationError(exc.messages)    


class BusStopInline(admin.TabularInline):
    model = models.BusStop
    extra = 1
    formset = BusStopInlineFormSet
    autocomplete_fields = ['place']

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.select_related('place').order_by('stop_datetime')


@admin.register(models.BusShift)
class BusShiftAdmin(admin.ModelAdmin):
    inlines = [BusStopInline]
    list_display = ('bus', 'driver', 'departure_time_display', 'arrival_time_display', 'duration_display')
    readonly_fields = ('departure_time_display', 'arrival_time_display', 'duration_display')
    search_fields = ["bus__licence_plate", "driver__user__username", "bus_stops__place__name"]
    autocomplete_fields = ['bus', 'driver']
    ordering = ('-departure_time',)
    list_filter = ('bus', 'driver', 'departure_time')
    exclude = ('departure_time', 'arrival_time')

    def departure_time_display(self, obj):
        if not obj.departure_time:
            return '-'
        return obj.departure_time.strftime('%d/%m/%Y %H:%M')

    departure_time_display.short_description = 'Departure time'
    departure_time_display.admin_order_field = 'departure_time'

    def arrival_time_display(self, obj):
        if not obj.arrival_time:
            return '-'
        return obj.arrival_time.strftime('%d/%m/%Y %H:%M')

    arrival_time_display.short_description = 'Arrival time'
    arrival_time_display.admin_order_field = 'arrival_time'

    def duration_display(self, obj):
        return obj.duration_display

    duration_display.short_description = 'Duration'

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        ShiftService.recalculate_bus_shift_times(form.instance.pk)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("bus", "driver__user")


@admin.register(models.BusStop)
class BusStopAdmin(admin.ModelAdmin):
    search_fields = ["place__name"]

    def has_module_permission(self, request):
        return False