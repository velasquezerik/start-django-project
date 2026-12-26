# Changelog

## Pending

## 2026-12-26 · feat/twelve-factor-config

- Acknowledge Celery tasks only when they finish, so that interrupted ones run again: a stopped production worker gives them `CELERY_WORKER_SOFT_SHUTDOWN_TIMEOUT` (default 20 seconds) and returns the rest to the queue, and a task whose process is killed is retried up to its limit. **Every task must now be safe to run twice.** Rebuild the images (FAC-7).
- Document `WEB_CONCURRENCY` and `CELERY_WORKER_CONCURRENCY`, which Gunicorn and Celery already read, cover them with tests, and set both to 2 in `.env.production.example`. Add the Celery one to an existing `.env.production`, or the worker starts one process for each CPU (FAC-6).
- Read the web server's port from `PORT`, 8000 by default, in Gunicorn (new `gunicorn.conf.py`), `make runserver` and both Compose files (FAC-5). Rebuild the images.
- Give each behaviour its own variable, with settings modules only changing the defaults: add `ERROR_PAGE_PREVIEWS`, `USE_DJANGO_EXTENSIONS` and `STATIC_MANIFEST`, and read the HTTPS variables with every module, so `local` now honours them if set (FAC-2).

## 2026-12-26 · feat/redis-cache

- Add `ALLAUTH_TRUSTED_PROXY_COUNT`, set to 1 in `.env.production.example`, so that rate limits and the session list use each visitor's address behind a proxy. Add it to an existing `.env.production` (SEC-5).
- Add `CACHE_URL` for Django's cache, set to Redis by both Compose files, so that every process shares allauth's rate limits. Without it the cache stays in the memory of each process (SEC-3).

## 2026-12-26 · feat/storage-backends

- Serve local static files in production with WhiteNoise, compressed and with hashed names. `collectstatic` now writes to `staticfiles/`, run when the production image is built, and `static/` holds source files (STOR-5). Run `uv sync` and rebuild the images.
- Find Google credentials through `GOOGLE_APPLICATION_CREDENTIALS` or the server's identity, and add `GS_IAM_SIGN_BLOB` and `GS_SA_EMAIL` to sign upload links without a key file. `gcpCredential.json` is no longer read unless that variable names it (STOR-4).
- With `s3` or `gcs`, keep static files in a public bucket (`AWS_STATIC_BUCKET_NAME` or `GS_STATIC_BUCKET_NAME`, now required) with unsigned links, and uploads in a separate private one. Google Cloud Storage no longer overwrites an upload with the same name, and `GS_BUCKET_NAME` has no placeholder default (STOR-3).
- Cover local, S3 and Google Cloud Storage selection in `tests/test_settings.py`, without network calls (TEST-6).
- Add Amazon S3 and S3-compatible storage with `STORAGE_BACKEND=s3`, installing `boto3` through `django-storages[s3]`. Uploads with an existing name are renamed, not overwritten (STOR-2). Run `uv sync` and rebuild the images.
- Choose the storage with `STORAGE_BACKEND=local|gcs` in place of `USE_STORAGE`. `USE_STORAGE=on` now stops Django with a message saying what to set, and so does an unknown backend (STOR-1).

## 2026-12-26 · feat/production-setup

- Add a Celery result backend (`CELERY_RESULT_BACKEND`), task time limits, and Celery Beat with a daily task that clears expired sessions and retries if the database is unavailable. Beat is a `beat` service in production and runs inside the `make celery` worker in development (PROD-8). Rebuild the images.
- Configure Sentry in `conf/sentry.py`: release, error and trace sample rates, and Celery. Personal data is no longer sent unless `SENTRY_SEND_PII=on`, and password reset and confirmation keys are always removed from URLs (PROD-6).
- Log to the console only, and write `logs/django.log` only with `LOG_TO_FILE=on`, creating the folder if it is missing. Library warnings are now formatted like other logs (PROD-5).
- Add PostgreSQL 17 and health checks to the development Compose file, pin the Postgres and Redis images, and remove `.env.docker` and its example. Add `docker-compose.prod.yml` and `.env.production.example`, with migrations as a one-off step, whose names `make rename` changes too (PROD-2, FAC-4). The development database starts empty.
- Make the tests ignore a `CELERY_BROKER_URL` set in the environment.
- Add health checks: `/health/` for liveness and `/health/ready/`, which also queries the database, answered before the HTTPS redirect and `ALLOWED_HOSTS` check (PROD-4).
- Remove `nginx/default.conf`, which Compose did not run and whose paths did not match the image, and its mentions in the docs (PROD-3).
- Make the `Dockerfile` multi-stage, with a pinned `python:3.14.11-slim-trixie` base. The default image is for production: Gunicorn, with no development dependencies, compilers, `git` or SAML libraries, and `logs/` and `media/` writable by the app. Compose builds the `dev` stage, and CI builds both (PROD-1, FAC-1). Run `docker compose build`.

## 2026-12-26 · feat/profile-and-roles

- Add the default roles "Support" and "User managers", defined in `apps/users/roles.py` and created by the new `create_roles` command, which `make migrate` now runs (FEAT-2).
- In the user admin, let only superusers change staff accounts, staff status, groups and permissions, so that permission to change users no longer allows becoming a superuser.
- Add a profile page at `/accounts/profile/`, where signed-in users edit their first and last name, with links in the user menu and side menu, Spanish text and tests (FEAT-3).

## 2026-12-26 · test/coverage-and-docs

