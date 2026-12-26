"""
Settings shared by every environment.

Do not select this module. Use local, development, test or production.
"""
import os
import re

import environ
from django.core.exceptions import ImproperlyConfigured

env = environ.Env()
root_path = environ.Path(__file__) - 3

# -----------------------------------------------------------------------------
# Basic Config
# -----------------------------------------------------------------------------
# A name for this deploy, such as qa. It is only a label, sent to Sentry
ENV = env('ENV', default='production')
DEBUG = env.bool('DEBUG', default=False)
BASE_DIR = root_path()
ROOT_URLCONF = 'conf.urls'
WSGI_APPLICATION = 'conf.wsgi.application'

# -----------------------------------------------------------------------------
# Brand
# -----------------------------------------------------------------------------
# What makes each project look different. Change the defaults here; `make rename` changes the name
BRAND_NAME = env('BRAND_NAME', default="Start Django")
# Static file or URL of the logo shown next to the name. Empty shows the name alone
BRAND_LOGO = env('BRAND_LOGO', default='')
BRAND_FAVICON = env('BRAND_FAVICON', default='img/favicon.png')
# Main color as #rrggbb. Empty keeps AdminLTE's blue
BRAND_COLOR = env('BRAND_COLOR', default='')
if BRAND_COLOR and not re.fullmatch(r'#[0-9a-fA-F]{6}', BRAND_COLOR):
    raise ImproperlyConfigured(f'BRAND_COLOR must look like #1a2b3c, not {BRAND_COLOR!r}')

# -----------------------------------------------------------------------------
# Time & Language
# -----------------------------------------------------------------------------
LANGUAGE_CODE = env('LANGUAGE_CODE', default='en-us')
TIME_ZONE = env('TIMEZONE', default='UTC')
USE_I18N = env('USE_I18N', default=True)
USE_TZ = env('USE_TZ', default=True)
LANGUAGES = [
    ("en-us", "English"),
    ("es", "Español"),
]
# Remember the language chosen in the selector for a year, not only until the browser closes
LANGUAGE_COOKIE_AGE = 60 * 60 * 24 * 365
# Translations of this project's own text; allauth and Django bring their own
LOCALE_PATHS = [root_path('locale')]

# -----------------------------------------------------------------------------
# Emails
# -----------------------------------------------------------------------------
DEFAULT_FROM_EMAIL = env('DEFAULT_FROM_EMAIL', default='no-reply@example.com')
SMTP_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'


def mailers(default_backend):
    """Build MAILERS, with EMAIL_BACKEND overriding the default backend."""
    backend = env('EMAIL_BACKEND', default=default_backend)
    mailer = {'BACKEND': backend}
    # Other backends reject these options
    if backend == SMTP_BACKEND:
        mailer['OPTIONS'] = {
            'host': env('EMAIL_HOST', default='localhost'),
            'port': env.int('EMAIL_PORT', default=25),
            'username': env('EMAIL_HOST_USER', default=''),
            'password': env('EMAIL_HOST_PASSWORD', default=''),
            'use_tls': env.bool('EMAIL_USE_TLS', default=False),
        }
    return {'default': mailer}


MAILERS = mailers(SMTP_BACKEND)

# -----------------------------------------------------------------------------
# Security and Users
# -----------------------------------------------------------------------------
SECRET_KEY = env('SECRET_KEY', default='')
ALLOWED_HOSTS = env.list('ALLOWED_HOSTS', default=[])
CSRF_TRUSTED_ORIGINS = env.list('CSRF_TRUSTED_ORIGINS', default=[])
# Preview the error pages at /error/<code>/
ERROR_PAGE_PREVIEWS = False
AUTH_USER_MODEL = 'users.User'
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]
AUTHENTICATION_BACKENDS = (
    'django.contrib.auth.backends.ModelBackend',

    # `allauth` specific authentication methods, such as login by email
    'allauth.account.auth_backends.AuthenticationBackend',
)
LOGIN_URL = env('LOGIN_URL', default='/accounts/login/')
LOGIN_REDIRECT_URL = env('LOGIN_REDIRECT_URL', default='/')

# -----------------------------------------------------------------------------
# Databases
# -----------------------------------------------------------------------------
DJANGO_DATABASE_URL = env.db('DATABASE_URL', default='sqlite:///db.sqlite3')
DATABASES = {'default': DJANGO_DATABASE_URL}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# -----------------------------------------------------------------------------
# Applications configuration
# -----------------------------------------------------------------------------
INSTALLED_APPS = [
    # First party
    # 'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',

    # Third party
    'allauth',
    'allauth.account',
    'allauth.usersessions',
    'django_htmx',

    # Local
    'conf.apps.CustomAdminConfig',
    'apps.misc',
    'apps.users',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    # Picks the language from the browser, after the session and before the URLs are resolved
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    # Adds request.htmx
    'django_htmx.middleware.HtmxMiddleware',

    # allauth middleware:
    'allauth.account.middleware.AccountMiddleware',
    'allauth.usersessions.middleware.UserSessionsMiddleware',
]

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [
            root_path('templates')
        ],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'conf.context_processors.brand',
            ],
        },
    },
]

