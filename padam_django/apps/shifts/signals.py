from django.apps import apps
from django.contrib.auth.models import Group, Permission
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models.signals import post_migrate
from django.db.utils import IntegrityError
from django.dispatch import receiver

from .models import BusShift
from .validators import validate_stops


@receiver(post_migrate, sender=apps.get_app_config("shifts"))
def create_shift_managers_group(sender, **kwargs) -> None:
    permission = Permission.objects.get(
        codename="can_manage_shifts", content_type__app_label="shifts"
    )
    shift_managers, _ = Group.objects.get_or_create(name="Shift managers")
    shift_managers.permissions.add(permission)


@receiver(models.signals.m2m_changed, sender=BusShift.stops.through)
def validate_bus_shift_stops(
    sender: object | None, instance: BusShift, action: str, **kwargs
) -> None:
    if action not in ["post_add", "post_remove", "post_clear"]:
        return
    try:
        validate_stops(
            instance.driver,
            instance.bus,
            list(instance.stops.all()),
            exclude_pk=instance.pk,
        )
    except ValidationError as e:
        raise IntegrityError(str(e))
