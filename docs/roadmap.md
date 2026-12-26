# Roadmap

Improvements to work on gradually. Each item has an ID, so it can become a task or an issue.

**Priority:** P1 is a bug or security risk, P2 is part of the template's intended scope, P3 is nice to have.

The findings come from reading the code (December 2026). The twelve-factor audit was checked again against the code on 2026-12-21, running the settings to confirm each claim.

## Suggested order

1. Fix the bugs (`BUG`) and the P1 gaps such as `FAC-10`.
2. Add CI and fill the test gaps (`TEST`), so later changes are checked.
3. Split the settings (`CONF`).
4. Storage, security, production and twelve-factor gaps (`STOR`, `SEC`, `PROD`, `FAC`).
5. Templates and HTMX (`UI`).
6. Features and housekeeping (`FEAT`, `DX`, `LIC`).

## Bugs

- [x] **BUG-1 (P1)** The user admin has no `groups` or `user_permissions` fields, so roles cannot be assigned from a user's page. Add them in `apps/users/admin.py`.
- [x] **BUG-2 (P1)** The user admin has no `email` field when editing a user.
- [x] **BUG-3 (P2)** `templates/allauth/elements/field.html` never sets `checked` on checkboxes and radios, and shows no errors for them or for text areas. It also has no `select` case, and `fields.html` draws text areas as inputs and only one button of a radio group.
- [x] **BUG-4 (P2)** `User.email` allows `NULL` although it is the login field. Make it required, with a migration, and make uniqueness case-insensitive.
- [x] **BUG-5 (P2)** `create_superuser` checks `is_superuser` but not `is_staff`.
- [x] **BUG-6 (P3)** `get_full_name` returns only the first name, and can return `None`.
- [x] **BUG-7 (P3)** `429.html` has the title "Error 404".
- [x] **BUG-8 (P3)** `<html lang="{{ LANGUAGE }}">` in `base.html` is empty, because `LANGUAGE` is never defined. `data-bs-theme="auto"` is not a Bootstrap value.
- [x] **BUG-9 (P3)** `base.html` links to `img/favicon.png`, which does not exist.
- [x] **BUG-10 (P1)** With the SMTP backend, any page that sends email failed with `InvalidMailer`, because no host was set.
- [x] **BUG-11 (P1)** After a failed sign-in, ticking "Remember Me" was ignored, because the checkbox was redrawn with `value="False"`.
- [x] **BUG-12 (P1)** After a failed sign-in, the typed password was written back into the page.

## Tests

### What exists

| Test | Checks |
| --- | --- |
| `test_public_pages` | Home, sign in, sign up and password reset respond |
| `test_signup_verify_and_login` | Sign up, confirm the email, sign in |
| `test_authenticated_pages` | Account and admin pages respond for a superuser |
| `test_admin_login_goes_through_allauth` | Admin login redirects to allauth |
| `test_celery_uses_django_settings` | Celery reads Django's settings and the sample task runs |
| `tests/test_admin.py` | Creating and editing users in the admin, roles and email changes |
| `tests/test_settings.py` | Each settings module loads; email, debugging extras, required variables and HTTPS defaults |
| `tests/test_celery_autoreload.py` | Reloading stops only the worker it started |
| `test_logout_needs_a_post` | Following a link does not sign the user out |
| `tests/test_forms.py` | Each kind of form field keeps its state, shows its errors and never repeats a password |
| `tests/test_pages.py` | Page titles, the language attribute, the favicon and user names |
| `tests/test_users.py` | Creating users and superusers, and required, case-insensitive emails |
| `tests/test_email.py` | Development emails keep links unbroken |
| `apps/misc/tests.py` | Placeholder that tests nothing about the project |