# -----------------------------------------------------------------------------
# Celery
# -----------------------------------------------------------------------------
CELERY_BROKER_URL = env('CELERY_BROKER_URL', default='redis://cache')
CELERY_TASK_ALWAYS_EAGER = env('CELERY_TASK_ALWAYS_EAGER', default=False)

# -----------------------------------------------------------------------------
# Static & Media Files
# -----------------------------------------------------------------------------
STATIC_URL = env('STATIC_URL', default='/static/')
STATIC_ROOT = env('STATIC_ROOT', default=root_path('static'))

MEDIA_URL = env('MEDIA_URL', default='/media/')
MEDIA_ROOT = env('MEDIA_ROOT', default=root_path('media'))

# -----------------------------------------------------------------------------
# Storage files
# -----------------------------------------------------------------------------
USE_STORAGE = env.bool('USE_STORAGE', default=False)

if USE_STORAGE:
    from google.oauth2 import service_account

    STORAGES = {"default": {"BACKEND": "storages.backends.gcloud.GoogleCloudStorage"},
                "staticfiles": {"BACKEND": "storages.backends.gcloud.GoogleCloudStorage"}
                }
    GS_BUCKET_NAME = env('GS_BUCKET_NAME', default='YOUR_BUCKET_NAME_GOES_HERE')

    GS_CREDENTIALS = service_account.Credentials.from_service_account_file(
        "gcpCredential.json"
    )

# -----------------------------------------------------------------------------
# Logging
# -----------------------------------------------------------------------------
LOGS_ROOT = env('LOGS_ROOT', default=root_path('logs'))
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'console_format': {
            'format': '%(name)-12s %(levelname)-8s %(message)s'
        },
        'file_format': {
            'format': '%(asctime)s %(name)-12s %(levelname)-8s %(message)s'
        }
    },
    'handlers': {
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
            'formatter': 'console_format'
        },
        'file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': os.path.join(LOGS_ROOT, 'django.log'),
            'maxBytes': 1024 * 1024 * 15,  # 15MB
            'backupCount': 10,
            'formatter': 'file_format',
        },
    },
    'loggers': {
        'django': {
            'level': 'INFO',
            'handlers': ['console', 'file'],
            'propagate': False,
        },
        'apps': {
            'level': 'DEBUG',
            'handlers': ['console', 'file'],
            'propagate': False,
        }

    }
}

# -----------------------------------------------------------------------------
# Sentry
# -----------------------------------------------------------------------------
USE_SENTRY = env.bool('USE_SENTRY', default=False)

if USE_SENTRY:
    import sentry_sdk
    from sentry_sdk.integrations.django import DjangoIntegration

    sentry_sdk.init(
        dsn=env('SENTRY_DSN'),
        integrations=[DjangoIntegration()],
        environment=ENV
    )

# -----------------------------------------------------------------------------
# allauth settings
# -----------------------------------------------------------------------------
ACCOUNT_LOGIN_METHODS = set(env.list('ACCOUNT_LOGIN_METHODS', default=['email']))
ACCOUNT_SIGNUP_FIELDS = env.list('ACCOUNT_SIGNUP_FIELDS', default=['email*', 'password1*', 'password2*'])
ACCOUNT_CHANGE_EMAIL = env.bool('ACCOUNT_CHANGE_EMAIL', default=True)
ACCOUNT_USER_MODEL_USERNAME_FIELD = env('ACCOUNT_USER_MODEL_USERNAME_FIELD', default=None)
ACCOUNT_EMAIL_VERIFICATION = env('ACCOUNT_EMAIL_VERIFICATION', default='mandatory')
SITE_ID = 1
ACCOUNT_EMAIL_NOTIFICATIONS = env.bool('ACCOUNT_EMAIL_NOTIFICATIONS', default=True)
ACCOUNT_LOGOUT_ON_GET = env.bool('ACCOUNT_LOGOUT_ON_GET', default=False)
ACCOUNT_LOGOUT_ON_PASSWORD_CHANGE = env.bool('ACCOUNT_LOGOUT_ON_PASSWORD_CHANGE', default=True)
ACCOUNT_UNIQUE_EMAIL = env.bool('ACCOUNT_UNIQUE_EMAIL', default=True)
ADMIN_LOGIN_USING_ALLAUTH = env.bool('ADMIN_LOGIN_USING_ALLAUTH', default=True)
USERSESSIONS_TRACK_ACTIVITY = env.bool('USERSESSIONS_TRACK_ACTIVITY', default=True)
