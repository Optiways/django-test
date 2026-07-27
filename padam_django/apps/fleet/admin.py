from django.contrib import admin

from . import models


@admin.register(models.Bus)
class BusAdmin(admin.ModelAdmin):
    search_fields = ("licence_plate",)


@admin.register(models.Driver)
class DriverAdmin(admin.ModelAdmin):
    search_fields = (
        "user__username",
        "user__email",
    )
    list_select_related = ("user",)
