from __future__ import annotations

from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """The project's user model, referenced by ``AUTH_USER_MODEL``.

    It adds nothing to ``AbstractUser`` but the ``is_driver`` role probe.
    It is substituted for Django's default so the model can grow without a
    data migration of the auth tables later.
    """

    @property
    def is_driver(self) -> bool:
        """Tell whether this user also holds the driver role.

        Probes the ``driver`` reverse accessor of ``fleet.Driver``.

        Returns:
            True when a ``Driver`` row references this user.

        Note:
            Resolving the accessor issues **one query per call** unless the
            relation was already loaded — so calling this once per row of a
            list view costs one query per row. Use ``select_related('driver')``
            or an ``annotate(...)`` on the queryset when displaying many users.
        """
        return hasattr(self, "driver")
