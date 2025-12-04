from django.contrib import admin
from .models import BusShift, BusStop

# Register your models here.
class BusStopAdmin(admin.TabularInline):
    model = BusStop
    extra = 1

    def time_formatted(self, object):
        return object.time.strftime("%H:%M")
    

@admin.register(BusShift)
class BusShiftAdmin(admin.ModelAdmin):
    inlines = [BusStopAdmin]
