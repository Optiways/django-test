from __future__ import annotations

from typing import TYPE_CHECKING, Any

from django.core.management.base import BaseCommand

if TYPE_CHECKING:
    from argparse import ArgumentParser


class CreateDataBaseCommand(BaseCommand):
    """Base command for the ``create_*`` demo-data generators.

    Provides the shared ``-n/--number`` option and exposes the parsed value as
    ``self.number``. Subclasses must call ``super().handle(...)`` **before**
    reading ``self.number``, since that call is what populates it.

    Neither this class nor its subclasses wrap creation in a transaction: a
    failure partway through a batch leaves the rows already created committed.
    """

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        self.number: int = 0
        super().__init__(*args, **kwargs)

    def add_arguments(self, parser: ArgumentParser) -> None:
        parser.add_argument(
            "--number",
            "-n",
            dest="number",
            default=5,
            type=int,
            help="Specify the number of items to create",
        )

    def _init_options(self, **options: Any) -> None:
        self.number = options["number"]

    def handle(self, *args: Any, **options: Any) -> None:
        self._init_options(**options)
