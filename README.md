# Django Starter Project

A starting point for web projects built with Django 6.1 and Python 3.14: email-based accounts, an admin site, background tasks and a Docker setup, ready to build on.

## What's included

| Feature | Details | Guide |
| --- | --- | --- |
| Accounts | Custom user model that signs in by email, with django-allauth for signup, email verification, password reset and session management | [Users and admin](docs/users-and-admin.md) |
| Admin and groups | Custom admin site, optionally behind the allauth login | [Users and admin](docs/users-and-admin.md) |
| Database | PostgreSQL through `DATABASE_URL`, SQLite when it is not set on a local machine | [Database](docs/database.md) |
| Cache | Redis through `CACHE_URL`, in memory when it is not set | [Configuration](docs/configuration.md#cache) |
| Background tasks | Celery with Redis as the broker | [Celery](docs/celery.md) |
| Static and media files | Local folders, Amazon S3 or Google Cloud Storage | [Static and media files](docs/static-and-media.md) |
| Templates | AdminLTE 4 (Bootstrap 5) layouts that adapt to small screens and to dark mode, with restyled account pages and error pages; English and Spanish | [Templates](docs/templates.md) |
| Logging and errors | Console, optional log file and Sentry | [Logging and Sentry](docs/logging-and-sentry.md) |
| Tooling | uv, pytest, Ruff, pre-commit, Docker Compose | [Development](docs/development.md), [Docker](docs/docker.md) |

## Quick start

This runs the site on your machine with SQLite, so you need no database server. You need [uv](https://docs.astral.sh/uv/) and `make`.

```bash
git clone <this-repository-url> my-project
cd my-project
uv sync
```

Create your `.env` from the example:

```bash
cp .env.example .env
```

It contains:

```text
DJANGO_SETTINGS_MODULE=conf.settings.local
DEBUG=on
SECRET_KEY=change-me-to-a-long-random-string
ALLOWED_HOSTS=localhost,127.0.0.1
CELERY_TASK_ALWAYS_EAGER=on
ACCOUNT_EMAIL_VERIFICATION=none
```

Then create the database and an administrator, and start the server:

```bash
make migrate
make createsuperuser
make runserver
```

Open <http://127.0.0.1:8000>. The admin is at <http://127.0.0.1:8000/admin/>.

`ACCOUNT_EMAIL_VERIFICATION=none` lets you sign in locally without confirming your address. Remove it to try [email verification](docs/users-and-admin.md#email-verification), which is mandatory by default. With the local settings, emails are printed in the server output.

To run PostgreSQL, Redis and a Celery worker as well, follow the [Docker guide](docs/docker.md).

## Starting a new project from the template

1. Give the project its own Git history: `rm -rf .git && git init` (only in your new copy).
2. Rename it: `make rename NAME="My Shop"`. This sets the package name in `pyproject.toml` (and runs `uv lock`), the Docker image names, the brand name and this heading. Add `SLUG=my-shop` to choose the package name, or see [Development](docs/development.md#renaming-a-new-project).
3. Set a new `SECRET_KEY` in `.env`.
4. Choose the license. The copy includes this template's `LICENSE`, so replace it with your project's own terms. If you don't own the template, keep its MIT notice for the code that came from it, for example in a `THIRD_PARTY_LICENSES` file.

## License

The template is released under the [MIT License](LICENSE).

## Everyday commands

| Command | Description |
| --- | --- |
| `make runserver` | Run the development server |
| `make migrate` / `make makemigrations` | Database migrations; `migrate` also creates the default roles |
| `make shell` | Django shell |
| `make test` | Run the tests |
| `make lint` / `make fix` | Check code style, or fix it |
| `docker compose up` | Run the web server, worker, PostgreSQL and Redis in Docker |

## Project layout

```text
apps/        your Django apps (users, misc)
conf/        settings, URLs, Celery, WSGI and the admin site
templates/   page templates and allauth overrides
tests/       pytest tests
docs/        detailed guides
```

## Documentation

- [Configuration](docs/configuration.md): every environment variable
- [Development](docs/development.md): server, commands, tests, new apps, dependencies
- [Testing](docs/testing.md): running the tests, what they cover, adding one
- [Docker](docs/docker.md)
- [Database](docs/database.md)
- [Celery](docs/celery.md)
- [Users and admin](docs/users-and-admin.md)
- [Static and media files](docs/static-and-media.md)
- [Templates](docs/templates.md)
- [Logging and Sentry](docs/logging-and-sentry.md)
- [Deployment](docs/deployment.md)
- [Roadmap](docs/roadmap.md): planned improvements
