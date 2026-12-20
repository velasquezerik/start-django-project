"""Settings for your own machine."""
import os

# Set before the import: base reads it, also to set up Sentry
os.environ.setdefault('ENV', 'local')

from .base import *  # noqa: E402
from .base import INSTALLED_APPS, env, mailers  # noqa: E402

SECRET_KEY = env('SECRET_KEY', default='insecure-key-for-development-only')
# Emails are printed in the server output
MAILERS = mailers('apps.misc.email.EmailBackend')
INSTALLED_APPS = INSTALLED_APPS + ['django_extensions']
ERROR_PAGE_PREVIEWS = True
