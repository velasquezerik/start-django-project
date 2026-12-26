"""Settings for a shared development server: production, with debugging extras."""
import os

# Defaults, which variables override. Set before the import: base reads them, ENV also to set up Sentry
os.environ.setdefault('ENV', 'development')
os.environ.setdefault('USE_DJANGO_EXTENSIONS', 'on')
os.environ.setdefault('ERROR_PAGE_PREVIEWS', 'on')

from .production import *  # noqa: E402
