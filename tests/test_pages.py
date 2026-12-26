from pathlib import Path

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.messages import constants
from django.contrib.messages.storage.base import Message
from django.contrib.staticfiles import finders
from django.template.loader import render_to_string


def test_navigation_bar_follows_the_session(db, client, django_user_model):
    anonymous = client.get('/').content.decode()
    assert 'brand-link' in anonymous and 'Sign In' in anonymous and 'Sign Out' not in anonymous

    client.force_login(django_user_model.objects.create_user(email='ada@example.com', password='secret-pass-1'))
    signed_in = client.get('/').content.decode()
    assert 'Sign Out' in signed_in and 'Sign In' not in signed_in


def test_messages_partial_draws_each_message_as_a_toast():
    messages = [Message(constants.SUCCESS, 'Saved it'), Message(constants.ERROR, 'Broke it')]
    page = render_to_string('partials/messages.html', {'messages': messages})

    assert 'Saved it' in page and 'Broke it' in page
    assert page.count('class="toast show') == 2
    assert 'text-bg-success' in page and 'text-bg-danger' in page
    # Errors stay until closed
    assert page.count('data-bs-autohide="false"') == 1
    assert 'class="toast show' not in render_to_string('partials/messages.html', {'messages': []})


def test_home_page_shows_messages(db, client, django_user_model):
    client.force_login(django_user_model.objects.create_user(email='ada@example.com', password='secret-pass-1'))
    response = client.post('/accounts/logout/', follow=True)

    assert 'You have signed out.' in response.content.decode()


def test_page_declares_its_language(db, client, settings):
    assert f'<html lang="{settings.LANGUAGE_CODE}">' in client.get('/').content.decode()


def test_favicon_exists():
    assert finders.find('img/favicon.png')


@pytest.mark.parametrize('first, last, full, short', [
    ('Ada', 'Lovelace', 'Ada Lovelace', 'Ada'),
    ('Ada', None, 'Ada', 'Ada'),
    (None, 'Lovelace', 'Lovelace', ''),
    (None, None, '', ''),
])
def test_user_names(first, last, full, short):
    user = get_user_model()(first_name=first, last_name=last)

    assert (user.get_full_name(), user.get_short_name()) == (full, short)


def test_dark_mode_follows_the_system(db, client):
    page = client.get('/').content.decode()

    assert 'prefers-color-scheme: dark' in page and 'data-bs-theme' in page


def test_pages_use_theme_aware_backgrounds():
    templates = Path(settings.BASE_DIR, 'templates')
    offenders = [str(path) for path in templates.rglob('*.html') if 'bg-white' in path.read_text()]

    assert offenders == []


@pytest.mark.parametrize('url', ['/accounts/email/', '/accounts/password/change/', '/accounts/sessions/'])
def test_sidebar_marks_the_current_account_page(db, client, django_user_model, url):
    client.force_login(django_user_model.objects.create_user(email='ada@example.com', password='secret-pass-1'))
    page = client.get(url).content.decode()

    assert f'class="nav-link active" href="{url}"' in ' '.join(page.split())
    assert page.count('nav-link active') == 1


def test_sign_in_pages_have_no_app_shell(db, client):
    page = client.get('/accounts/login/').content.decode()

    assert 'login-box' in page and 'app-sidebar' not in page


def test_assets_are_pinned_with_integrity_hashes():
    source = Path(settings.BASE_DIR, 'templates', 'base.html').read_text()

    assert source.count('https://cdn.jsdelivr.net/') == source.count('integrity="sha384-') == 6
