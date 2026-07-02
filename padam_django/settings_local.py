import os

from padam_django.settings import *  # noqa: F401, F403

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("POSTGRES_DB", "padam"),
        "USER": os.environ.get("POSTGRES_USER", "padam"),
        "PASSWORD": os.environ.get("POSTGRES_PASSWORD", "padam"),
        "HOST": os.environ.get("POSTGRES_HOST", "localhost"),
        "PORT": os.environ.get("POSTGRES_PORT", "5432"),
    }
}

INSTALLED_APPS = [  # noqa: F405
    *INSTALLED_APPS,
    "django.contrib.postgres",
    "padam_django.apps.transport",
]
