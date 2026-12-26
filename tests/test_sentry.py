import os
import subprocess
import sys

import pytest
from django.conf import settings

from conf.sentry import before_send

# Traces one request with a reset key in its path, and prints what would be sent. Without tables the request
# also fails, so an error event is sent too. It runs in its own process, as starting Sentry patches Django for good
TRACED_REQUEST = """
from wsgiref.util import setup_testing_defaults

import sentry_sdk
from sentry_sdk.transport import Transport

from conf import sentry


class Capture(Transport):
    def capture_envelope(self, envelope):
        print(envelope.serialize().decode())


sentry.init(dsn='http://key@127.0.0.1:9/1', send_pii=True, traces_sample_rate=1.0, transport=Capture)

from django.core.wsgi import get_wsgi_application

environ = {'PATH_INFO': '/accounts/password/reset/key/3-SECRETKEY/', 'HTTP_HOST': 'example.com'}
setup_testing_defaults(environ)
b''.join(get_wsgi_application()(environ, lambda *args: None))
sentry_sdk.flush()
"""


def test_account_keys_are_removed_from_errors_and_traces(tmp_path):
    environ = os.environ | {
        'DJANGO_SETTINGS_MODULE': 'conf.settings.local',
        'DATABASE_URL': f'sqlite:///{tmp_path}/db.sqlite3',
        'ALLOWED_HOSTS': 'example.com',
        'USE_SENTRY': 'off',
    }

    process = subprocess.run(
        [sys.executable, '-c', TRACED_REQUEST], cwd=settings.BASE_DIR, env=environ, capture_output=True, text=True,
    )

    assert process.returncode == 0, process.stderr
    # Both were sent, with the key replaced
    assert '"type":"event"' in process.stdout
    assert '"type":"span"' in process.stdout
    assert '/accounts/password/reset/key/[Filtered]' in process.stdout
    assert 'SECRETKEY' not in process.stdout


@pytest.mark.parametrize('path', ['password/reset/key/3-abc123-def456', 'confirm-email/MQ:1abc:xyz'])
def test_account_keys_never_reach_sentry(path):
    url = f'https://example.com/accounts/{path}/'
    event = {'request': {'url': url}, 'breadcrumbs': {'values': [{'message': f'Error: {url}'}]}, 'level': 'error'}

    sent = before_send(event, {})

    hidden = url.rsplit('/', 2)[0] + '/[Filtered]/'
    assert sent['request']['url'] == hidden
    assert sent['breadcrumbs']['values'][0]['message'] == f'Error: {hidden}'
    assert sent['level'] == 'error'
