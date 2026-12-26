import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from django.conf import settings
from django.core.mail.backends.smtp import EmailBackend

CONSOLE = 'apps.misc.email.EmailBackend'
SMTP = 'django.core.mail.backends.smtp.EmailBackend'


# Variables of the current shell that would change what is being tested
ISOLATED = (
    'DJANGO_SETTINGS_MODULE', 'DEBUG', 'ENV', 'SECRET_KEY', 'ALLOWED_HOSTS', 'DATABASE_URL', 'EMAIL_', 'SECURE_',
    'SESSION_COOKIE_', 'CSRF_', 'USE_X_', 'BRAND_',
)
DEPLOYED = ['development', 'production']
REQUIRED = {
    'SECRET_KEY': 'a-secret-key', 'ALLOWED_HOSTS': 'example.com', 'DATABASE_URL': 'postgres://u:p@db:5432/app',
}
SECURITY_SETTINGS = (
    'SECURE_SSL_REDIRECT', 'SESSION_COOKIE_SECURE', 'CSRF_COOKIE_SECURE', 'SECURE_HSTS_SECONDS',
    'SECURE_HSTS_INCLUDE_SUBDOMAINS', 'SECURE_HSTS_PRELOAD',
)


def run_settings(expression, module, **variables):
    """Evaluate `expression` on a settings module in a new process with these variables."""
    code = f'import json; from conf.settings import {module} as settings; print(json.dumps({expression}))'
    environ = {name: value for name, value in os.environ.items() if not name.startswith(ISOLATED)}
    return subprocess.run(
        [sys.executable, '-c', code], cwd=settings.BASE_DIR, env=environ | variables, capture_output=True, text=True,
    )


def load_settings(expression, module, **variables):
    process = run_settings(expression, module, **variables)
    assert process.returncode == 0, process.stderr
    return json.loads(process.stdout)


def load_mailer(module, **variables):
    return load_settings('settings.MAILERS["default"]', module, **variables)


def load_security(module, **variables):
    names = SECURITY_SETTINGS + ('SECURE_PROXY_SSL_HEADER',)
    return load_settings(f'{{name: getattr(settings, name, None) for name in {names!r}}}', module, **variables)


def test_local_prints_email_to_the_console():
    assert load_mailer('local') == {'BACKEND': CONSOLE}


@pytest.mark.parametrize('module', ['test', *DEPLOYED])
def test_other_environments_use_smtp(module):
    mailer = load_mailer(module, **REQUIRED)

    assert mailer['BACKEND'] == SMTP
    assert (mailer['OPTIONS']['host'], mailer['OPTIONS']['port']) == ('localhost', 25)
    EmailBackend(alias='default', **mailer['OPTIONS'])


def test_smtp_server_comes_from_the_environment():
    mailer = load_mailer(
        'local', EMAIL_BACKEND=SMTP, EMAIL_HOST='smtp.example.com', EMAIL_PORT='587',
        EMAIL_HOST_USER='user', EMAIL_HOST_PASSWORD='secret', EMAIL_USE_TLS='on',
    )

    assert mailer['OPTIONS'] == {
        'host': 'smtp.example.com', 'port': 587, 'username': 'user', 'password': 'secret', 'use_tls': True,
    }


@pytest.mark.parametrize('module', DEPLOYED)
@pytest.mark.parametrize('name', ['SECRET_KEY', 'ALLOWED_HOSTS', 'DATABASE_URL'])
@pytest.mark.parametrize('value', [None, ''])
def test_deployed_environments_require_variables(module, name, value):
    variables = REQUIRED | {name: value}
    process = run_settings('None', module, **{key: val for key, val in variables.items() if val is not None})

    assert process.returncode != 0
    assert f'ImproperlyConfigured: Set {name}, required on a deployed server' in process.stderr


@pytest.mark.parametrize('module', DEPLOYED)
def test_deployed_environments_list_every_missing_variable(module):
    process = run_settings('None', module)

    assert process.returncode != 0
    assert 'Set SECRET_KEY, ALLOWED_HOSTS and DATABASE_URL, required on a deployed server' in process.stderr


