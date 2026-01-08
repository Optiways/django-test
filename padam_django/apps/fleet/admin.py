from django.contrib import admin
from django.core.exceptions import ValidationError
from django.forms import BaseInlineFormSet


from . import models


@admin.register(models.Bus)
class BusAdmin(admin.ModelAdmin):
    pass


@admin.register(models.Driver)
class DriverAdmin(admin.ModelAdmin):
    pass


class BusStopFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()

        valid_stops = 0
        for form in self.forms:
            if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                if form.cleaned_data.get('order') is not None and form.cleaned_data.get('place') and form.cleaned_data.get('time'):
                    valid_stops += 1

        if valid_stops < 2:
            raise ValidationError("Un shift doit avoir au moins deux arrêts (départ et arrivée)")


class BusStopInline(admin.TabularInline):
    model = models.BusStop
    formset = BusStopFormSet
    extra = 2
    fields = ['order', 'place', 'time']
    ordering = ['order']

    def get_extra(self, request, obj=None, **kwargs):
        if obj:
            return 0
        return 2


@admin.register(models.BusShift)
class BusShiftAdmin(admin.ModelAdmin):
    list_display = ['id', 'bus', 'driver', 'departure_time', 'arrival_time', 'total_duration']
    list_filter = ['bus', 'driver']
    inlines = [BusStopInline]

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('bus', 'driver__user')
