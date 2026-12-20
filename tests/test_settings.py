import json
import os
import subprocess
import sys

import pytest
from django.conf import settings
from django.core.mail.backends.smtp import EmailBackend

CONSOLE = 'apps.misc.email.EmailBackend'
SMTP = 'django.core.mail.backends.smtp.EmailBackend'


def load_mailer(**variables):
    """Return MAILERS['default'] as a new process with these variables sees it."""
    code = 'import json; from conf import settings; print(json.dumps(settings.MAILERS["default"]))'
    environ = {name: value for name, value in os.environ.items() if name != 'ENV' and not name.startswith('EMAIL_')}
    output = subprocess.check_output([sys.executable, '-c', code], cwd=settings.BASE_DIR, env=environ | variables)
    return json.loads(output)


def test_dev_prints_email_to_the_console():
    assert load_mailer(ENV='dev') == {'BACKEND': CONSOLE}


@pytest.mark.parametrize('env', ['test', 'qa', 'prod'])
def test_other_environments_use_smtp(env):
    mailer = load_mailer(ENV=env)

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
