import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from django.conf import settings
from django.core.mail.backends.smtp import EmailBackend

CONSOLE = 'apps.misc.email.EmailBackend'
SMTP = 'django.core.mail.backends.smtp.EmailBackend'


# Variables of the current shell that would change what is being tested
ISOLATED = (
    'DJANGO_SETTINGS_MODULE', 'DEBUG', 'ENV', 'SECRET_KEY', 'ALLOWED_HOSTS', 'DATABASE_URL', 'EMAIL_', 'SECURE_',
    'ERROR_PAGE_PREVIEWS', 'USE_DJANGO_EXTENSIONS',
    'SESSION_COOKIE_', 'CSRF_', 'USE_X_', 'BRAND_',
    'CACHE_', 'ALLAUTH_', 'LOG', 'SENTRY_', 'USE_SENTRY', 'CELERY_', 'STORAGE_', 'USE_STORAGE', 'GS_', 'AWS_',
    'GOOGLE_', 'STATIC_',
)
DEPLOYED = ['development', 'production']
REQUIRED = {
    'SECRET_KEY': 'a-secret-key', 'ALLOWED_HOSTS': 'example.com', 'DATABASE_URL': 'postgres://u:p@db:5432/app',
}
SECURITY_SETTINGS = (
    'SECURE_SSL_REDIRECT', 'SESSION_COOKIE_SECURE', 'CSRF_COOKIE_SECURE', 'SECURE_HSTS_SECONDS',
    'SECURE_HSTS_INCLUDE_SUBDOMAINS', 'SECURE_HSTS_PRELOAD',
)


def run_settings(expression, module, setup='', **variables):
    """Evaluate `expression` on a settings module in a new process with these variables."""
    code = f'import json; {setup}from conf.settings import {module} as settings; print(json.dumps({expression}))'
    environ = {name: value for name, value in os.environ.items() if not name.startswith(ISOLATED)}
    return subprocess.run(
        [sys.executable, '-c', code], cwd=settings.BASE_DIR, env=environ | variables, capture_output=True, text=True,
    )


def load_settings(expression, module, setup='', **variables):
    process = run_settings(expression, module, setup, **variables)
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


@pytest.mark.parametrize('module', ['local', 'development', 'production'])
@pytest.mark.parametrize('value', ['on', 'off'])
def test_debugging_extras_follow_their_variables(module, value):
    expression = '["django_extensions" in settings.INSTALLED_APPS, settings.ERROR_PAGE_PREVIEWS]'
    variables = {'USE_DJANGO_EXTENSIONS': value, 'ERROR_PAGE_PREVIEWS': value}

    assert load_settings(expression, module, **REQUIRED, **variables) == [value == 'on'] * 2


def test_local_environment_can_turn_https_on():
    security = load_security('local', SECURE_SSL_REDIRECT='on', USE_X_FORWARDED_PROTO='on')

    assert security['SECURE_SSL_REDIRECT'] is True
    assert security['SECURE_PROXY_SSL_HEADER'] == ['HTTP_X_FORWARDED_PROTO', 'https']


@pytest.mark.parametrize(('module', 'variables', 'hashed'), [
    ('local', {}, False),
    ('local', {'STATIC_MANIFEST': 'on'}, True),
    ('production', {}, True),
    ('production', {'STATIC_MANIFEST': 'off'}, False),
])
def test_static_manifest(module, variables, hashed):
    # Unset, Django's own storages apply
    storages = load_settings('getattr(settings, "STORAGES", {})', module, **REQUIRED, **variables)

    assert ('Manifest' in str(storages)) is hashed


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


def logging_handlers(**variables):
    expression = '[sorted(settings.LOGGING["handlers"]), settings.LOGGING["loggers"]["apps"]["handlers"]]'
    return load_settings(expression, 'production', **REQUIRED, **variables)


def test_logs_go_only_to_the_console_by_default(tmp_path):
    folder = tmp_path / 'logs'

    assert logging_handlers(LOGS_ROOT=str(folder)) == [['console'], ['console']]
    assert not folder.exists()


def test_file_logging_creates_its_folder(tmp_path):
    folder = tmp_path / 'logs'

    assert logging_handlers(LOG_TO_FILE='on', LOGS_ROOT=str(folder)) == [['console', 'file'], ['console', 'file']]
    assert folder.is_dir()


STORAGE = '[settings.STORAGE_BACKEND, getattr(settings, "STORAGES", None), getattr(settings, "GS_BUCKET_NAME", None)]'
@pytest.mark.parametrize('variables', [{}, {'STORAGE_BACKEND': 'local'}, {'USE_STORAGE': 'off'}])
def test_files_are_stored_locally_by_default(variables):
    assert load_settings(STORAGE, 'local', **variables) == ['local', None, None]


