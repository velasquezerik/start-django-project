import importlib.util
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FILES = [
    'pyproject.toml', 'docker-compose.yml', 'docker-compose.prod.yml', 'README.md', 'conf/settings/base.py',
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
    assert 'image: redis:' in compose and 'image: postgres:' in compose
    production = read(project, 'docker-compose.prod.yml')
    assert 'name: my-shop-prod\n' in production and '  image: my-shop\n' in production
    assert 'image: redis:' in production and 'image: postgres:' in production
    assert "BRAND_NAME = env('BRAND_NAME', default=\"My Shop\")" in read(project, 'conf/settings/base.py')
    assert read(project, 'README.md').startswith('# My Shop\n')


def test_rename_can_be_repeated(project):
    rename_project.rename(project, 'My Shop', 'my-shop')
    changed, missing = rename_project.rename(project, 'Other', 'other')
    assert 'name = "other"' in read(project, 'pyproject.toml')
    assert 'default="Other")' in read(project, 'conf/settings/base.py')
    assert missing == []
    assert rename_project.rename(project, 'Other', 'other')[0] == []


def test_special_characters_are_escaped(project):
    rename_project.rename(project, 'Tom & "Jerry" \\ Co', 'tom-jerry')
    assert 'description = "Tom & \\"Jerry\\" \\\\ Co"' in read(project, 'pyproject.toml')
    assert 'default="Tom & \\"Jerry\\" \\\\ Co")' in read(project, 'conf/settings/base.py')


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
    (project / 'docker-compose.yml').unlink()
    changed, missing = rename_project.rename(project, 'My Shop', 'my-shop')
    assert 'docker-compose.yml' not in changed
    assert 'docker-compose.yml' in missing
