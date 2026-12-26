"""
Settings shared by every environment.

Do not select this module. Use local, development, test or production.

Each behaviour has its own variable. The other modules only change defaults, by setting a variable
that is missing before they import this one, and add what has to differ in code.
"""
import os
import re

import environ
from celery.schedules import crontab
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
ERROR_PAGE_PREVIEWS = env.bool('ERROR_PAGE_PREVIEWS', default=False)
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
# HTTPS
# -----------------------------------------------------------------------------
# Off unless set. The production settings turn the first three on and start HSTS
SECURE_SSL_REDIRECT = env.bool('SECURE_SSL_REDIRECT', default=False)
SESSION_COOKIE_SECURE = env.bool('SESSION_COOKIE_SECURE', default=False)
CSRF_COOKIE_SECURE = env.bool('CSRF_COOKIE_SECURE', default=False)
# Browsers remember HSTS, so start low and raise it once HTTPS works
SECURE_HSTS_SECONDS = env.int('SECURE_HSTS_SECONDS', default=0)
SECURE_HSTS_INCLUDE_SUBDOMAINS = env.bool('SECURE_HSTS_INCLUDE_SUBDOMAINS', default=False)
SECURE_HSTS_PRELOAD = env.bool('SECURE_HSTS_PRELOAD', default=False)
# Only safe behind a proxy that always sets or removes X-Forwarded-Proto
if env.bool('USE_X_FORWARDED_PROTO', default=False):
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# -----------------------------------------------------------------------------
# Databases
# -----------------------------------------------------------------------------
DJANGO_DATABASE_URL = env.db('DATABASE_URL', default='sqlite:///db.sqlite3')
DATABASES = {'default': DJANGO_DATABASE_URL}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# -----------------------------------------------------------------------------
# Cache
# -----------------------------------------------------------------------------
# allauth counts sign-in attempts here to limit them. The default is kept in memory, separately by each process,
# so a deploy with more than one needs a shared one, such as redis://redis:6379/2
CACHES = {'default': env.cache_url('CACHE_URL', default='locmemcache://')}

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

# Extra management commands, such as shell_plus. A development dependency, not in the production image
if env.bool('USE_DJANGO_EXTENSIONS', default=False):
    INSTALLED_APPS.append('django_extensions')

