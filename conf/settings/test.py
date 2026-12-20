"""Settings for pytest."""
import os

# Set before the import: base reads it, also to set up Sentry
os.environ.setdefault('ENV', 'test')

from .base import *  # noqa: E402
from .base import env  # noqa: E402

SECRET_KEY = env('SECRET_KEY', default='insecure-key-for-tests-only')