S3 = {'STORAGE_BACKEND': 's3', 'AWS_STORAGE_BUCKET_NAME': 'uploads', 'AWS_STATIC_BUCKET_NAME': 'assets'}
GCS = {'STORAGE_BACKEND': 'gcs', 'GS_BUCKET_NAME': 'uploads', 'GS_STATIC_BUCKET_NAME': 'assets'}


def test_files_can_be_stored_in_google_cloud():
    backend = 'storages.backends.gcloud.GoogleCloudStorage'

    assert load_settings(STORAGE, 'local', **GCS) == ['gcs', {
        'default': {'BACKEND': backend, 'OPTIONS': {'file_overwrite': False}},
        'staticfiles': {'BACKEND': backend, 'OPTIONS': {'bucket_name': 'assets', 'querystring_auth': False}},
    }, 'uploads']


def test_google_signing_options():
    expression = '[settings.GS_IAM_SIGN_BLOB, settings.GS_SA_EMAIL, getattr(settings, "GS_CREDENTIALS", None)]'

    assert load_settings(expression, 'local', **GCS) == [False, None, None]
    assert load_settings(
        expression, 'local', GS_IAM_SIGN_BLOB='on', GS_SA_EMAIL='app@example.com', **GCS,
    ) == [True, 'app@example.com', None]


def test_google_links_use_the_key_file_named_in_the_environment(tmp_path):
    # A made-up key, to sign without a network call
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048).private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption(),
    )
    path = tmp_path / 'key.json'
    path.write_text(json.dumps({
        'type': 'service_account', 'project_id': 'a-project', 'private_key': key.decode(),
        'client_email': 'app@a-project.iam.gserviceaccount.com', 'token_uri': 'https://oauth2.googleapis.com/token',
    }))
    setup = 'import django; django.setup(); from django.core.files.storage import storages; '

    links = load_settings(
        '[storages[name].url("a.css") for name in ("default", "staticfiles")]', 'local', setup=setup,
        DJANGO_SETTINGS_MODULE='conf.settings.local', GOOGLE_APPLICATION_CREDENTIALS=str(path), **GCS,
    )

    assert links[0].startswith('https://storage.googleapis.com/uploads/a.css?')
    assert 'X-Goog-Signature=' in links[0]
    assert links[1] == 'https://storage.googleapis.com/assets/a.css'


def test_files_can_be_stored_in_s3():
    backend = 'storages.backends.s3.S3Storage'

    assert load_settings(STORAGE.replace('GS_', 'AWS_STORAGE_'), 'local', **S3) == ['s3', {
        'default': {'BACKEND': backend, 'OPTIONS': {'file_overwrite': False}},
        'staticfiles': {
            'BACKEND': backend,
            'OPTIONS': {'bucket_name': 'assets', 'querystring_auth': False, 'custom_domain': None},
        },
    }, 'uploads']


def test_s3_links_are_signed_for_uploads_only():
    # Building a link makes no network call
    setup = 'import django; django.setup(); from django.core.files.storage import storages; '
    links = load_settings(
        '[storages[name].url("a.css") for name in ("default", "staticfiles")]', 'local', setup=setup,
        DJANGO_SETTINGS_MODULE='conf.settings.local', AWS_S3_REGION_NAME='us-east-1',
        AWS_ACCESS_KEY_ID='fake', AWS_SECRET_ACCESS_KEY='fake', **S3,
    )

    assert links[0].startswith('https://uploads.s3.amazonaws.com/a.css?')
    assert 'Signature=' in links[0]
    assert links[1] == 'https://assets.s3.amazonaws.com/a.css'


@pytest.mark.parametrize('variables,message', [
    ({'STORAGE_BACKEND': 'azure'}, "STORAGE_BACKEND must be local, s3 or gcs, not 'azure'"),
    ({'USE_STORAGE': 'on'}, 'USE_STORAGE was replaced'),
    (S3 | {'AWS_STORAGE_BUCKET_NAME': ''}, 'Set AWS_STORAGE_BUCKET_NAME and AWS_STATIC_BUCKET_NAME'),
    (S3 | {'AWS_STATIC_BUCKET_NAME': ''}, 'Set AWS_STORAGE_BUCKET_NAME and AWS_STATIC_BUCKET_NAME'),
    (S3 | {'AWS_STATIC_BUCKET_NAME': 'uploads'}, 'must be different buckets'),
    (GCS | {'GS_STATIC_BUCKET_NAME': ''}, 'Set GS_BUCKET_NAME and GS_STATIC_BUCKET_NAME'),
    (GCS | {'GS_STATIC_BUCKET_NAME': 'uploads'}, 'must be different buckets'),
])
def test_unusable_storage_settings_stop_django(variables, message):
    process = run_settings('None', 'local', **variables)

    assert process.returncode != 0
    assert message in process.stderr


