from __future__ import annotations

import factory
from faker import Faker

from . import models

fake = Faker(["fr"])


class DriverFactory(factory.django.DjangoModelFactory):
    """Build ``Driver`` rows, each with a freshly created user.

    Warning:
        The ``SubFactory`` **creates a new user** rather than reusing an
        existing one. Running ``create_users`` then ``create_drivers`` — which
        is what ``create_data`` does — therefore leaves two disjoint sets of
        users: those from the first command hold no role at all. Pass an
        explicit ``user=`` to attach a driver to an existing user.
    """

    user = factory.SubFactory("padam_django.apps.users.factories.UserFactory")

    class Meta:
        model = models.Driver


class BusFactory(factory.django.DjangoModelFactory):
    licence_plate = factory.LazyFunction(fake.license_plate)

    class Meta:
        model = models.Bus
