import importlib.util
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FILES = [
    'pyproject.toml', 'docker-compose.yml', 'README.md', 'conf/admin.py',
    'templates/base.html', 'templates/index.html',
]

spec = importlib.util.spec_from_file_location('rename_project', ROOT / 'scripts' / 'rename_project.py')
rename_project = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rename_project)


@pytest.fixture
def project(tmp_path):
    for name in FILES:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / name, tmp_path / name)
    return tmp_path


def read(project, name):
    return (project / name).read_text(encoding='utf-8')


def test_make_slug():
    assert rename_project.make_slug('My Shop & Co.') == 'my-shop-co'


def test_rename_updates_every_place(project):
    changed, missing = rename_project.rename(project, 'My Shop', 'my-shop')
    assert sorted(changed) == sorted(FILES)
    assert missing == []
    assert 'name = "my-shop"' in read(project, 'pyproject.toml')
    assert 'description = "My Shop"' in read(project, 'pyproject.toml')
    compose = read(project, 'docker-compose.yml')
    assert 'image: my-shop-web' in compose and 'image: my-shop-worker' in compose
    assert 'image: redis' in compose
    assert '<a class="navbar-brand" href="/">My Shop</a>' in read(project, 'templates/base.html')
    index = read(project, 'templates/index.html')
    assert '{% block head_title %}My Shop | Home Page{% endblock head_title %}' in index
    assert '<h1>My Shop</h1>' in index and '<p>Welcome to My Shop.</p>' in index
    assert 'site_header = "My Shop admin"' in read(project, 'conf/admin.py')
    assert read(project, 'README.md').startswith('# My Shop\n')


def test_rename_can_be_repeated(project):
    rename_project.rename(project, 'My Shop', 'my-shop')
    changed, missing = rename_project.rename(project, 'Other', 'other')
    assert 'name = "other"' in read(project, 'pyproject.toml')
    assert '<h1>Other</h1>' in read(project, 'templates/index.html')
    assert missing == []
    assert rename_project.rename(project, 'Other', 'other')[0] == []


def test_special_characters_are_escaped(project):
    rename_project.rename(project, 'Tom & "Jerry" \\ Co', 'tom-jerry')
    assert '<h1>Tom &amp; "Jerry" \\ Co</h1>' in read(project, 'templates/index.html')
    assert 'description = "Tom & \\"Jerry\\" \\\\ Co"' in read(project, 'pyproject.toml')
    assert 'site_title = "Tom & \\"Jerry\\" \\\\ Co admin"' in read(project, 'conf/admin.py')


def test_dry_run_writes_nothing(project):
    before = {name: read(project, name) for name in FILES}
    changed, _ = rename_project.rename(project, 'My Shop', 'my-shop', dry_run=True)
    assert changed
    assert before == {name: read(project, name) for name in FILES}


@pytest.mark.parametrize('name, slug', [
    ('', 'x'), ('{{ evil }}', 'evil'), ('<b>', 'b'), ('My Shop', 'My_Shop'), ('My Shop', '-shop'),
])
def test_invalid_names_are_rejected(project, name, slug):
    with pytest.raises(ValueError):
        rename_project.rename(project, name, slug)


def test_missing_pyproject_is_an_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        rename_project.rename(tmp_path, 'My Shop', 'my-shop')


def test_optional_files_may_be_missing(project):
    (project / 'conf' / 'admin.py').unlink()
    changed, missing = rename_project.rename(project, 'My Shop', 'my-shop')
    assert 'conf/admin.py' not in changed
    assert 'conf/admin.py' in missing