MIDDLEWARE = [
    # First, so that health checks skip the HTTPS redirect and ALLOWED_HOSTS
    'apps.misc.middleware.HealthCheckMiddleware',
    'django.middleware.security.SecurityMiddleware',
    # Serves the collected static files, also with DEBUG off
    'whitenoise.middleware.WhiteNoiseMiddleware',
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
# Where return values are kept, for a day. Unset keeps none
CELERY_RESULT_BACKEND = env('CELERY_RESULT_BACKEND', default=None)
# Seconds. At the soft limit the task gets SoftTimeLimitExceeded and can clean up; at the other it is killed
CELERY_TASK_SOFT_TIME_LIMIT = env.int('CELERY_TASK_SOFT_TIME_LIMIT', default=300)
CELERY_TASK_TIME_LIMIT = env.int('CELERY_TASK_TIME_LIMIT', default=360)
# A task stays in the queue until it has finished, so that one whose worker is stopped or dies runs again.
# Every task must therefore be safe to run twice
CELERY_TASK_ACKS_LATE = True
# Also when its process is killed, such as for using too much memory: retried up to the task's max_retries, so that
# one that always crashes does not loop for ever
CELERY_TASK_REJECT_ON_WORKER_LOST = True
CELERY_TASK_RETRY_ON_WORKER_LOST = True
# Each process reserves only the task it runs, leaving the rest for other workers
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
# Seconds that running tasks get to finish when the worker is stopped, before they go back to the queue. Must be less
# than the time the platform allows before it kills the worker. Needs REMAP_SIGTERM=SIGQUIT, set in the image
CELERY_WORKER_SOFT_SHUTDOWN_TIMEOUT = env.float('CELERY_WORKER_SOFT_SHUTDOWN_TIMEOUT', default=20)
# Tasks that Celery Beat queues on a schedule, in TIME_ZONE
CELERY_TIMEZONE = TIME_ZONE
CELERY_BEAT_SCHEDULE = {
    'clear-expired-sessions': {
        'task': 'apps.misc.tasks.clear_expired_sessions',
        'schedule': crontab(hour=3, minute=0),
    },
}

# -----------------------------------------------------------------------------
# Static & Media Files
# -----------------------------------------------------------------------------
STATIC_URL = env('STATIC_URL', default='/static/')
# Where collectstatic puts the files to be served. Not for source files
STATIC_ROOT = env('STATIC_ROOT', default=root_path('staticfiles'))
# Source files that belong to no app
STATICFILES_DIRS = [root_path('static')]

MEDIA_URL = env('MEDIA_URL', default='/media/')
MEDIA_ROOT = env('MEDIA_ROOT', default=root_path('media'))

# -----------------------------------------------------------------------------
# Storage files
# -----------------------------------------------------------------------------
# Where static and uploaded files are kept: local folders, a Google Cloud Storage bucket or an S3 bucket
STORAGE_BACKEND = env('STORAGE_BACKEND', default='local')
if STORAGE_BACKEND not in ('local', 's3', 'gcs'):
    raise ImproperlyConfigured(f'STORAGE_BACKEND must be local, s3 or gcs, not {STORAGE_BACKEND!r}')
# Ignoring the old variable would send uploads to the local disk without a word
if env.bool('USE_STORAGE', default=False):
    raise ImproperlyConfigured('USE_STORAGE was replaced: set STORAGE_BACKEND=gcs and remove it')
# With local storage, static files served by WhiteNoise compressed and with a hash in the name, so that browsers
# can keep them. Needs collectstatic, which the Docker image runs when it is built
STATIC_MANIFEST = env.bool('STATIC_MANIFEST', default=False)


def bucket_names(media_variable, static_variable):
    """Read the two buckets. Static files are public and uploads private, so they cannot share one."""
    media, static = env(media_variable, default=''), env(static_variable, default='')
    if not media or not static:
        raise ImproperlyConfigured(
            f'Set {media_variable} and {static_variable}, required with STORAGE_BACKEND={STORAGE_BACKEND}'
        )
    if media == static:
        raise ImproperlyConfigured(f'{media_variable} and {static_variable} must be different buckets')
    return media, static


# In a bucket, uploads get signed links that expire and static files plain public ones.
# file_overwrite is off so that two uploads with the same name are both kept
if STORAGE_BACKEND == 's3':
    # boto3 finds the credentials: AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY, or the role of the server
    AWS_STORAGE_BUCKET_NAME, AWS_STATIC_BUCKET_NAME = bucket_names(
        'AWS_STORAGE_BUCKET_NAME', 'AWS_STATIC_BUCKET_NAME',
    )
    AWS_S3_REGION_NAME = env('AWS_S3_REGION_NAME', default='') or None
    # Only for services compatible with S3, such as MinIO or Cloudflare R2
    AWS_S3_ENDPOINT_URL = env('AWS_S3_ENDPOINT_URL', default='') or None
    STORAGES = {
        'default': {'BACKEND': 'storages.backends.s3.S3Storage', 'OPTIONS': {'file_overwrite': False}},
        'staticfiles': {
            'BACKEND': 'storages.backends.s3.S3Storage',
            'OPTIONS': {
                'bucket_name': AWS_STATIC_BUCKET_NAME,
                'querystring_auth': False,
                # A CDN or public domain in front of the bucket, without https://
                'custom_domain': env('AWS_STATIC_CUSTOM_DOMAIN', default='') or None,
            },
        },
    }

elif STORAGE_BACKEND == 'gcs':
    # google-auth finds the credentials: the key file named by GOOGLE_APPLICATION_CREDENTIALS, or the identity
    # of the server. Without a key file, signing the links to uploads needs GS_IAM_SIGN_BLOB
    GS_IAM_SIGN_BLOB = env.bool('GS_IAM_SIGN_BLOB', default=False)
    # The service account that signs, if not the one of the credentials
    GS_SA_EMAIL = env('GS_SA_EMAIL', default='') or None
    GS_BUCKET_NAME, GS_STATIC_BUCKET_NAME = bucket_names('GS_BUCKET_NAME', 'GS_STATIC_BUCKET_NAME')
    STORAGES = {
        'default': {'BACKEND': 'storages.backends.gcloud.GoogleCloudStorage', 'OPTIONS': {'file_overwrite': False}},
        'staticfiles': {
            'BACKEND': 'storages.backends.gcloud.GoogleCloudStorage',
            'OPTIONS': {'bucket_name': GS_STATIC_BUCKET_NAME, 'querystring_auth': False},
        },
    }

elif STATIC_MANIFEST:
    STORAGES = {
        'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
        'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage'},
    }

