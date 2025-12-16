from django.contrib import admin

from . import models
from . import forms


@admin.register(models.Bus)
class BusAdmin(admin.ModelAdmin):
    pass


@admin.register(models.Driver)
class DriverAdmin(admin.ModelAdmin):
    pass

@admin.register(models.BusStop)
class DriverAdmin(admin.ModelAdmin):
    pass

class BusPassageInline(admin.TabularInline):
    model = models.BusPassage
    extra = 0
    min_num  = 2

@admin.register(models.BusShift)
class DriverAdmin(admin.ModelAdmin):
    inlines = [BusPassageInline]
    form = forms.BusShiftForm
    exclude = ("start_date", "end_date")