- Add `docs/testing.md`: what each test file covers, how to run the tests locally and in Docker, and how to add one. The test list moves there from the roadmap (TEST-1).
- Add `tests/test_accounts.py`: password reset and change, email change, ending other sessions, wrong password and rate limits (TEST-4).
- Move the error page tests to `tests/test_error_pages.py`, and check that 403 and 500 are served when a request fails, and that `500.html` renders with no context (TEST-7).
- Add `400.html` and `403_csrf.html` in the style of the other error pages, with Spanish text and previews at `/error/400/` and `/error/403-csrf/`.
- Add coverage reporting with `pytest-cov` (`make coverage`), and run the tests in CI on SQLite, with coverage, and on PostgreSQL 17 (TEST-8). Run `uv sync` and rebuild the Docker image.
- Move app tests into `apps/users/tests/` and `apps/misc/tests/`, make the test settings ignore environment variables other than `DATABASE_URL` and `ENV`, hash test passwords with MD5 so the run is much faster, and remove the placeholder test (TEST-9).

## 2026-12-26 · chore/ruff-dependabot

- Replace flake8 and isort with Ruff, configured in `pyproject.toml` (`setup.cfg` is removed), with `make fix` instead of `make isort`. Add pre-commit hooks (`make hooks`), run them in CI, and set the `.editorconfig` line length to 120 (DX-2). Run `uv sync`.
- Add monthly Dependabot updates for uv, GitHub Actions, Docker, Docker Compose and pre-commit, and make uv's image a build stage so it is updated too (DX-3).

## 2026-12-26 · feat/htmx-and-ui

- Add a light, dark or automatic theme selector, using AdminLTE's color mode (UI-11).
- Add an English and Spanish selector posting to `set_language`, with the choice kept for a year (UI-12).
- Show messages as toasts, and add a confirmation dialog used with `data-confirm` or `hx-confirm` (UI-14).
- Add a user menu to the top bar, replacing the account and sign-out buttons, and an Administration section to the side menu for staff, with entries shown by permission (UI-13). The profile link waits for FEAT-3.
- Remove the navbar and sidebar links to social accounts and two-factor authentication, which are not installed, and their Spanish strings. SEC-4 and FEAT-1 add the links back (UI-3).
- Add HTMX 2.0.11, from jsDelivr with an integrity hash, and `django-htmx`: `<body>` sends the CSRF token with htmx requests, and the home page has one example that posts a form and swaps in a template partial (UI-1, UI-2). Run `uv sync` and rebuild the Docker image for the new dependency.

## 2026-12-24 · feat/brand-settings

- Add `BRAND_NAME`, `BRAND_LOGO`, `BRAND_FAVICON` and `BRAND_COLOR`, so each project can set its brand in one place. The default name is now "Start Django" everywhere, including the admin, and `make rename` changes it in `conf/settings/base.py` (UI-10).

## 2026-12-24 · feat/adminlte-ui

- Restyle the pages with AdminLTE 4.10.5, loaded from jsDelivr with integrity hashes: an app shell with a top bar and sidebar, a centered card for the sign-in pages, AdminLTE's color mode and a matching `500.html`. The account menu moves into the sidebar, and `make rename` now edits `templates/partials/brand.html` (UI-9).

## 2026-12-24 · docs/roadmap-visual-style

- Add UI-9 to the roadmap: improve the visual style using AdminLTE 4.10.5 as the base for all HTML.
- Add UI-10 to UI-14 to the roadmap: configurable brand, theme and language selectors, user and side menus, and toasts with a confirmation dialog.

## 2026-12-21 · feat/templates-ui

- Make the account menu stack above the page on small screens, and add a dark mode that follows the system (`data-bs-theme` set from `prefers-color-scheme`), replacing `bg-white` with `bg-body` (UI-7).
- Add `LocaleMiddleware` and `LOCALE_PATHS`, mark the text of the templates and the admin fieldsets for translation, add the Spanish catalog (`locale/es`, `.po` and `.mo`), the `make messages` and `make compilemessages` targets, and tests (UI-8). The home page text no longer includes the project name, so `make rename` edits only the title and heading.
- Move the navigation bar and the messages loop into `templates/partials/navbar.html` and `templates/partials/messages.html`, replacing three copies of the loop (UI-5). `make rename` now edits the brand in the navbar partial.
- Rewrite the error pages: `error.html` shows the code, a title, an explanation and a link home for 403, 404 and 429, which are one-line wrappers; `500.html` is standalone HTML that does not extend `base.html`; remove `error_base.html` (UI-6).
- Delete the 77 files in `templates/account/` and `templates/usersessions/` that were byte-for-byte copies of allauth's own (38 of them HTML), so `templates/` holds only real customizations and allauth upgrades apply on their own (UI-4).

## 2026-12-21 · fix/require-database-url

- Make the `production` and `development` settings require `DATABASE_URL`, so they no longer fall back to a SQLite file inside the container, with tests and documentation (FAC-10).
- Re-check the twelve-factor audit in `docs/roadmap.md` against the code: add `FAC-10` (production requires `DATABASE_URL`), note the logging start-up failure under `PROD-5` and unpinned images under `PROD-1` and `PROD-2`, and update the status of factors IV, V, VI, X and XI.

## 2026-12-21 · feat/rename-project

- Add `scripts/rename_project.py` and `make rename NAME="..."` to rename a project started from the template, with tests and documentation (DX-6).

## 2026-12-21 · chore/ci-and-cleanup

- Add GitHub Actions CI (`.github/workflows/ci.yml`): flake8 and isort, pytest, migration check and Docker build (DX-1).
- Remove the unused `django-imagekit`, `django-webpack-loader`, `pillow` and `django-debug-toolbar` dependencies (DX-4).
- Remove the obsolete `default_app_config`, the empty `models.py`, `views.py` and `admin.py` of `apps.misc`, and fix the help text of `test_celery` and a typo in `task_dummy` (DX-5).