@pytest.mark.parametrize('module', DEPLOYED)
def test_deployed_environments_use_the_database_url(module):
    database = load_settings('settings.DATABASES["default"]["ENGINE"]', module, **REQUIRED)

    assert database == 'django.db.backends.postgresql'


@pytest.mark.parametrize('module', ['local', 'test'])
def test_local_environments_default_to_sqlite(module):
    assert load_settings('settings.DATABASES["default"]["ENGINE"]', module) == 'django.db.backends.sqlite3'


@pytest.mark.parametrize('path', ['manage.py', 'conf/wsgi.py', 'conf/celery.py'])
def test_settings_default_to_production(path):
    source = (Path(settings.BASE_DIR) / path).read_text()

    assert "setdefault('DJANGO_SETTINGS_MODULE', 'conf.settings.production')" in source


@pytest.mark.parametrize('module', ['local', 'test', *DEPLOYED])
def test_environment_label(module):
    assert load_settings('settings.ENV', module, **REQUIRED) == module
    assert load_settings('settings.ENV', module, ENV='qa', **REQUIRED) == 'qa'


@pytest.mark.parametrize('module', ['local', 'test', 'development', 'production'])
def test_debugging_extras(module):
    expression = '["django_extensions" in settings.INSTALLED_APPS, settings.ERROR_PAGE_PREVIEWS, settings.DEBUG]'
    extras = module in ('local', 'development')

    assert load_settings(expression, module, **REQUIRED) == [extras, extras, False]


@pytest.mark.parametrize('module', ['local', 'test'])
def test_local_environments_need_no_variables_or_https(module):
    security = load_security(module)

    assert not any(security.values())


@pytest.mark.parametrize('module', DEPLOYED)
def test_deployed_environments_use_https(module):
    assert load_security(module, **REQUIRED) == {
        'SECURE_SSL_REDIRECT': True,
        'SESSION_COOKIE_SECURE': True,
        'CSRF_COOKIE_SECURE': True,
        'SECURE_HSTS_SECONDS': 3600,
        'SECURE_HSTS_INCLUDE_SUBDOMAINS': False,
        'SECURE_HSTS_PRELOAD': False,
        'SECURE_PROXY_SSL_HEADER': None,
    }


def test_https_settings_come_from_the_environment():
    security = load_security(
        'production', SECURE_SSL_REDIRECT='off', SESSION_COOKIE_SECURE='off', CSRF_COOKIE_SECURE='off',
        SECURE_HSTS_SECONDS='31536000', SECURE_HSTS_INCLUDE_SUBDOMAINS='on', SECURE_HSTS_PRELOAD='on',
        USE_X_FORWARDED_PROTO='on', **REQUIRED,
    )

    assert security == {
        'SECURE_SSL_REDIRECT': False,
        'SESSION_COOKIE_SECURE': False,
        'CSRF_COOKIE_SECURE': False,
        'SECURE_HSTS_SECONDS': 31536000,
        'SECURE_HSTS_INCLUDE_SUBDOMAINS': True,
        'SECURE_HSTS_PRELOAD': True,
        'SECURE_PROXY_SSL_HEADER': ['HTTP_X_FORWARDED_PROTO', 'https'],
    }


def test_logout_on_get_is_off_by_default():
    assert load_settings('settings.ACCOUNT_LOGOUT_ON_GET', 'local') is False


def test_brand_color_must_be_a_hex_color():
    process = run_settings('settings.BRAND_COLOR', 'local', BRAND_COLOR='red; }')

    assert process.returncode != 0
    assert 'BRAND_COLOR must look like' in process.stderr


def test_test_settings_ignore_the_environment():
    expression = '[settings.ACCOUNT_EMAIL_VERIFICATION, settings.CELERY_TASK_ALWAYS_EAGER, settings.DEBUG]'
    variables = {'ACCOUNT_EMAIL_VERIFICATION': 'none', 'CELERY_TASK_ALWAYS_EAGER': 'on', 'DEBUG': 'on'}

    assert load_settings(expression, 'test', **variables) == ['mandatory', False, False]


def test_test_settings_read_the_database_url():
    database = load_settings('settings.DATABASES["default"]["ENGINE"]', 'test', **REQUIRED)

    assert database == 'django.db.backends.postgresql'
