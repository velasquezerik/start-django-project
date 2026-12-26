"""
Settings for pytest.

They use the defaults in base, whatever is set in the shell or a .env file, so tests behave the same everywhere.
"""
import os

import environ

# The only variables read: the database, to test on PostgreSQL, and the name of the deploy
_variables = {name: os.environ[name] for name in ('DATABASE_URL', 'ENV') if name in os.environ}
environ.Env.ENVIRON = {'ENV': 'test', **_variables}
try:
    from .base import *  # noqa: E402
finally:
    environ.Env.ENVIRON = os.environ
# Celery reads these itself, over the settings
os.environ.pop('CELERY_BROKER_URL', None)
os.environ.pop('CELERY_RESULT_BACKEND', None)

SECRET_KEY = 'insecure-key-for-tests-only'
# Fast and unsafe: the tests create users and sign in many times
PASSWORD_HASHERS = ['django.contrib.auth.hashers.MD5PasswordHasher']
