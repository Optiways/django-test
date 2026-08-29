from __future__ import annotations

from typing import Any

from django.core import management
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    """Seed a full set of demo data by chaining the individual generators.

    Counts are fixed here and **not** forwarded from the command line: unlike
    the commands it calls, this one takes no ``-n/--number``.

    Order matters and is not the intuitive one. ``create_drivers`` builds its
    own users through a sub-factory rather than promoting those created just
    before, so the resulting database holds 10 users of which only 5 hold the
    driver role.

    Nothing is transactional, here or in the commands called: a failure in the
    third step leaves the first two committed.
    """

    help = "Create test data"

    def handle(self, *args: Any, **options: Any) -> None:
        management.call_command("create_users", number=5)
        management.call_command("create_drivers", number=5)
        management.call_command("create_buses", number=10)
        management.call_command("create_places", number=30)
