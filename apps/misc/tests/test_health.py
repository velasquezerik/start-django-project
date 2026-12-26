import pytest
from django.db import OperationalError, connection


@pytest.mark.parametrize('path', ['/health/', '/health/ready/'])
def test_probes_skip_the_host_check_and_https_redirect(client, db, settings, path):
    settings.ALLOWED_HOSTS = ['example.com']
    settings.SECURE_SSL_REDIRECT = True

    response = client.get(path, headers={'host': '10.0.0.1'})

    assert response.status_code == 200
    assert response.content == b'ok'
    assert 'no-store' in response['Cache-Control']


def test_without_the_database_the_app_is_alive_but_not_ready(client, monkeypatch):
    def fail():
        raise OperationalError('no connection')

    monkeypatch.setattr(connection, 'cursor', fail)

    assert client.get('/health/').status_code == 200
    response = client.get('/health/ready/')
    assert response.status_code == 503
    assert response.content == b'unavailable'
