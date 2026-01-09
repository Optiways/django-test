from django.db import models


class Place(models.Model):
    name = models.CharField("Name of the place", max_length=50)

    longitude = models.DecimalField("Longitude", max_digits=9, decimal_places=6)
    latitude = models.DecimalField("Latitude", max_digits=9, decimal_places=6)

    class Meta:
        # Two places cannot be located at the same coordinates.
        unique_together = (("longitude", "latitude"), )

    def __str__(self):
        return f"Place: {self.name} (id: {self.pk})"

class BusStop(Place):
    stop_name = models.CharField("Name of the bus stop", max_length=100)

    class Meta:
        verbose_name_plural = "BusStops"

    def __str__(self):
        return f"Bus stop: {self.stop_name} (id: {self.pk})"