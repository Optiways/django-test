from django.contrib import admin

from . import models
from . import forms

@admin.register(models.Bus)
class BusAdmin(admin.ModelAdmin):
    pass


@admin.register(models.Driver)
class DriverAdmin(admin.ModelAdmin):
    pass

@admin.register(models.BusShift)
class BusShiftAdmin(admin.ModelAdmin):
    form = forms.BusShiftAdminForm