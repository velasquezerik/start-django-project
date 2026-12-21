import gettext
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from django.conf import settings

PO = Path(settings.BASE_DIR) / 'locale' / 'es' / 'LC_MESSAGES' / 'django.po'
SPANISH = {'HTTP_ACCEPT_LANGUAGE': 'es'}


def test_spanish_is_offered_and_the_catalogs_are_found():
    assert 'es' in dict(settings.LANGUAGES)
    assert Path(settings.LOCALE_PATHS[0]) == PO.parents[2]
    assert PO.with_suffix('.mo').exists()


def test_default_language_is_english(db, client):
    page = client.get('/').content.decode()

    assert '<html lang="en-us">' in page and 'Sign In' in page and 'Iniciar sesión' not in page


def test_language_follows_the_browser(db, client):
    page = client.get('/', **SPANISH).content.decode()

    assert '<html lang="es">' in page
    assert 'Iniciar sesión' in page and 'Registrarse' in page and '<title>Start Django | Inicio</title>' in page
    assert 'Sign In' not in page


def test_unsupported_browser_language_falls_back_to_english(db, client):
    assert 'Sign In' in client.get('/', HTTP_ACCEPT_LANGUAGE='fr').content.decode()


def test_error_pages_are_translated(db, client):
    response = client.get('/no-such-page/', **SPANISH)

    assert response.status_code == 404
    assert 'Página no encontrada' in response.content.decode()


def test_account_menu_is_translated(db, client, django_user_model):
    client.force_login(django_user_model.objects.create_user(email='ada@example.com', password='secret-pass-1'))
    page = client.get('/accounts/email/', **SPANISH).content.decode()

    assert 'Cambiar contraseña' in page and 'Sesiones' in page and 'Administrar cuenta' in page


def test_allauth_pages_are_translated(db, client):
    assert 'Iniciar sesión' in client.get('/accounts/login/', **SPANISH).content.decode()


def test_admin_user_form_is_translated(admin_client, admin_user):
    page = admin_client.get(f'/admin/users/user/{admin_user.pk}/change/', **SPANISH).content.decode()

    assert 'Información' in page and 'Permisos' in page and 'Fechas importantes' in page


@pytest.mark.skipif(shutil.which('msgfmt') is None, reason='GNU gettext is not installed')
def test_catalog_is_complete_and_compiled(tmp_path):
    compiled = tmp_path / 'django.mo'
    result = subprocess.run(
        ['msgfmt', '--check-format', '--statistics', '-o', str(compiled), str(PO)], capture_output=True, text=True,
    )

    assert result.returncode == 0, result.stderr
    assert not re.search(r'untranslated|fuzzy', result.stderr), result.stderr
    fresh = gettext.GNUTranslations(compiled.open('rb'))._catalog
    committed = gettext.GNUTranslations(PO.with_suffix('.mo').open('rb'))._catalog
    assert fresh == committed, 'django.mo is out of date: run `make compilemessages`'
