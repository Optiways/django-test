from django.contrib import admin

from . import models


class BusStopInline(admin.TabularInline):
    model = models.BusStop


@admin.register(models.BusShift)
class BusShiftAdmin(admin.ModelAdmin):
    inlines = [BusStopInline]