# -----------------------------------------------------------------------------
# Logging
# -----------------------------------------------------------------------------
# The console is always used, for the platform to collect. LOG_TO_FILE adds a rotating file
LOG_TO_FILE = env.bool('LOG_TO_FILE', default=False)
LOGS_ROOT = env('LOGS_ROOT', default=root_path('logs'))
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'console_format': {
            'format': '%(name)-12s %(levelname)-8s %(message)s'
        },
    },
    'handlers': {
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
            'formatter': 'console_format'
        },
    },
    # Warnings and errors from libraries
    'root': {
        'level': 'WARNING',
        'handlers': ['console'],
    },
    'loggers': {
        'django': {
            'level': 'INFO',
            'handlers': ['console'],
            'propagate': False,
        },
        'apps': {
            'level': 'DEBUG',
            'handlers': ['console'],
            'propagate': False,
        }

    }
}

if LOG_TO_FILE:
    os.makedirs(LOGS_ROOT, exist_ok=True)
    LOGGING['formatters']['file_format'] = {
        'format': '%(asctime)s %(name)-12s %(levelname)-8s %(message)s'
    }
    LOGGING['handlers']['file'] = {
        'level': 'INFO',
        'class': 'logging.handlers.RotatingFileHandler',
        'filename': os.path.join(LOGS_ROOT, 'django.log'),
        'maxBytes': 1024 * 1024 * 15,  # 15MB
        'backupCount': 10,
        'formatter': 'file_format',
    }
    for logger in (LOGGING['root'], *LOGGING['loggers'].values()):
        logger['handlers'].append('file')

# -----------------------------------------------------------------------------
# Sentry
# -----------------------------------------------------------------------------
USE_SENTRY = env.bool('USE_SENTRY', default=False)

if USE_SENTRY:
    from conf import sentry

    sentry.init(
        dsn=env('SENTRY_DSN'),
        environment=ENV,
        # The version of the code, such as a tag or commit. The image has no .git to read it from
        release=env('SENTRY_RELEASE', default=None),
        # Share of errors sent, from 0 to 1
        sample_rate=env.float('SENTRY_SAMPLE_RATE', default=1.0),
        # Share of requests and tasks traced for performance. Unset turns tracing off
        traces_sample_rate=env.float('SENTRY_TRACES_SAMPLE_RATE', default=None),
        send_pii=env.bool('SENTRY_SEND_PII', default=False),
    )

# -----------------------------------------------------------------------------
# allauth settings
# -----------------------------------------------------------------------------
# Proxies in front of the site, to read the visitor's address from X-Forwarded-For. allauth limits requests by
# address, so behind a proxy 0 counts all visitors as one. Only safe if each proxy sets or appends to that header
ALLAUTH_TRUSTED_PROXY_COUNT = env.int('ALLAUTH_TRUSTED_PROXY_COUNT', default=0)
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
