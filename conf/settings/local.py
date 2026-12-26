"""Settings for your own machine."""
import os

# Defaults, which variables override. Set before the import: base reads them, ENV also to set up Sentry
os.environ.setdefault('ENV', 'local')
os.environ.setdefault('USE_DJANGO_EXTENSIONS', 'on')
os.environ.setdefault('ERROR_PAGE_PREVIEWS', 'on')

from .base import *  # noqa: E402
from .base import env, mailers  # noqa: E402

SECRET_KEY = env('SECRET_KEY', default='insecure-key-for-development-only')
# Emails are printed in the server output
MAILERS = mailers('apps.misc.email.EmailBackend')
