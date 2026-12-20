# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Git rule

Never run Git commands in this repository, including read-only ones such as `git status` or `git diff`. When Git work is needed (branching, committing, pushing, pull requests, merging), give the owner the exact commands; only the owner runs them. This also covers `gh` commands and skills that would run Git.

## What this is

A starter template for Django 6.1 projects (Python 3.14) with Celery, Redis and django-allauth, run with Docker Compose or uv. Changes here are inherited by projects cloned from it, so keep it generic.

### Goal

This repository is meant to be the foundation for all of the owner's Django web projects, and to be easy to set up and maintain. The intended scope (a target, not all implemented yet):

- User management, administration and roles
- PostgreSQL, plus Redis for caching
- Static files served locally, from S3 or from Google Cloud Storage
- Separate development and production environments
- Celery tasks, Sentry error tracking and logging
- Basic HTML and HTMX templates

## Commands

```bash
uv sync                              # install dependencies into .venv
make runserver                       # also: migrate, makemigrations, celery, prod-celery, test-celery, shell
make test                            # pytest
uv run pytest tests/test_smoke.py::test_public_pages   # single test (or -k <expr>)
make lint                            # flake8, max line length 120
make isort

docker compose up                    # web (:8000), worker, redis
```

`make` targets that run Django load `.env`; `make test` does not, so tests use the settings defaults (SQLite). pytest always uses `conf.settings.test`.

`make celery` runs `celery_autoreload`, for development only. `make prod-celery` runs a plain worker.

Dependencies live in `pyproject.toml` and `uv.lock`. The Docker environment is at `/home/user/venv`, so rebuild the image after changing them. PostgreSQL must be 15 or newer.

## Configuration

- Settings live in `conf/settings/` (`base`, `local`, `development`, `test`, `production`) and are read from environment variables through `django-environ`. New settings should follow that pattern and be documented in `docs/configuration.md`. `README.md` is the overview and quick start; per-topic guides are in `docs/`.
- The settings file does not read `.env` itself. It is loaded by the `make` targets or by Compose's `env_file`, so a bare `python manage.py` sees only the shell environment and falls back to defaults (`conf.settings.production`, `DEBUG` off, SQLite), and production refuses to start without `SECRET_KEY` and `ALLOWED_HOSTS`.
- Docker loads `.env` and then `.env.docker`, which overrides `DATABASE_URL` to reach PostgreSQL on the host machine. There is no database service in Compose.
- `DJANGO_SETTINGS_MODULE` selects the behaviour; `local` and `development` add `django_extensions` and the `/error/<code>/` preview routes. `ENV` is only a label.
- pytest is configured in `pyproject.toml`; flake8 and isort in `setup.cfg`.
- Email is configured with `MAILERS`. Do not add `EMAIL_*` settings; Django 6.1 deprecates them and rejects them alongside `MAILERS`.

## Architecture

- `conf/` is the project package (settings, URLs, WSGI, Celery, admin site). Local apps live under `apps/` and are referenced as `apps.<name>`.
- **Admin**: `INSTALLED_APPS` uses `conf.apps.CustomAdminConfig` in place of `django.contrib.admin`, which swaps in `conf.admin.CustomAdminSite`. With `ADMIN_LOGIN_USING_ALLAUTH`, `conf/urls.py` wraps the admin login in allauth's `secure_admin_login`.
- **Users**: `apps.users.User` is a custom user model with no username; email is the `USERNAME_FIELD`. `apps.users.Group` is a proxy of Django's `Group` so it appears under the users app in admin.
- **Auth**: every authentication flow goes through django-allauth (`account` and `usersessions`) mounted at `/accounts/`. Some files under `templates/account/` are unmodified copies of allauth's templates and need refreshing when allauth is upgraded.
- **Templates**: allauth is restyled with Bootstrap 5 (from CDN) by overriding it in `templates/`: `base.html` → `allauth/layouts/{entrance,manage}.html` → `account/base_*.html` and `usersessions/base_manage.html`. allauth pages render widgets through `{% element %}` tags, so change their appearance in `templates/allauth/elements/` instead of editing each page.
- **Celery**: the app is defined in `conf/celery.py` and reads `CELERY_*` settings; tasks go in `<app>/tasks.py` with `@shared_task`. `conf/__init__.py` imports the app so that `.delay()` in the web process uses these settings.

## Docker notes

- `web` runs `make migrate runserver`; `worker` runs `make celery`.
- `nginx/default.conf` is not used by `docker-compose.yml` (despite the README listing an nginx service), and its `/code/static` path does not match the image's `/home/user/app`.
