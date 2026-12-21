# Changelog

## Pending

## 2026-12-21 · feat/rename-project

- Add `scripts/rename_project.py` and `make rename NAME="..."` to rename a project started from the template, with tests and documentation (DX-6).

## 2026-12-21 · chore/ci-and-cleanup

- Add GitHub Actions CI (`.github/workflows/ci.yml`): flake8 and isort, pytest, migration check and Docker build (DX-1).
- Remove the unused `django-imagekit`, `django-webpack-loader`, `pillow` and `django-debug-toolbar` dependencies (DX-4).
- Remove the obsolete `default_app_config`, the empty `models.py`, `views.py` and `admin.py` of `apps.misc`, and fix the help text of `test_celery` and a typo in `task_dummy` (DX-5).
