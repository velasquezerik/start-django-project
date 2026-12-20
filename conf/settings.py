import os

import environ
from django.core.exceptions import ImproperlyConfigured

env = environ.Env()
root_path = environ.Path(__file__) - 2

# -----------------------------------------------------------------------------
# Basic Config
# -----------------------------------------------------------------------------
ENV = env('ENV', default='prod')
assert ENV in ['dev', 'test', 'prod', 'qa']
# Environments that serve real users, with stricter defaults
DEPLOYED = ENV in ['prod', 'qa']
DEBUG = env.bool('DEBUG', default=False)
BASE_DIR = root_path()
ROOT_URLCONF = env('ROOT_URLCONF', default='conf.urls')
WSGI_APPLICATION = env('WSGI_APPLICATION', default='conf.wsgi.application')

# -----------------------------------------------------------------------------
# Time & Language
# -----------------------------------------------------------------------------
LANGUAGE_CODE = env('LANGUAGE_CODE', default='en-us')
TIME_ZONE = env('TIMEZONE', default='UTC')
USE_I18N = env('USE_I18N', default=True)
USE_TZ = env('USE_TZ', default=True)
LANGUAGES = [
    ("en-us", "English"),
    ("es", "Spanish"),
]

# -----------------------------------------------------------------------------
# Emails
# -----------------------------------------------------------------------------
DEFAULT_FROM_EMAIL = env('DEFAULT_FROM_EMAIL', default='no-reply@example.com')
SMTP_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
MAILERS = {
    'default': {
        'BACKEND': env(
            'EMAIL_BACKEND',
            default='apps.misc.email.EmailBackend' if ENV == 'dev' else SMTP_BACKEND,
        ),
    },
}
# Other backends reject these options
if MAILERS['default']['BACKEND'] == SMTP_BACKEND:
    MAILERS['default']['OPTIONS'] = {
        'host': env('EMAIL_HOST', default='localhost'),
        'port': env.int('EMAIL_PORT', default=25),
        'username': env('EMAIL_HOST_USER', default=''),
        'password': env('EMAIL_HOST_PASSWORD', default=''),
        'use_tls': env.bool('EMAIL_USE_TLS', default=False),
    }

# -----------------------------------------------------------------------------
# Security and Users
# -----------------------------------------------------------------------------
SECRET_KEY = env('SECRET_KEY', default='' if DEPLOYED else 'insecure-key-for-development-only')
ALLOWED_HOSTS = env.list('ALLOWED_HOSTS', default=[])
if DEPLOYED:
    missing = [name for name, value in [('SECRET_KEY', SECRET_KEY), ('ALLOWED_HOSTS', ALLOWED_HOSTS)] if not value]
    if missing:
        raise ImproperlyConfigured(f'Set {" and ".join(missing)}, required when ENV={ENV}')
CSRF_TRUSTED_ORIGINS = env.list('CSRF_TRUSTED_ORIGINS', default=[])

# HTTPS
SECURE_SSL_REDIRECT = env.bool('SECURE_SSL_REDIRECT', default=DEPLOYED)
SESSION_COOKIE_SECURE = env.bool('SESSION_COOKIE_SECURE', default=DEPLOYED)
CSRF_COOKIE_SECURE = env.bool('CSRF_COOKIE_SECURE', default=DEPLOYED)
# Browsers remember HSTS, so start low and raise it once HTTPS works
SECURE_HSTS_SECONDS = env.int('SECURE_HSTS_SECONDS', default=3600 if DEPLOYED else 0)
SECURE_HSTS_INCLUDE_SUBDOMAINS = env.bool('SECURE_HSTS_INCLUDE_SUBDOMAINS', default=False)
SECURE_HSTS_PRELOAD = env.bool('SECURE_HSTS_PRELOAD', default=False)
# Only safe behind a proxy that always sets or removes X-Forwarded-Proto
if env.bool('USE_X_FORWARDED_PROTO', default=False):
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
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

DEFAULT_AUTO_FIELD = env('DEFAULT_AUTO_FIELD', default='django.db.models.BigAutoField')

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

    # Local
    'conf.apps.CustomAdminConfig',
    'apps.misc',
    'apps.users',
]

if ENV == 'dev':
    INSTALLED_APPS += [
        'django_extensions',
    ]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',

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
