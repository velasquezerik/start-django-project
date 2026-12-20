"""Settings for a shared development server: production, with debugging extras."""
import os

# Set before the import: base reads it, also to set up Sentry
os.environ.setdefault('ENV', 'development')

from .production import *  # noqa: E402
from .production import INSTALLED_APPS  # noqa: E402

INSTALLED_APPS = INSTALLED_APPS + ['django_extensions']
ERROR_PAGE_PREVIEWS = True
