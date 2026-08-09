from django.contrib.gis.db import models as gis_models
from django.db import models


class Place(models.Model):
    name = models.CharField("Name of the place", max_length=50)

    # Spatial location point field (longitude, latitude) in WGS84 projection
    location = gis_models.PointField("Location", srid=4326, spatial_index=True, unique=True, default='POINT(0 0)')


    @property
    def longitude(self):
        return self.location.x if self.location else None

    @property
    def latitude(self):
        return self.location.y if self.location else None

    def __str__(self):
        return f"Place: {self.name} (id: {self.pk})"
