"""The error pages: their content, and that Django serves them when a request fails."""
from pathlib import Path

import pytest
from django.conf import settings
from django.core.exceptions import PermissionDenied, SuspiciousOperation
from django.template.loader import render_to_string
from django.test import Client
from django.urls import path
from django.views.defaults import server_error

from conf.urls import urlpatterns as project_urlpatterns

# The status of each template, and its title
ERROR_PAGES = {
    '400': (400, 'Bad request'),
    '403': (403, 'Permission denied'),
    '403_csrf': (403, 'Request not verified'),
    '404': (404, 'Page not found'),
    '429': (429, 'Too many requests'),
    '500': (500, 'Server error'),
}
SERVER_ERROR_SOURCE = Path(settings.BASE_DIR) / 'templates' / '500.html'


def forbidden(request):
    raise PermissionDenied


def suspicious(request):
    raise SuspiciousOperation('a detail that visitors must not see')


def broken(request):
    raise RuntimeError('a detail that visitors must not see')


# The project's URLs, which the layout links to, plus views that fail. For the tests marked with this module
urlpatterns = [
    *project_urlpatterns,
    path('forbidden/', forbidden),
    path('suspicious/', suspicious),
    path('broken/', broken),
]


@pytest.mark.parametrize('name', ERROR_PAGES)
def test_error_page_title_matches_its_code(name):
    code, title = ERROR_PAGES[name]

    assert f'<title>{title} ({code})</title>' in render_to_string(f'{name}.html')


@pytest.mark.parametrize('name', ERROR_PAGES)
def test_error_pages_explain_and_link_home(name):
    page = render_to_string(f'{name}.html')

    assert f'>{ERROR_PAGES[name][0]}</p>' in page
    assert '<h1' in page and '<a href="/"' in page


def test_missing_page_shows_the_error_page(db, client):
    response = client.get('/no-such-page/')

    assert response.status_code == 404
    assert 'Page not found' in response.content.decode()


@pytest.mark.urls(__name__)
def test_forbidden_request_shows_the_error_page(db, client):
    response = client.get('/forbidden/')

    assert response.status_code == 403
    assert 'Permission denied' in response.content.decode()


@pytest.mark.urls(__name__)
def test_bad_request_shows_the_error_page(db, client):
    response = client.get('/suspicious/')
    page = response.content.decode()

    assert response.status_code == 400
    assert 'Bad request' in page and 'visitors must not see' not in page


def test_unknown_host_shows_the_error_page(db, client):
    # Rejected early, before the middleware has set request.user
    response = client.get('/', headers={'host': 'evil.example'})

    assert response.status_code == 400
    assert 'Bad request' in response.content.decode()


def test_failed_csrf_check_shows_the_error_page(db):
    response = Client(enforce_csrf_checks=True).post('/accounts/login/', headers={'accept-language': 'es'})

    assert response.status_code == 403
    assert 'Solicitud no verificada' in response.content.decode()


@pytest.mark.urls(__name__)
def test_failing_view_shows_the_server_error_page(client):
    # Without this the test client raises the exception instead of returning the response
    client.raise_request_exception = False

    response = client.get('/broken/')

    assert response.status_code == 500
    assert response.content.decode() == SERVER_ERROR_SOURCE.read_text()


def test_server_error_page_renders_with_no_context(rf):
    # Django's handler gives the template no context: no request, user or settings
    response = server_error(rf.get('/'))

    assert response.status_code == 500
    assert '<h1>Server error</h1>' in response.content.decode()


def test_server_error_page_stands_alone():
    source = SERVER_ERROR_SOURCE.read_text()

    # No template code, and no file to fetch that could be failing too
    assert '{%' not in source and '{{' not in source
    assert '<link' not in source and '<script' not in source and 'src=' not in source