@pytest.mark.parametrize('module', ['local', *DEPLOYED])
def test_cache_is_in_memory_unless_cache_url_is_set(module):
    cache = load_settings('settings.CACHES["default"]', module, **REQUIRED)

    assert cache['BACKEND'] == 'django.core.cache.backends.locmem.LocMemCache'


def test_trusted_proxy_count_comes_from_the_environment():
    setting = 'settings.ALLAUTH_TRUSTED_PROXY_COUNT'

    assert load_settings(setting, 'production', **REQUIRED) == 0
    assert load_settings(setting, 'production', **REQUIRED, ALLAUTH_TRUSTED_PROXY_COUNT='1') == 1


def test_cache_url_selects_redis():
    # Making the cache imports the Redis client, without connecting
    setup = 'import django; django.setup(); from django.core.cache import cache; '

    assert load_settings(
        '[settings.CACHES["default"], type(cache._cache).__name__]', 'local', setup=setup,
        DJANGO_SETTINGS_MODULE='conf.settings.local', CACHE_URL='redis://redis:6379/2',
    ) == [
        {'BACKEND': 'django.core.cache.backends.redis.RedisCache', 'LOCATION': 'redis://redis:6379/2'},
        'RedisCacheClient',
    ]


@pytest.mark.parametrize('module', DEPLOYED)
def test_deployed_environments_serve_static_files_with_whitenoise(module):
    backend = 'settings.STORAGES["staticfiles"]["BACKEND"]'

    assert load_settings(backend, module, **REQUIRED) == 'whitenoise.storage.CompressedManifestStaticFilesStorage'
    assert load_settings(backend, module, **REQUIRED, **S3) == 'storages.backends.s3.S3Storage'


def test_collected_static_files_are_served_with_debug_off(tmp_path):
    # A page first: it fails if it uses a static file that was not collected
    setup = (
        'import django; django.setup(); '
        'from django.core.management import call_command; '
        'call_command("collectstatic", interactive=False, verbosity=0); '
        'from django.templatetags.static import static; from django.test import Client; '
        'client = Client(); page = client.get("/accounts/login/", secure=True); '
        'url = static("img/favicon.png"); file = client.get(url, secure=True); '
    )
    variables = REQUIRED | {'ALLOWED_HOSTS': 'testserver'}

    page, url, status, cache = load_settings(
        '[page.status_code, url, file.status_code, file.headers["Cache-Control"]]', 'production', setup=setup,
        DJANGO_SETTINGS_MODULE='conf.settings.production', STATIC_ROOT=str(tmp_path), **variables,
    )

    assert (page, status) == (200, 200)
    assert re.fullmatch(r'/static/img/favicon\.[0-9a-f]{12}\.png', url)
    assert 'immutable' in cache


def sentry_options(**variables):
    names = ('release', 'sample_rate', 'traces_sample_rate', 'data_collection')
    expression = (
        '(lambda client: {**{name: client.options[name] for name in %r}, '
        '"integrations": sorted(client.integrations)})(__import__("sentry_sdk").get_client())' % (names,)
    )
    dsn = 'http://key@127.0.0.1:9/1'
    return load_settings(expression, 'production', **REQUIRED, USE_SENTRY='on', SENTRY_DSN=dsn, **variables)


def test_sentry_covers_celery_and_sends_no_personal_data_by_default():
    options = sentry_options()

    assert {'celery', 'django'} <= set(options['integrations'])
    assert (options['sample_rate'], options['traces_sample_rate']) == (1.0, None)
    data = options['data_collection']
    assert not any(data[name] for name in ('user_info', 'http_bodies', 'stack_frame_variables', 'queues'))
    assert data['cookies']['mode'] == data['url_query_params']['mode'] == 'off'


def test_sentry_options_come_from_the_environment():
    options = sentry_options(
        SENTRY_RELEASE='shop@1.2.0', SENTRY_SAMPLE_RATE='0.5', SENTRY_TRACES_SAMPLE_RATE='0.1', SENTRY_SEND_PII='on',
    )

    assert options['release'] == 'shop@1.2.0'
    assert (options['sample_rate'], options['traces_sample_rate']) == (0.5, 0.1)
    assert options['data_collection']['user_info'] is True
