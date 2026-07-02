from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import BusShift, BusStop


class BusStopInline(admin.TabularInline):
    model = BusStop
    fields = ['order', 'place', 'arrival_time']
    extra = 2
    min_num = 2
    validate_min = True
    ordering = ['order']


@admin.register(BusShift)
class BusShiftAdmin(admin.ModelAdmin):
    inlines = [BusStopInline]
    list_display = ['id', 'bus', 'driver', 'departure_time', 'arrival_time', 'get_duration']
    list_filter = ['bus', 'driver']
    search_fields = ['bus__licence_plate', 'driver__user__username']
    date_hierarchy = 'departure_time'

    @admin.display(description=_('Duration'))
    def get_duration(self, obj):
        return obj.duration
