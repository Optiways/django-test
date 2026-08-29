from __future__ import annotations

import factory
from faker import Faker

from . import models

fake = Faker(["fr"])


class PlaceFactory(factory.django.DjangoModelFactory):
    """Build ``Place`` rows at random coordinates with a French street name.

    Coordinates are drawn worldwide, not within France, so a generated place
    bears a French name at an arbitrary point on the globe. Fine for fixtures,
    misleading if read as realistic data.

    Warning:
        Draws are independent, so a batch can collide on the
        ``(longitude, latitude)`` uniqueness constraint and abort mid-way. The
        probability is low; the failure is not reproducible when it happens.
    """

    name = factory.LazyFunction(fake.street_name)

    longitude = factory.LazyFunction(fake.longitude)
    latitude = factory.LazyFunction(fake.latitude)

    class Meta:
        model = models.Place