Run them with `make test`. See [Development](development.md#tests) for running a single test.

### What to add

- [ ] **TEST-1 (P2)** Document the tests in `docs/testing.md`: what each covers, how to run them locally and in Docker, and how to add one.
- [x] **TEST-2 (P2)** User model and manager: create user, create superuser, missing email, duplicate email.
- [x] **TEST-3 (P2)** Admin: create and edit a user, assign groups and permissions.
- [ ] **TEST-4 (P2)** Accounts: password reset from start to end, password change, email change, ending other sessions, wrong password, rate limiting.
- [x] **TEST-5 (P2)** Configuration: each environment loads, and production refuses to start without its required variables.
- [ ] **TEST-6 (P2)** Storage: local, S3 and Google Cloud Storage are selected correctly, without network calls.
- [ ] **TEST-7 (P3)** Error pages, including `500.html` rendered with no context.
- [ ] **TEST-8 (P3)** Coverage reporting with `pytest-cov`, and tests against PostgreSQL as well as SQLite.
- [ ] **TEST-9 (P3)** Organize tests per app, give them their own test settings and remove the placeholder.

## Settings and environment variables

- [x] **CONF-1 (P2)** Split `conf/settings.py` into `conf/settings/base.py`, `local.py`, `development.py`, `test.py` and `production.py`, selected with `DJANGO_SETTINGS_MODULE`. `local` is your machine and `development` a shared server; `ENV` is now only a label.
- [x] **CONF-2 (P1)** In production, require `SECRET_KEY` and `ALLOWED_HOSTS`. Today a built-in secret key is used if none is set.
- [x] **CONF-3 (P2)** Add `.env.example` and `.env.docker.example` (Git already allows the first; the second needs an exception in `.gitignore`).
- [x] **CONF-4 (P2)** Remove outdated variables from your local `.env`, such as `USE_L10N`, `SITE_ID`, `ACCOUNT_AUTHENTICATION_METHOD` and `ACCOUNT_USERNAME_REQUIRED`. The settings do not read them.
- [x] **CONF-5 (P2)** Add email server variables (host, port, user, password, TLS) under `MAILERS`.
- [x] **CONF-6 (P3)** Replace `assert ENV in [...]` with a real error, and remove variables that rarely change (`ROOT_URLCONF`, `WSGI_APPLICATION`, `DEFAULT_AUTO_FIELD`).
- [x] **CONF-7 (P3)** Remove the unused `BROKER_URL` and `DJANGO_WEB_HOST` from `docker-compose.yml`.

## Static and media files

- [ ] **STOR-1 (P2)** Choose the storage with one variable, such as `STORAGE_BACKEND=local|s3|gcs`, in place of `USE_STORAGE`.
- [ ] **STOR-2 (P2)** Add S3 support.
- [ ] **STOR-3 (P1)** Keep static and media apart (separate buckets or prefixes), with public static files and private uploads. Today both go to the same place.
- [ ] **STOR-4 (P2)** Read Google credentials from the environment or the platform identity, not only from `gcpCredential.json` in the current folder.
- [ ] **STOR-5 (P2)** Serve local static files in production with WhiteNoise or nginx. Collect them into `staticfiles/`, and use `static/` for source files.
- [ ] **STOR-6 (P3)** Check each backend by hand with a real bucket, and document the setup and permissions.

## Security

- [x] **SEC-1 (P1)** Add production settings for HTTPS redirect, secure cookies, HSTS and the proxy SSL header. Check with `manage.py check --deploy`.
- [x] **SEC-2 (P1)** Turn `ACCOUNT_LOGOUT_ON_GET` off by default, so another site cannot sign users out with a link.
- [ ] **SEC-3 (P2)** Use Redis as the Django cache. allauth's rate limits rely on the cache, which is currently separate in each process.
- [ ] **SEC-4 (P3)** Offer two-factor authentication (`allauth.mfa`), at least for staff. Add its link to `templates/partials/sidebar.html`.

## Production and Docker

- [ ] **PROD-1 (P2)** Multi-stage `Dockerfile` without development dependencies or build tools, running Gunicorn. Pin the base image (`python:3.14` floats).
- [ ] **PROD-2 (P2)** Separate Compose files for development and production, with PostgreSQL, health checks and pinned image versions (`redis` has no tag today).
- [ ] **PROD-3 (P2)** Use `nginx/default.conf` with correct paths, or remove it and its README mention.
- [ ] **PROD-4 (P2)** Add a health check endpoint.
- [ ] **PROD-5 (P2)** Log to the console in production, and make file logging optional. Today a missing `logs/` folder (or an unwritable `LOGS_ROOT`) stops Django from starting: "Unable to configure handler 'file'".
- [ ] **PROD-6 (P2)** Sentry: configure release, sample rate and personal data, and include Celery.
- [x] **PROD-7 (P1)** Replace `celery_autoreload`, which kills every `bin/celery` process on the machine. Give production a plain worker command.
- [ ] **PROD-8 (P3)** Celery: result backend, time limits, retries and scheduled tasks with Celery Beat.

## Templates and HTMX

- [x] **UI-1 (P2)** Add HTMX (`django-htmx`), send the CSRF token with its requests and include one working example.
- [x] **UI-2 (P2)** Serve Bootstrap and HTMX as pinned local files, or keep a CDN with integrity hashes. Update Bootstrap. Bootstrap is done with UI-9 (5.3.9, hashes) and HTMX with UI-1 (2.0.11, hashes).
- [x] **UI-3 (P2)** Remove links to features that are not installed (social accounts, two-factor, passkeys), unless SEC-4 or FEAT-1 adds them.
- [x] **UI-4 (P2)** Delete overrides in `templates/account/` that are identical to allauth's, so upgrades apply on their own. 77 files (38 HTML) were removed, leaving 27 files in `templates/`.
- [x] **UI-5 (P2)** Move messages and the navigation bar into partials; `messages` is repeated in three templates.
- [x] **UI-6 (P3)** Give the error pages useful text and a link home, and keep `500.html` independent of `base.html`.
- [x] **UI-7 (P3)** Make the account side menu work on small screens, and add a dark mode or drop the theme attribute. Dark mode follows the system; the selector came with UI-11.
- [x] **UI-8 (P3)** Finish translations: add `LocaleMiddleware`, mark all text and create the Spanish files, or remove the language list. The language selector came with UI-12.
- [x] **UI-9 (P2)** Improve the visual style, using [AdminLTE](https://adminlte.io) 4.10.5 (MIT, built on Bootstrap 5) as the initial base for all HTML: `base.html`, the navigation, the home page, the allauth layouts and elements, and the error pages.
  - The app shell follows its `starter.html` and the sign-in pages its `examples/`.
  - Its files come from jsDelivr, pinned with integrity hashes. Local copies would be unstyled in production until STOR-5.
  - The Django admin keeps its own style. OverlayScrollbars is left out: the menu is short.
- [x] **UI-10 (P2)** Configurable brand: set the logo, favicon, name and main color in one place, so each project can look different. Keep `make rename` in step.
- [x] **UI-11 (P3)** Theme selector: light, dark or automatic, remembering the choice, using AdminLTE's color mode (with UI-9).
- [x] **UI-12 (P3)** Language selector for English and Spanish, posting to Django's `set_language` view.
- [x] **UI-13 (P2)** User menu (profile, account, sign out) and side menu, showing options by role. Relates to FEAT-2 and FEAT-3. The side menu follows permissions, so FEAT-2 roles apply to it. FEAT-3 adds the profile link to the user menu.
- [x] **UI-14 (P3)** Show messages as toasts, and add a reusable confirmation dialog for actions such as deleting.

## Features

- [ ] **FEAT-1 (P3)** Optional social login. Add its link to `templates/partials/sidebar.html`.
- [ ] **FEAT-2 (P2)** Default roles (groups and permissions), created by a data migration or command.
- [ ] **FEAT-3 (P3)** User profile page.

## Developer experience and maintenance

- [x] **DX-1 (P2)** GitHub Actions: lint, tests, migration check and Docker build.
- [ ] **DX-2 (P3)** Replace flake8 and isort with Ruff, add pre-commit and make `.editorconfig` use the same line length (it says 79, flake8 says 120).
- [ ] **DX-3 (P2)** Automatic dependency updates with Dependabot or Renovate.
- [x] **DX-4 (P3)** Remove unused packages (`django-imagekit`, `pillow`, `django-webpack-loader`) and `django-debug-toolbar`, which was never configured.
- [x] **DX-5 (P3)** Remove the obsolete `default_app_config` and leftover boilerplate, such as the wrong help text in `test_celery`.
- [x] **DX-6 (P3)** A command that renames a new project (brand, package name, image names): `make rename NAME="My Shop"`.
- [x] **DX-7 (P2)** Print development emails as readable text, so that links can be copied.

## Twelve-factor compliance

Audit against [The Twelve-Factor App](https://12factor.net/), from reading the code and Docker files. "Tasks" lists both the new `FAC` items and existing ones that close the gap.

| Factor | Status | Gap | Tasks |
| --- | --- | --- | --- |
| I. Codebase | Met | Each project started from the template needs its own repository, as the README says | None |
| II. Dependencies | Mostly met | Declared and locked with uv. The host also needs `make`, and the image installs system packages nothing uses | FAC-1, PROD-1, DX-4 |
| III. Config | Partly met | Credentials read from a file, behaviour grouped by settings module | STOR-4, FAC-2 |
| IV. Backing services | Mostly met | Database, broker, email and Sentry come from variables. There is no cache service, and storage cannot be swapped by configuration. Production falls back to a SQLite file when `DATABASE_URL` is missing | FAC-10, SEC-3, STOR-1, STOR-2 |
| V. Build, release, run | Not met | CI builds the image but nothing tags or publishes it, and there is no release step or release ID. Containers run the mounted source | PROD-1, FAC-3, FAC-4 |
| VI. Processes | Partly met | Sessions are in the database, but uploads and logs go to local disk and rate limits to process memory (`LocMemCache`). The SQLite fallback in production adds state that is lost with the container | FAC-10, STOR-1, STOR-2, SEC-3, PROD-5 |
| VII. Port binding | Mostly met | Gunicorn serves HTTP itself, but the port is fixed at 8000 | FAC-5 |
| VIII. Concurrency | Partly met | Web and worker are separate, but their process counts cannot be configured | FAC-6, PROD-2 |
| IX. Disposability | Not met | Tasks have no policy for interruption | FAC-7, FAC-8 |
| X. Dev/prod parity | Partly met | SQLite can stand in for PostgreSQL, tasks can run without a broker, and image versions float. CI (DX-1) tests only on SQLite | FAC-9, PROD-2, TEST-8 |
| XI. Logs | Not met | The app writes and rotates its own log file in every environment, and fails to start without the folder | PROD-5 |
| XII. Admin processes | Mostly met | Management commands use the same code and settings, but migrations run as part of starting the web server | FAC-4 |

- [ ] **FAC-1 (P3)** Remove system packages the image does not need, such as `git` and the SAML libraries.
- [ ] **FAC-2 (P2)** Control each behaviour with its own variable, and keep `ENV` as a label. Apply this to `CONF-1`: the factor advises against grouping configuration by environment, so settings modules should only hold what differs in code, with every deploy value read from variables.
- [ ] **FAC-3 (P2)** Build an image once, tag it with a release ID and run that same image in every deploy, with static files collected at build time.
- [ ] **FAC-4 (P2)** Run migrations as a separate one-off release step, not in the web server's start command.
- [ ] **FAC-5 (P2)** Read the web server's port from `PORT`.
- [ ] **FAC-6 (P2)** Set Gunicorn workers and Celery concurrency from variables.
- [ ] **FAC-7 (P2)** Make tasks safe to run twice, and configure late acknowledgement and time limits so an interrupted task returns to the queue.
- [ ] **FAC-8 (P2)** Start processes directly in containers, not through `make`, and check that each one shuts down cleanly on `SIGTERM`.
- [ ] **FAC-9 (P2)** Use PostgreSQL and Redis in development and tests, with the same major versions as production, including the CI jobs.
- [x] **FAC-10 (P1)** Make production require `DATABASE_URL`, as it already requires `SECRET_KEY` and `ALLOWED_HOSTS`. Without it, `conf.settings.production` uses `db.sqlite3` inside the container, and the data disappears with it.

## License

`LICENSE` is the standard MIT text, "Copyright (c) 2024-2026 Erik Velasquez".

- [x] **LIC-1 (P3)** Update the copyright line with the full name and years. The rest of the text is unchanged, so it is still recognized as MIT.
- [x] **LIC-2 (P3)** Tell new projects in the README to choose their own license.
