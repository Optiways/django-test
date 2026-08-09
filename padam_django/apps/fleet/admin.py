from django import forms
from django.contrib import admin

from . import models


class BusStopInlineFormSet(forms.BaseInlineFormSet):
    def clean(self):
        super().clean()
        active_stops = 0
        for form in self.forms:
            if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                active_stops += 1
        if active_stops < 2:
            raise forms.ValidationError("A bus shift must have at least 2 stops.")


class BusStopInline(admin.TabularInline):
    model = models.BusStop
    formset = BusStopInlineFormSet
    extra = 2


@admin.register(models.Bus)
class BusAdmin(admin.ModelAdmin):
    pass


@admin.register(models.Driver)
class DriverAdmin(admin.ModelAdmin):
    pass


@admin.register(models.BusShift)
class BusShiftAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'bus', 'driver', 'departure_time', 'arrival_time', 'duration')
    readonly_fields = ('departure_time', 'arrival_time', 'duration')
    inlines = [BusStopInline]


