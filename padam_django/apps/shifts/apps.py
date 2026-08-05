from django.apps import AppConfig


class ShiftsConfig(AppConfig):
    name = "padam_django.apps.shifts"
    models_module = "padam_django.apps.shifts"
    label = "shifts"

    def ready(self):
        import padam_django.apps.shifts.signals  # noqa: F401
