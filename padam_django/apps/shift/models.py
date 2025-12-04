from django.core.exceptions import ValidationError
from django.db import models

# Create your models here.
class BusShift(models.Model):
    bus = models.ForeignKey("fleet.Bus", on_delete=models.CASCADE)
    driver = models.ForeignKey("fleet.Driver", on_delete=models.CASCADE)


    @property
    def start_time(self):
        if not self.pk:
            return None
        
        get_first = self.busstop_set.order_by("time").first()
        return get_first.time if get_first else None


    @property
    def end_time(self):
        if not self.pk:
            return None
        
        get_last = self.busstop_set.order_by("time").last()
        return get_last.time if get_last else None


class BusStop(models.Model):
    shift = models.ForeignKey("shift.BusShift", on_delete=models.CASCADE)
    place = models.ForeignKey("geography.Place", on_delete=models.CASCADE)
    time = models.DateTimeField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "shift",
                    "place"
                ],
                name="unique_place_per_shift",
            ),
        ]

    
    def __str__(self):
        return f"Arrêt de bus - {self.place} à {self.time.strftime('%H:%M')}"


    def clean(self):
        if not self.shift_id or not self.time:
            return None
        
        bus = self.shift.bus
        driver = self.shift.driver

        duplicate_place = BusStop.objects.filter(
            shift=self.shift,
            place=self.place
        )

        bus_shifts = BusStop.objects.filter(
            shift__bus=bus,
            time = self.time
        )

        driver_shifts = BusStop.objects.filter(
            shift__driver=driver,
            time = self.time
        )

        if self.pk:
            bus_shifts = bus_shifts.exclude(pk=self.pk)
            duplicate_place = duplicate_place.exclude(pk=self.pk)
            driver_shifts = driver_shifts.exclude(pk=self.pk)
            driver_bus_shifts = driver_bus_shifts.exclude(pk=self.pk)

        if duplicate_place.exists():
            raise ValidationError({"place": "Ce bus s'arrête déjà à cet arrêt."})

        if bus_shifts.exists():
            raise ValidationError("Ce bus a déjà un autre arrêt de prévu à cette heure.")

        if driver_shifts.exists():
            raise ValidationError("Ce chauffeur a déjà un autre arrêt de prévu à cette heure.")
