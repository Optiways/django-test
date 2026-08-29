from __future__ import annotations

from typing import Any

from padam_django.apps.common.management.base import CreateDataBaseCommand
from padam_django.apps.users.factories import UserFactory


class Command(CreateDataBaseCommand):
    help = "Create few users"

    def handle(self, *args: Any, **options: Any) -> None:
        super().handle(*args, **options)
        self.stdout.write(f"Creating {self.number} users ...")
        UserFactory.create_batch(size=self.number)
