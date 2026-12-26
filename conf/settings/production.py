"""Settings for servers that serve real users."""
from django.core.exceptions import ImproperlyConfigured

from .base import *
from .base import ALLOWED_HOSTS, SECRET_KEY, STORAGE_BACKEND, env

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

# HTTPS
SECURE_SSL_REDIRECT = env.bool('SECURE_SSL_REDIRECT', default=True)
SESSION_COOKIE_SECURE = env.bool('SESSION_COOKIE_SECURE', default=True)
CSRF_COOKIE_SECURE = env.bool('CSRF_COOKIE_SECURE', default=True)
# Browsers remember HSTS, so start low and raise it once HTTPS works
SECURE_HSTS_SECONDS = env.int('SECURE_HSTS_SECONDS', default=3600)
SECURE_HSTS_INCLUDE_SUBDOMAINS = env.bool('SECURE_HSTS_INCLUDE_SUBDOMAINS', default=False)
SECURE_HSTS_PRELOAD = env.bool('SECURE_HSTS_PRELOAD', default=False)
# Only safe behind a proxy that always sets or removes X-Forwarded-Proto
if env.bool('USE_X_FORWARDED_PROTO', default=False):
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Static files served by WhiteNoise: compressed, with a hash in the name so that browsers can keep them.
# Needs collectstatic, which the Docker image runs when it is built
if STORAGE_BACKEND == 'local':
    STORAGES = {
        'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
        'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage'},
    }
