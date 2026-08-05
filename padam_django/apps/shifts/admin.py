from django.contrib import admin
from django.contrib.admin.forms import AuthenticationForm
from django.db.models import Max, Min
from django.db.models.query import QuerySet
from django.http.request import HttpRequest

from . import models
from .forms import BusShiftForm


class ShiftAdminSite(admin.AdminSite):
    site_header = "Shift Admin Portal"
    site_title = "Shift Admin"
    index_title = "Shift management"
    login_form = AuthenticationForm

    def has_permission(self, request: HttpRequest) -> bool:
        return request.user.is_authenticated and (
            request.user.is_superuser
            or request.user.groups.filter(name="Shift managers").exists()
        )


shift_admin = ShiftAdminSite(name="shift_admin")


@admin.register(models.BusStop)
class BusStopAdmin(admin.ModelAdmin):
    list_display = ["id", "get_place_name", "arrival_time", "departure_time"]

    def get_place_name(self, obj: models.BusStop) -> str:
        return obj.place.name

    get_place_name.short_description = "Place"

    def has_change_permission(
        self, request: HttpRequest, obj: models.BusShift | None = None
    ) -> bool:
        if request.user.has_perm("shifts.can_manage_shifts"):
            return True
        return False

    def has_delete_permission(
        self, request: HttpRequest, obj: models.BusShift | None = None
    ) -> bool:
        return False

    def has_add_permission(
        self, request: HttpRequest, obj: models.BusShift | None = None
    ) -> bool:
        if request.user.has_perm("shifts.can_manage_shifts"):
            return True
        return False


@admin.register(models.BusShift)
class BusShiftAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "get_bus_licence_plate",
        "get_driver_username",
        "get_start_time",
        "get_end_time",
    ]
    list_filter = ["bus__licence_plate"]
    search_fields = ["bus__licence_plate", "driver__user__username"]
    form = BusShiftForm
    list_select_related = ["bus", "driver__user"]

    def get_queryset(self, request: HttpRequest) -> QuerySet[models.BusShift]:
        return (
            super()
            .get_queryset(request)
            .annotate(
                _start_time=Min("stops__departure_time"),
                _end_time=Max("stops__arrival_time"),
            )
        )

    def get_bus_licence_plate(self, obj: models.BusShift) -> str:
        return obj.bus.licence_plate

    def get_driver_username(self, obj: models.BusShift) -> str:
        return obj.driver.user.username

    def get_start_time(self, obj: models.BusShift):
        return obj._start_time

    def get_end_time(self, obj: models.BusShift):
        return obj._end_time

    get_bus_licence_plate.short_description = "Bus"
    get_driver_username.short_description = "Driver"
    get_start_time.short_description = "Start time"
    get_start_time.admin_order_field = "_start_time"
    get_end_time.short_description = "End time"
    get_end_time.admin_order_field = "_end_time"

    def has_change_permission(
        self, request: HttpRequest, obj: models.BusShift | None = None
    ) -> bool:
        if request.user.has_perm("shifts.can_manage_shifts"):
            return True
        return False

    def has_delete_permission(
        self, request: HttpRequest, obj: models.BusShift | None = None
    ) -> bool:
        return False

    def has_add_permission(
        self, request: HttpRequest, obj: models.BusShift | None = None
    ) -> bool:
        if request.user.has_perm("shifts.can_manage_shifts"):
            return True
        return False


shift_admin.register(models.BusStop, BusStopAdmin)
shift_admin.register(models.BusShift, BusShiftAdmin)
