import re

import pytest
from django.contrib.auth import get_user_model
from django.core import mail

from apps.misc.tasks import task_dummy
from conf import celery_app

PASSWORD = 'a-Long-test-passw0rd'


@pytest.fixture
def superuser(db):
    return get_user_model().objects.create_superuser('admin@example.com', password=PASSWORD)


@pytest.mark.parametrize('url', ['/', '/accounts/login/', '/accounts/signup/', '/accounts/password/reset/'])
def test_public_pages(client, db, url):
    assert client.get(url).status_code == 200


def test_signup_verify_and_login(client, db):
    credentials = {'email': 'new@example.com', 'password1': PASSWORD, 'password2': PASSWORD}
    response = client.post('/accounts/signup/', credentials)
    assert response.status_code == 302
    assert len(mail.outbox) == 1

    confirm_path = re.search(r'https?://testserver(\S+)', mail.outbox[0].body).group(1)
    assert client.get(confirm_path).status_code == 200
    assert client.post(confirm_path).status_code == 302

    response = client.post('/accounts/login/', {'login': 'new@example.com', 'password': PASSWORD})
    assert response.status_code == 302
    assert '_auth_user_id' in client.session


@pytest.mark.parametrize('url', [
    '/accounts/email/',
    '/accounts/password/change/',
    '/accounts/sessions/',
    '/accounts/logout/',
    '/admin/',
    '/admin/users/user/',
    '/admin/users/user/add/',
    '/admin/users/group/',
])
def test_authenticated_pages(client, superuser, url):
    client.force_login(superuser)
    assert client.get(url, follow=True).status_code == 200


def test_admin_login_goes_through_allauth(client, db):
    response = client.get('/admin/login/')
    assert response.status_code == 302
    assert response.url.startswith('/accounts/login/')


def test_celery_uses_django_settings(settings):
    assert celery_app.conf.broker_url == settings.CELERY_BROKER_URL
    assert task_dummy.app is celery_app
    assert task_dummy.apply(args=(1, 2)).successful()


def test_logout_needs_a_post(client, superuser):
    client.force_login(superuser)

    assert client.get('/accounts/logout/').status_code == 200
    assert '_auth_user_id' in client.session

    assert client.post('/accounts/logout/').status_code == 302
    assert '_auth_user_id' not in client.session
