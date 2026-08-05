from typing import List

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Max, Min
from django.db.models.query import QuerySet

from padam_django.apps.fleet.models import Bus, Driver

from .models import BusShift, BusStop


def validate_stops(
    driver: Driver,
    bus: Bus,
    stops: QuerySet[BusStop] | List[BusStop],
    exclude_pk: int | None = None,
) -> None:
    if len(stops) < 2:
        raise ValidationError("A bus shift needs at least two stops.")

    start_time = min(s.departure_time for s in stops)
    end_time = max(s.arrival_time for s in stops)
    clashing = (
        BusShift.objects.filter(models.Q(driver=driver) | models.Q(bus=bus))
        .exclude(pk=exclude_pk)
        .annotate(
            other_start_time=Min("stops__departure_time"),
            other_end_time=Max("stops__arrival_time"),
        )
        .filter(other_start_time__lt=end_time, other_end_time__gt=start_time)
    )
    if clashing.exists():
        raise ValidationError("Driver or bus already assigned to an overlapping shift.")
