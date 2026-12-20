# Roadmap

Improvements to work on gradually. Each item has an ID, so it can become a task or an issue.

**Priority:** P1 is a bug or security risk, P2 is part of the template's intended scope, P3 is nice to have.

The findings come from reading the code (December 2026). The tests were not run while writing this.

## Suggested order

1. Fix the bugs (`BUG`).
2. Add CI and fill the test gaps (`TEST`), so later changes are checked.
3. Split the settings (`CONF`).
4. Storage, security and production (`STOR`, `SEC`, `PROD`).
5. Templates and HTMX (`UI`).
6. Features and housekeeping (`FEAT`, `DX`, `LIC`).

## Bugs

- [ ] **BUG-1 (P1)** The user admin has no `groups` or `user_permissions` fields, so roles cannot be assigned from a user's page. Add them in `apps/users/admin.py`.
- [ ] **BUG-2 (P1)** The user admin has no `email` field when editing a user.
- [ ] **BUG-3 (P2)** `templates/allauth/elements/field.html` never sets `checked` on checkboxes and radios, and shows no errors for them or for text areas. It also has no `select` case.
- [ ] **BUG-4 (P2)** `User.email` allows `NULL` although it is the login field. Make it required, with a migration, and make uniqueness case-insensitive.
- [ ] **BUG-5 (P2)** `create_superuser` checks `is_superuser` but not `is_staff`.
- [ ] **BUG-6 (P3)** `get_full_name` returns only the first name, and can return `None`.
- [ ] **BUG-7 (P3)** `429.html` has the title "Error 404".
- [ ] **BUG-8 (P3)** `<html lang="{{ LANGUAGE }}">` in `base.html` is empty, because `LANGUAGE` is never defined. `data-bs-theme="auto"` is not a Bootstrap value.
- [ ] **BUG-9 (P3)** `base.html` links to `img/favicon.png`, which does not exist.

## Tests

### What exists

| Test | Checks |
| --- | --- |
| `test_public_pages` | Home, sign in, sign up and password reset respond |
| `test_signup_verify_and_login` | Sign up, confirm the email, sign in |
| `test_authenticated_pages` | Account and admin pages respond for a superuser |
| `test_admin_login_goes_through_allauth` | Admin login redirects to allauth |
| `test_celery_uses_django_settings` | Celery reads Django's settings and the sample task runs |
| `apps/misc/tests.py` | Placeholder that tests nothing about the project |

