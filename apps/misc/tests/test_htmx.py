import re

import pytest
from django.test import Client


@pytest.fixture
def strict_client(db):
    return Client(enforce_csrf_checks=True)


def token_sent_by_htmx(client, url='/'):
    return re.search(r'"x-csrftoken": "(\w+)"', client.get(url).content.decode()).group(1)


@pytest.mark.parametrize('url', ['/', '/accounts/login/'])
def test_pages_load_htmx_with_the_csrf_token(client, db, url):
    page = client.get(url).content.decode()

    assert 'htmx.min.js' in page
    assert re.search(r'<body[^>]*hx-headers=\'\{"x-csrftoken": "\w+"\}\'', page)


def test_htmx_post_gets_only_the_fragment(strict_client):
    headers = {'hx-request': 'true', 'x-csrftoken': token_sent_by_htmx(strict_client)}
    response = strict_client.post('/examples/greeting/', {'name': '<Ada>'}, headers=headers)
    page = response.content.decode()

    assert response.status_code == 200
    assert 'Hello, &lt;Ada&gt;!' in page
    assert 'id="greeting"' in page and '<html' not in page


def test_plain_post_gets_the_whole_page(client, db):
    page = client.post('/examples/greeting/', {'name': 'Ada'}).content.decode()

    assert 'Hello, Ada!' in page and '<html' in page


def test_greeting_needs_the_csrf_token(strict_client):
    response = strict_client.post('/examples/greeting/', {'name': 'Ada'}, headers={'hx-request': 'true'})

    assert response.status_code == 403


def test_greeting_needs_a_post(client, db):
    assert client.get('/examples/greeting/').status_code == 405
