"""The account flows of django-allauth, as this project configures them."""
import re

import pytest
from allauth.account.adapter import get_adapter
from allauth.account.models import EmailAddress
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.test import Client

EMAIL = 'ada@example.com'
NEW_EMAIL = 'new@example.com'
PASSWORD = 'a-Long-test-passw0rd'
NEW_PASSWORD = 'another-Long-passw0rd'


@pytest.fixture(autouse=True)
def empty_cache():
    """allauth counts attempts in the cache, which would otherwise carry over between tests."""
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def user(db):
    user = get_user_model().objects.create_user(EMAIL, password=PASSWORD)
    EmailAddress.objects.create(user=user, email=EMAIL, primary=True, verified=True)
    return user


def sign_in(client, email=EMAIL, password=PASSWORD):
    return client.post('/accounts/login/', {'login': email, 'password': password})


def signed_in(client):
    """Ask for a page that needs a user, so a session that was ended does not count."""
    return client.get('/accounts/email/').status_code == 200


def link_in_email(message):
    return re.search(r'https?://testserver(\S+)', message.body).group(1)


def test_password_reset(client, user):
    response = client.post('/accounts/password/reset/', {'email': EMAIL})
    assert response.status_code == 302
    assert [message.to for message in mail.outbox] == [[EMAIL]]

    link = link_in_email(mail.outbox[0])
    # The link redirects to a URL without the key, where the new password is posted
    form_url = client.get(link).url
    response = client.post(form_url, {'password1': NEW_PASSWORD, 'password2': NEW_PASSWORD})
    assert response.status_code == 302

    user.refresh_from_db()
    assert user.check_password(NEW_PASSWORD)
    sign_in(client, password=NEW_PASSWORD)
    assert signed_in(client)

    # The link works only once
    used = Client().get(link, follow=True)
    assert used.context['token_fail']


def test_password_reset_does_not_reveal_unknown_addresses(client, db):
    response = client.post('/accounts/password/reset/', {'email': 'nobody@example.com'})

    assert response.status_code == 302 and response.url == '/accounts/password/reset/done/'
    assert [message.to for message in mail.outbox] == [['nobody@example.com']]
    assert '/password/reset/key/' not in mail.outbox[0].body


def test_password_change(client, user):
    other = Client()
    sign_in(client)
    sign_in(other)

    data = {'oldpassword': PASSWORD, 'password1': NEW_PASSWORD, 'password2': NEW_PASSWORD}
    assert client.post('/accounts/password/change/', data).status_code == 302

    user.refresh_from_db()
    assert user.check_password(NEW_PASSWORD)
    # ACCOUNT_LOGOUT_ON_PASSWORD_CHANGE signs out here, and the new password ends the other session
    assert not signed_in(client)
    assert not signed_in(other)


def test_password_change_needs_the_current_password(client, user):
    sign_in(client)

    data = {'oldpassword': 'wrong', 'password1': NEW_PASSWORD, 'password2': NEW_PASSWORD}
    response = client.post('/accounts/password/change/', data)

    assert 'oldpassword' in response.context['form'].errors
    user.refresh_from_db()
    assert user.check_password(PASSWORD)


def test_email_change(client, user):
    sign_in(client)

    response = client.post('/accounts/email/', {'email': NEW_EMAIL, 'action_add': ''})
    assert response.status_code == 302

    # The old address stays in use until the new one is confirmed
    user.refresh_from_db()
    assert user.email == EMAIL
    confirmation = next(message for message in mail.outbox if message.to == [NEW_EMAIL])
    assert client.post(link_in_email(confirmation)).status_code == 302

    user.refresh_from_db()
    assert user.email == NEW_EMAIL
    assert list(EmailAddress.objects.values_list('email', 'primary', 'verified')) == [(NEW_EMAIL, True, True)]
    sign_in(Client(), email=EMAIL)
    new_client = Client()
    sign_in(new_client, email=NEW_EMAIL)
    assert signed_in(new_client)


def test_ending_other_sessions(client, user):
    other = Client()
    sign_in(client)
    sign_in(other)
    assert signed_in(client) and signed_in(other)

    assert client.post('/accounts/sessions/').status_code == 302

    assert signed_in(client)
    assert not signed_in(other)


@pytest.mark.parametrize('email, password', [(EMAIL, 'wrong'), ('nobody@example.com', PASSWORD)])
def test_wrong_password_or_email(client, user, email, password):
    response = sign_in(client, email=email, password=password)

    assert response.status_code == 200
    # The same message for both, so it does not reveal which accounts exist
    assert response.context['form'].non_field_errors() == [
        'The email address and/or password you specified are not correct.'
    ]
    assert '_auth_user_id' not in client.session


def test_failed_sign_ins_are_limited(client, user):
    for _ in range(5):
        sign_in(client, password='wrong')

    response = sign_in(client)

    assert response.context['form'].non_field_errors() == ['Too many failed login attempts. Try again later.']
    assert '_auth_user_id' not in client.session


def test_password_reset_requests_are_limited(client, user):
    for _ in range(5):
        assert client.post('/accounts/password/reset/', {'email': EMAIL}).status_code == 302

    response = client.post('/accounts/password/reset/', {'email': EMAIL})

    assert response.status_code == 429
    assert 'Too many requests' in response.content.decode()
    assert len(mail.outbox) == 5


# The visitor sent the first address, and the proxy appended the second
@pytest.mark.parametrize('proxies,address', [(0, '10.0.0.1'), (1, '203.0.113.7')])
def test_visitor_address_behind_a_proxy(rf, settings, proxies, address):
    settings.ALLAUTH_TRUSTED_PROXY_COUNT = proxies
    request = rf.get('/', REMOTE_ADDR='10.0.0.1', HTTP_X_FORWARDED_FOR='198.51.100.9, 203.0.113.7')

    assert get_adapter().get_client_ip(request) == address
