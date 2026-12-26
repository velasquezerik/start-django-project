# Testing

The tests use [pytest](https://docs.pytest.org/) with [pytest-django](https://pytest-django.readthedocs.io/). By default they need no database server, Redis, worker or network.

## Run them locally

After `uv sync`:

```bash
make test
uv run pytest apps/users                               # one app
uv run pytest apps/users/tests/test_users.py           # one file
uv run pytest tests/test_smoke.py::test_public_pages   # one test
uv run pytest -k signup                                # by name
uv run pytest -x --lf                                  # last failures first, stop at the first one
uv run pytest -rs                                      # say why tests were skipped
```

Options are set in `pyproject.toml`: tests are collected from `apps/` and `tests/`, and always run with `conf.settings.test`, whatever `DJANGO_SETTINGS_MODULE` says.

## Test settings

`conf/settings/test.py` uses the defaults in `base.py`, so variables in your shell or `.env` do not change the results. Only two are read: `DATABASE_URL`, to [run on PostgreSQL](#run-them-on-postgresql), and `ENV`, which is just a label. It also hashes passwords with MD5, which is unsafe but fast.

To test another value of a setting, change it with the `settings` fixture.

One test checks that the Spanish translations are complete and compiled. It needs GNU gettext (`msgfmt`) and is skipped without it.

## Coverage

```bash
make coverage
```

This runs the tests with [pytest-cov](https://pytest-cov.readthedocs.io/) and lists the lines and branches of `apps/` and `conf/` that did not run. Fully covered files are left out, and so are migrations. There is no minimum: a low number does not fail the run.

For a page per file, run `uv run pytest --cov --cov-report=html` and open `htmlcov/index.html`. The settings are under `[tool.coverage]` in `pyproject.toml`.

## Run them on PostgreSQL

SQLite and PostgreSQL differ, so CI runs the tests on both. To do the same, point `DATABASE_URL` at a server:

```bash
docker run -d --rm --name test-postgres -e POSTGRES_PASSWORD=postgres -p 127.0.0.1:55432:5432 postgres:17
DATABASE_URL=postgres://postgres:postgres@127.0.0.1:55432/postgres make test
docker stop test-postgres
```

Give the server a few seconds to start before the second command. The tests create their own database, `test_<name>`, and delete it afterwards, so the user in the URL needs permission to create databases.

## Run them in Docker

Build the image, then run pytest in a new container with your code mounted:

```bash
docker build -t dev_server .
docker run --rm -v "$PWD":/home/user/app dev_server pytest
docker run --rm -v "$PWD":/home/user/app dev_server pytest apps/users             # one app
```

`dev_server` is the name of the web image in `docker-compose.yml`; `make rename` changes it to `<slug>-web`. Build again after changing dependencies.

This runs on SQLite. `docker compose run web pytest` and `docker compose exec web pytest` run on the PostgreSQL of the Compose file instead, as they pass in its `DATABASE_URL`.

The image has no gettext, so the translation catalog test is skipped. Run it locally after changing translations.

## In CI

GitHub Actions runs `pytest` on every pull request and on pushes to `main`: on SQLite with a coverage report, and again on PostgreSQL. See [Continuous integration](development.md#continuous-integration).

## What is covered

Tests of an app's code are in that app, in `apps/<name>/tests/`. Tests of `conf/`, `templates/`, `scripts/` and the site as a whole are in `tests/`.

| File | Checks |
| --- | --- |
| `apps/users/tests/test_users.py` | Creating users and superusers; email is required and unique in any case, also in the admin |
| `apps/users/tests/test_admin.py` | In the admin: creating a user, assigning groups and permissions, and changing an email, which must be verified again |
| `apps/users/tests/test_accounts.py` | Password reset and change, email change, ending other sessions, wrong password, rate limits and visitor addresses behind a proxy |
| `apps/users/tests/test_profile.py` | The profile page needs a sign-in, edits only your own name and rejects invalid values |
| `apps/users/tests/test_roles.py` | `create_roles`, what each default role can do in the admin, and that staff cannot raise their own access |
| `apps/misc/tests/test_health.py` | Health checks answer any host over HTTP, and readiness fails without the database |
| `apps/misc/tests/test_email.py` | Development emails keep links unbroken |
| `apps/misc/tests/test_htmx.py` | htmx requests send the CSRF token and get only a fragment |
| `apps/misc/tests/test_celery_autoreload.py` | Reloading stops only the worker it started |
| `apps/misc/tests/test_tasks.py` | Only expired sessions are cleared, and scheduled tasks exist |
| `tests/test_gunicorn.py` | Gunicorn listens on `PORT`, or 8000 |
| `tests/test_concurrency.py` | Gunicorn and Celery take their number of processes from variables |
| `tests/test_smoke.py` | Public and signed-in pages respond; signup, email confirmation and sign-in; signing out needs a POST; the admin login goes through allauth; Celery reads Django's settings and the sample task runs |
| `tests/test_settings.py` | Settings modules load; email, database and storage choices, and links to stored files; required variables and HTTPS on deployed servers; debugging extras; test settings ignore the environment |
| `tests/test_forms.py` | Form fields keep their state, show errors and never repeat a password; "remember me" works |
| `tests/test_pages.py` | Navigation bar, toast messages, page language, user names, dark mode, side menu, and integrity hashes on CDN files |
| `tests/test_error_pages.py` | Error page content; 400, 403 (also a failed CSRF check), 404 and 500 are served when a request fails; `500.html` renders with no context and needs no other file |
| `tests/test_menus.py` | The user menu, and which admin links each role sees |
| `tests/test_preferences.py` | Theme and language selectors, and the confirmation dialog |
| `tests/test_i18n.py` | Spanish pages, the browser's language and the translation catalogs |
| `tests/test_sentry.py` | Password reset and confirmation keys are removed before sending to Sentry |
| `tests/test_brand.py` | Brand name, logo, favicon and color |
| `tests/test_rename_project.py` | `make rename`, on a temporary copy of the files |

Gaps still to fill are listed as `TEST` items in the [roadmap](roadmap.md#tests).

## Add a test

1. Put it in `apps/<name>/tests/test_<topic>.py` for an app, or `tests/test_<topic>.py` for the project, or in a file with a related topic. A new `tests` folder needs an empty `__init__.py`.
2. Write a plain function whose name starts with `test_`, and use `assert`.
3. Ask for what you need as arguments. Tests cannot use the database unless they ask for it.

| Fixture | Gives you |
| --- | --- |
| `db` | Access to the database, emptied after each test |
| `client` | A client that makes requests without a server |
| `admin_user` / `admin_client` | A superuser, and a client signed in as that user |
| `django_user_model` | The user model |
| `settings` | Settings you can change for one test |

`mail.outbox`, from `django.core.mail`, holds the emails a test sends.

For example, in `apps/users/tests/test_account_pages.py`:

```python
def test_email_page_needs_a_sign_in(client, db, django_user_model):
    url = '/accounts/email/'
    assert client.get(url).status_code == 302

    client.force_login(django_user_model.objects.create_user('ada@example.com'))

    assert client.get(url).status_code == 200
```

A few things to keep in mind:

- To check settings that are read from environment variables, use `run_settings` or `load_settings` as `tests/test_settings.py` does. They load the module in a new process; the `settings` fixture changes a value only after it has been read.
- allauth counts sign-ins and other requests in the cache to limit them, and the cache is not emptied between tests. Clear it as `apps/users/tests/test_accounts.py` does if a test repeats one many times.
- Do not depend on services or the network. Run a task with `task.apply()`, as `test_celery_uses_django_settings` does.
- Run `make lint` as well: CI checks both.
