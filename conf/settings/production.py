"""Settings for servers that serve real users."""
import os

from django.core.exceptions import ImproperlyConfigured

# Defaults for a deployed server, which variables override. Set before the import: base reads them
os.environ.setdefault('SECURE_SSL_REDIRECT', 'on')
os.environ.setdefault('SESSION_COOKIE_SECURE', 'on')
os.environ.setdefault('CSRF_COOKIE_SECURE', 'on')
os.environ.setdefault('SECURE_HSTS_SECONDS', '3600')
os.environ.setdefault('STATIC_MANIFEST', 'on')

from .base import *  # noqa: E402
from .base import ALLOWED_HOSTS, SECRET_KEY, env  # noqa: E402

REQUIRED = [
    ('SECRET_KEY', SECRET_KEY),
    ('ALLOWED_HOSTS', ALLOWED_HOSTS),
    # Without it the database would be a SQLite file inside the container, lost with it
    ('DATABASE_URL', env('DATABASE_URL', default='')),
]
missing = [name for name, value in REQUIRED if not value]
if missing:
    names = f'{", ".join(missing[:-1])} and {missing[-1]}' if len(missing) > 1 else missing[0]
    raise ImproperlyConfigured(f'Set {names}, required on a deployed server')
