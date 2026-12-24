import pytest

from conf.context_processors import palette


def test_brand_name_is_used_everywhere(db, client, admin_client, settings):
    settings.BRAND_NAME = 'My Shop'

    home = client.get('/').content.decode()
    assert '<title>My Shop | Home Page</title>' in home and '<h1>My Shop</h1>' in home
    assert '<span class="brand-text">My Shop</span>' in client.get('/accounts/login/').content.decode()
    assert 'My Shop admin' in admin_client.get('/admin/').content.decode()


def test_logo_and_favicon_are_configurable(db, client, settings):
    settings.BRAND_LOGO = 'https://example.com/logo.svg'
    settings.BRAND_FAVICON = 'img/other.png'
    page = client.get('/').content.decode()

    assert '<img src="https://example.com/logo.svg" alt="" class="brand-image">' in page
    assert '<link rel="icon" href="/static/img/other.png">' in page


def test_default_brand_keeps_the_stylesheet_colors(db, client, settings):
    settings.BRAND_LOGO = settings.BRAND_COLOR = ''
    page = client.get('/').content.decode()

    assert '--bs-primary' not in page and 'brand-image' not in page


def test_brand_color_replaces_the_primary_color(db, client, settings):
    settings.BRAND_COLOR = '#7c3aed'
    for url in ('/', '/accounts/login/'):
        page = client.get(url).content.decode()

        assert '--bs-primary: #7c3aed;' in page and '--bs-primary-rgb: 124, 58, 237;' in page


@pytest.mark.parametrize('color, text', [('#0d6efd', '#fff'), ('#000000', '#fff'), ('#ffc107', '#000')])
def test_text_on_the_brand_color_stays_readable(color, text):
    assert palette(color)['text'] == text
