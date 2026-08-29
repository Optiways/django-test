from __future__ import annotations

from django.db import models


class Place(models.Model):
    """A geographic point a bus can call at.

    Coordinates are stored as fixed-point decimals rather than floats, so two
    places compared by coordinates compare exactly — which is what the
    uniqueness constraint below relies on. ``max_digits=9`` with
    ``decimal_places=6`` gives three integer digits: enough for a longitude in
    [-180, 180], and roughly 0.1 m of resolution.

    Note the asymmetry: the pair of coordinates is unique, the name is not.
    Two places may share a name; none may share a location.
    """

    name = models.CharField("Name of the place", max_length=50)

    longitude = models.DecimalField("Longitude", max_digits=9, decimal_places=6)
    latitude = models.DecimalField("Latitude", max_digits=9, decimal_places=6)

    class Meta:
        # Two places cannot be located at the same coordinates.
        unique_together = (("longitude", "latitude"),)

    def __str__(self) -> str:
        return f"Place: {self.name} (id: {self.pk})"
