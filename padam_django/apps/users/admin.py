from __future__ import annotations

from django.contrib import admin

from . import models


@admin.register(models.User)
@admin.display(boolean=True, description="Is driver")
class UserAdmin(admin.ModelAdmin):
    """Admin for the user model.

    This deliberately does **not** extend ``django.contrib.auth.admin.UserAdmin``,
    so it offers no password change form, no permission fieldsets and no
    staff-safe creation flow — it is a plain list-and-edit view.
    """

    list_display = ("username", "email", "first_name", "last_name", "is_driver")

    def is_driver(self, obj: models.User) -> bool:
        """Render the driver role as a boolean icon in the changelist.

        Args:
            obj: The ``User`` row being rendered.

        Returns:
            True when the user holds the driver role.

        Note:
            Delegates to ``User.is_driver``, which resolves a reverse relation.
            The changelist queryset is not annotated, so this costs one query
            per displayed row.
        """
        return obj.is_driver

    is_driver.boolean = True
    is_driver.short_description = "Is driver"
