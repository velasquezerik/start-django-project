import json
import os
import subprocess
import sys

import pytest
from django.conf import settings
from django.core.mail.backends.smtp import EmailBackend

CONSOLE = 'apps.misc.email.EmailBackend'
SMTP = 'django.core.mail.backends.smtp.EmailBackend'


# Variables of the current shell that would change what is being tested
ISOLATED = ('ENV', 'SECRET_KEY', 'ALLOWED_HOSTS', 'EMAIL_', 'SECURE_', 'SESSION_COOKIE_', 'CSRF_', 'USE_X_')
REQUIRED = {'SECRET_KEY': 'a-secret-key', 'ALLOWED_HOSTS': 'example.com'}
SECURITY_SETTINGS = (
    'SECURE_SSL_REDIRECT', 'SESSION_COOKIE_SECURE', 'CSRF_COOKIE_SECURE', 'SECURE_HSTS_SECONDS',
    'SECURE_HSTS_INCLUDE_SUBDOMAINS', 'SECURE_HSTS_PRELOAD',
)


def run_settings(expression, **variables):
    """Evaluate `expression` on the settings in a new process with these variables."""
    code = f'import json; from conf import settings; print(json.dumps({expression}))'
    environ = {name: value for name, value in os.environ.items() if not name.startswith(ISOLATED)}
    return subprocess.run(
        [sys.executable, '-c', code], cwd=settings.BASE_DIR, env=environ | variables, capture_output=True, text=True,
    )


def load_settings(expression, **variables):
    process = run_settings(expression, **variables)
    assert process.returncode == 0, process.stderr
    return json.loads(process.stdout)


def load_mailer(**variables):
    return load_settings('settings.MAILERS["default"]', **variables)


def load_security(**variables):
    names = SECURITY_SETTINGS + ('SECURE_PROXY_SSL_HEADER',)
    return load_settings(f'{{name: getattr(settings, name, None) for name in {names!r}}}', **variables)


def test_dev_prints_email_to_the_console():
    assert load_mailer(ENV='dev') == {'BACKEND': CONSOLE}


@pytest.mark.parametrize('env', ['test', 'qa', 'prod'])
def test_other_environments_use_smtp(env):
    mailer = load_mailer(ENV=env, **REQUIRED)

    assert mailer['BACKEND'] == SMTP
    assert (mailer['OPTIONS']['host'], mailer['OPTIONS']['port']) == ('localhost', 25)
    EmailBackend(alias='default', **mailer['OPTIONS'])


def test_smtp_server_comes_from_the_environment():
    mailer = load_mailer(
        ENV='dev', EMAIL_BACKEND=SMTP, EMAIL_HOST='smtp.example.com', EMAIL_PORT='587',
        EMAIL_HOST_USER='user', EMAIL_HOST_PASSWORD='secret', EMAIL_USE_TLS='on',
    )

    assert mailer['OPTIONS'] == {
        'host': 'smtp.example.com', 'port': 587, 'username': 'user', 'password': 'secret', 'use_tls': True,
    }


@pytest.mark.parametrize('env', ['prod', 'qa'])
@pytest.mark.parametrize('name', ['SECRET_KEY', 'ALLOWED_HOSTS'])
@pytest.mark.parametrize('value', [None, ''])
def test_deployed_environments_require_variables(env, name, value):
    variables = REQUIRED | {'ENV': env, name: value}
    process = run_settings('None', **{key: val for key, val in variables.items() if val is not None})

    assert process.returncode != 0
    assert f'ImproperlyConfigured: Set {name}, required when ENV={env}' in process.stderr


def test_environment_defaults_to_prod():
    process = run_settings('None')

    assert 'Set SECRET_KEY and ALLOWED_HOSTS, required when ENV=prod' in process.stderr


@pytest.mark.parametrize('env', ['dev', 'test'])
def test_local_environments_need_no_variables_or_https(env):
    security = load_security(ENV=env)

    assert not any(security.values())


@pytest.mark.parametrize('env', ['prod', 'qa'])
def test_deployed_environments_use_https(env):
    assert load_security(ENV=env, **REQUIRED) == {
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
        ENV='prod', SECURE_SSL_REDIRECT='off', SESSION_COOKIE_SECURE='off', CSRF_COOKIE_SECURE='off',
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
    assert load_settings('settings.ACCOUNT_LOGOUT_ON_GET', ENV='dev') is False