Run them with `make test`. See [Development](development.md#tests) for running a single test.

### What to add

- [ ] **TEST-1 (P2)** Document the tests in `docs/testing.md`: what each covers, how to run them locally and in Docker, and how to add one.
- [ ] **TEST-2 (P2)** User model and manager: create user, create superuser, missing email, duplicate email.
- [ ] **TEST-3 (P2)** Admin: create and edit a user, assign groups and permissions.
- [ ] **TEST-4 (P2)** Accounts: password reset from start to end, password change, email change, ending other sessions, wrong password, rate limiting.
- [ ] **TEST-5 (P2)** Configuration: each environment loads, and production refuses to start without its required variables.
- [ ] **TEST-6 (P2)** Storage: local, S3 and Google Cloud Storage are selected correctly, without network calls.
- [ ] **TEST-7 (P3)** Error pages, including `500.html` rendered with no context.
- [ ] **TEST-8 (P3)** Coverage reporting with `pytest-cov`, and tests against PostgreSQL as well as SQLite.
- [ ] **TEST-9 (P3)** Organize tests per app, give them their own test settings and remove the placeholder.

## Settings and environment variables

- [ ] **CONF-1 (P2)** Split `conf/settings.py` into `conf/settings/base.py`, `local.py`, `development.py`, `test.py` and `production.py`, selected with `DJANGO_SETTINGS_MODULE`. Decide what `local` (your machine) and `development` (a shared server) mean, and what replaces `ENV` and `qa`. Update `manage.py`, `wsgi.py`, `celery.py`, pytest and Compose.
- [ ] **CONF-2 (P1)** In production, require `SECRET_KEY` and `ALLOWED_HOSTS`. Today a built-in secret key is used if none is set.
- [ ] **CONF-3 (P2)** Add `.env.example` and `.env.docker.example` (Git already allows the first; the second needs an exception in `.gitignore`).
- [ ] **CONF-4 (P2)** Remove outdated variables from your local `.env`, such as `USE_L10N`, `SITE_ID`, `ACCOUNT_AUTHENTICATION_METHOD` and `ACCOUNT_USERNAME_REQUIRED`. The settings do not read them.
- [ ] **CONF-5 (P2)** Add email server variables (host, port, user, password, TLS) under `MAILERS`.
- [ ] **CONF-6 (P3)** Replace `assert ENV in [...]` with a real error, and remove variables that rarely change (`ROOT_URLCONF`, `WSGI_APPLICATION`, `DEFAULT_AUTO_FIELD`).
- [ ] **CONF-7 (P3)** Remove the unused `BROKER_URL` and `DJANGO_WEB_HOST` from `docker-compose.yml`.

## Static and media files

- [ ] **STOR-1 (P2)** Choose the storage with one variable, such as `STORAGE_BACKEND=local|s3|gcs`, in place of `USE_STORAGE`.
- [ ] **STOR-2 (P2)** Add S3 support.
- [ ] **STOR-3 (P1)** Keep static and media apart (separate buckets or prefixes), with public static files and private uploads. Today both go to the same place.
- [ ] **STOR-4 (P2)** Read Google credentials from the environment or the platform identity, not only from `gcpCredential.json` in the current folder.
- [ ] **STOR-5 (P2)** Serve local static files in production with WhiteNoise or nginx. Collect them into `staticfiles/`, and use `static/` for source files.
- [ ] **STOR-6 (P3)** Check each backend by hand with a real bucket, and document the setup and permissions.

## Security

- [ ] **SEC-1 (P1)** Add production settings for HTTPS redirect, secure cookies, HSTS and the proxy SSL header. Check with `manage.py check --deploy`.
- [ ] **SEC-2 (P1)** Turn `ACCOUNT_LOGOUT_ON_GET` off by default, so another site cannot sign users out with a link.
- [ ] **SEC-3 (P2)** Use Redis as the Django cache. allauth's rate limits rely on the cache, which is currently separate in each process.
- [ ] **SEC-4 (P3)** Offer two-factor authentication (`allauth.mfa`), at least for staff.

## Production and Docker

- [ ] **PROD-1 (P2)** Multi-stage `Dockerfile` without development dependencies or build tools, running Gunicorn.
- [ ] **PROD-2 (P2)** Separate Compose files for development and production, with PostgreSQL, health checks and pinned image versions.
- [ ] **PROD-3 (P2)** Use `nginx/default.conf` with correct paths, or remove it and its README mention.
- [ ] **PROD-4 (P2)** Add a health check endpoint.
- [ ] **PROD-5 (P2)** Log to the console in production, and make file logging optional.
- [ ] **PROD-6 (P2)** Sentry: configure release, sample rate and personal data, and include Celery.
- [ ] **PROD-7 (P1)** Replace `celery_autoreload`, which kills every `bin/celery` process on the machine. Give production a plain worker command.
- [ ] **PROD-8 (P3)** Celery: result backend, time limits, retries and scheduled tasks with Celery Beat.

## Templates and HTMX

- [ ] **UI-1 (P2)** Add HTMX (`django-htmx`), send the CSRF token with its requests and include one working example.
- [ ] **UI-2 (P2)** Serve Bootstrap and HTMX as pinned local files, or keep a CDN with integrity hashes. Update Bootstrap.
- [ ] **UI-3 (P2)** Remove links to features that are not installed (social accounts, two-factor, passkeys), unless SEC-4 or FEAT-1 adds them.
- [ ] **UI-4 (P2)** Delete overrides in `templates/account/` that are identical to allauth's, so upgrades apply on their own.
- [ ] **UI-5 (P2)** Move messages and the navigation bar into partials; `messages` is repeated in three templates.
- [ ] **UI-6 (P3)** Give the error pages useful text and a link home, and keep `500.html` independent of `base.html`.
- [ ] **UI-7 (P3)** Make the account side menu work on small screens, and add a dark mode or drop the theme attribute.
- [ ] **UI-8 (P3)** Finish translations: add `LocaleMiddleware`, mark all text and create the Spanish files, or remove the language list.

## Features

- [ ] **FEAT-1 (P3)** Optional social login.
- [ ] **FEAT-2 (P2)** Default roles (groups and permissions), created by a data migration or command.
- [ ] **FEAT-3 (P3)** User profile page.

## Developer experience and maintenance

- [ ] **DX-1 (P2)** GitHub Actions: lint, tests, migration check and Docker build.
- [ ] **DX-2 (P3)** Replace flake8 and isort with Ruff, add pre-commit and make `.editorconfig` use the same line length (it says 79, flake8 says 120).
- [ ] **DX-3 (P2)** Automatic dependency updates with Dependabot or Renovate.
- [ ] **DX-4 (P3)** Remove unused packages (`django-imagekit`, `pillow`, `django-webpack-loader`) and configure or remove `django-debug-toolbar`.
- [ ] **DX-5 (P3)** Remove the obsolete `default_app_config` and leftover boilerplate, such as the wrong help text in `test_celery`.
- [ ] **DX-6 (P3)** A command that renames a new project (brand, package name, image names).

## License

`LICENSE` is the standard MIT text, "Copyright (c) 2024 Erik".

- [ ] **LIC-1 (P3)** Update the copyright line with your full name and years, such as `2024-2026`. Leave the rest of the text as it is, so it is still recognized as MIT.
- [ ] **LIC-2 (P3)** Decide what new projects should do with it. A copy of the template keeps this file, so private projects should replace it. Add that step to the README.
