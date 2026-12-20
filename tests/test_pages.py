import pytest
from django.contrib.auth import get_user_model
from django.contrib.staticfiles import finders
from django.template.loader import render_to_string


@pytest.mark.parametrize('code', [403, 404, 429, 500])
def test_error_page_title_matches_its_code(code):
    assert f'<title>Error {code}</title>' in render_to_string(f'{code}.html')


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
