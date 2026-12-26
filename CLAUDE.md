# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Git

Never run `git` or `gh` commands. Show Git commands only when the user asks for them, as a full pull request flow. Record each completed task in `docs/changelog.md`. Details are in `.claude/rules/no-git.md`; `.claude/settings.json` also denies these commands.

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
make coverage                        # pytest with a coverage report
uv run pytest tests/test_smoke.py::test_public_pages   # single test (or -k <expr>)
make lint                            # ruff check, max line length 120
make fix                             # ruff check --fix, includes import order

docker compose up                    # web (:8000), worker, db, redis
```

`make` targets that run Django load `.env`; `make test` does not. pytest always uses `conf.settings.test`, which ignores every environment variable but `DATABASE_URL` and `ENV`, so tests use the defaults in `base` (SQLite). Put an app's tests in `apps/<name>/tests/` and project tests in `tests/`.

`make celery` runs `celery_autoreload`, for development only. `make prod-celery` runs a plain worker.

Dependencies live in `pyproject.toml` and `uv.lock`. The Docker environment is at `/home/user/venv`, so rebuild the image after changing them. PostgreSQL must be 15 or newer.

## Configuration

- Settings live in `conf/settings/` (`base`, `local`, `development`, `test`, `production`) and are read from environment variables through `django-environ`. New settings should follow that pattern and be documented in `docs/configuration.md`. `README.md` is the overview and quick start; per-topic guides are in `docs/`.
- The settings file does not read `.env` itself. It is loaded by the `make` targets or by Compose's `env_file`, so a bare `python manage.py` sees only the shell environment and falls back to defaults (`conf.settings.production`, `DEBUG` off), and production refuses to start without `SECRET_KEY`, `ALLOWED_HOSTS` and `DATABASE_URL`.
- Compose loads `.env`, and its `environment` block overrides the database, cache and Celery variables to use the `db` and `redis` services.
- Each behaviour has its own variable, read in `base`. `DJANGO_SETTINGS_MODULE` only picks defaults (a module uses `os.environ.setdefault` before importing) and what differs in code, such as production's required variables. `ENV` is only a label.
- pytest is configured in `pyproject.toml`; Ruff in `pyproject.toml`.
- Email is configured with `MAILERS`. Do not add `EMAIL_*` settings; Django 6.1 deprecates them and rejects them alongside `MAILERS`.

## Architecture

- `conf/` is the project package (settings, URLs, WSGI, Celery, admin site). Local apps live under `apps/` and are referenced as `apps.<name>`.
- **Admin**: `INSTALLED_APPS` uses `conf.apps.CustomAdminConfig` in place of `django.contrib.admin`, which swaps in `conf.admin.CustomAdminSite`. With `ADMIN_LOGIN_USING_ALLAUTH`, `conf/urls.py` wraps the admin login in allauth's `secure_admin_login`.
- **Users**: `apps.users.User` is a custom user model with no username; email is the `USERNAME_FIELD`. `apps.users.Group` is a proxy of Django's `Group` so it appears under the users app in admin.
- **Roles**: default groups are defined in `apps/users/roles.py` and created by `create_roles`, which `make migrate` runs. In the user admin, only superusers change staff accounts, groups and permissions.
- **Auth**: every authentication flow goes through django-allauth (`account` and `usersessions`) mounted at `/accounts/`. The account pages, emails and messages come from allauth itself. Copy a file into `templates/` only to change it, and compare that copy with allauth when upgrading.
- **Templates**: pages use AdminLTE 4 (Bootstrap 5, from CDN with integrity hashes); the Django admin keeps its own style. allauth is restyled by overriding it in `templates/`: `base.html` → `allauth/layouts/{entrance,manage}.html` → allauth's own `account/base_*.html` and `usersessions/base_manage.html`. allauth pages render widgets through `{% element %}` tags, so change their appearance in `templates/allauth/elements/` instead of editing each page.
- **HTMX**: htmx 2 from CDN and `django-htmx` (`request.htmx`). `<body>` sends the CSRF token in `hx-headers`. Return fragments with template partials (`template.html#name`); the example is `apps.misc.views.greeting`.
- **Translations**: `LocaleMiddleware` picks English or Spanish from the browser, and the top bar selector overrides it. Mark new text with `{% translate %}` or `gettext_lazy`, add the Spanish to `locale/es/LC_MESSAGES/django.po`, then run `make messages` and `make compilemessages` and commit both `.po` and `.mo` (the image has no gettext). `500.html` is deliberately plain English HTML.
- **Celery**: the app is defined in `conf/celery.py` and reads `CELERY_*` settings; tasks go in `<app>/tasks.py` with `@shared_task`. Tasks are acknowledged late, so each must be safe to run twice. `conf/__init__.py` imports the app so that `.delay()` in the web process uses these settings. Scheduled tasks go in `CELERY_BEAT_SCHEDULE`; only one Beat process may run.

## Docker notes

- `docker-compose.yml` is for development: `web` runs `make migrate runserver`, `worker` runs `make celery`.
- `docker-compose.prod.yml` stands alone, reads `.env.production` and runs migrations as a one-off `migrate` service. Keep image versions pinned and in step in both files.
- The `Dockerfile` default stage, `production`, has no `make`, uv or development dependencies and runs Gunicorn. Compose builds the `dev` stage.
