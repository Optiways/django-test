from __future__ import annotations

import factory
from faker import Faker

from . import models

fake = Faker(["fr"])


class UserFactory(factory.django.DjangoModelFactory):
    """Build ``User`` rows with French-locale fake identities.

    Warning:
        ``fake.user_name`` gives **no uniqueness guarantee**, while
        ``AbstractUser.username`` is ``unique=True``. Two identical draws inside
        one batch raise ``IntegrityError`` and abort the command with part of
        the batch already committed. A ``factory.Sequence`` or a unique-aware
        Faker provider is the durable fix.

        The factory also leaves the password unusable: no ``set_password`` is
        called, so instances cannot log in. They are display fixtures.
    """

    username = factory.LazyFunction(fake.user_name)
    email = factory.LazyFunction(fake.ascii_email)
    first_name = factory.LazyFunction(fake.first_name)
    last_name = factory.LazyFunction(fake.last_name)

    class Meta:
        model = models.User
