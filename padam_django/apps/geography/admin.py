from django.contrib.gis import admin

from . import models


@admin.register(models.Place)
class PlaceAdmin(admin.GISModelAdmin):
    pass
