from django.contrib import admin

from . import models


@admin.register(models.BusStop)
class BusStopAdmin(admin.ModelAdmin):
    search_fields = ("stop_name", "name")
