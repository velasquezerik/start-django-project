import pytest

PAGES = ['/', '/accounts/login/']


@pytest.mark.parametrize('url', PAGES)
def test_pages_offer_the_theme_and_language_selectors(client, db, url):
    page = client.get(url).content.decode()

    for theme in ('light', 'dark', 'auto'):
        assert f'data-bs-theme-value="{theme}"' in page
    assert 'action="/i18n/setlang/"' in page and 'value="es"' in page
    assert 'id="confirm-dialog"' in page


def test_chosen_language_wins_over_the_browser_and_is_remembered(client, db, settings):
    response = client.post('/i18n/setlang/', {'language': 'es', 'next': '/accounts/login/'})

    assert response.status_code == 302 and response.url == '/accounts/login/'
    assert response.cookies[settings.LANGUAGE_COOKIE_NAME]['max-age'] == settings.LANGUAGE_COOKIE_AGE
    assert '<html lang="es">' in client.get('/', HTTP_ACCEPT_LANGUAGE='en').content.decode()


def test_language_selector_does_not_redirect_to_other_sites(client, db):
    response = client.post('/i18n/setlang/', {'language': 'es', 'next': 'https://evil.example/'})

    assert response.url == '/'
