from .base import *

SECRET_KEY = "django_test_secret_key"

DEBUG = False

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
    }
}
