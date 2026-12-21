# Changelog

## Pending

## 2026-12-21 · fix/require-database-url

- Make the `production` and `development` settings require `DATABASE_URL`, so they no longer fall back to a SQLite file inside the container, with tests and documentation (FAC-10).
- Re-check the twelve-factor audit in `docs/roadmap.md` against the code: add `FAC-10` (production requires `DATABASE_URL`), note the logging start-up failure under `PROD-5` and unpinned images under `PROD-1` and `PROD-2`, and update the status of factors IV, V, VI, X and XI.

## 2026-12-21 · feat/rename-project

- Add `scripts/rename_project.py` and `make rename NAME="..."` to rename a project started from the template, with tests and documentation (DX-6).

## 2026-12-21 · chore/ci-and-cleanup

- Add GitHub Actions CI (`.github/workflows/ci.yml`): flake8 and isort, pytest, migration check and Docker build (DX-1).
- Remove the unused `django-imagekit`, `django-webpack-loader`, `pillow` and `django-debug-toolbar` dependencies (DX-4).
- Remove the obsolete `default_app_config`, the empty `models.py`, `views.py` and `admin.py` of `apps.misc`, and fix the help text of `test_celery` and a typo in `task_dummy` (DX-5).
