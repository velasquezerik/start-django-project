# Development

## Setup

[uv](https://docs.astral.sh/uv/) installs the Python version in `.python-version`, creates `.venv` and installs the locked dependencies:

```bash
uv sync
```

Then create `.env` with `cp .env.example .env`, as in the [quick start](../README.md#quick-start).

## Commands

| Command | Description |
| --- | --- |
| `make runserver` | Development server on port 8000 |
| `make prod-server` | Gunicorn on port 8000 |
| `make migrate` / `make makemigrations` | Database migrations |
| `make createsuperuser` | Create an administrator |
| `make shell` | Django shell |
| `make celery` | Celery worker with autoreload |
| `make prod-celery` | Celery worker without autoreload |
| `make test-celery` | Queue the sample task |
| `make static` | Collect static files |
| `make test` | Tests |
| `make rename NAME="My Shop"` | Rename a project started from the template |
| `make lint` / `make isort` | flake8 and isort |
| `make messages` / `make compilemessages` | Update and compile translations (needs GNU gettext) |

Any other management command: `uv run --env-file .env python manage.py <command>`.

## Tests

```bash
make test
uv run pytest tests/test_smoke.py::test_public_pages   # one test
uv run pytest -k signup                                # by name
```

Tests are configured in `pyproject.toml` and are collected from `apps/` and `tests/`. `make test` does not load `.env`, so they use SQLite and the defaults. They always run with `conf.settings.test`, whatever `DJANGO_SETTINGS_MODULE` says.

## Renaming a new project

In a fresh copy of the template, run:

```bash
make rename NAME="My Shop"                  # slug my-shop
make rename NAME="My Shop" SLUG=shop        # choose the slug
python3 scripts/rename_project.py "My Shop" --dry-run   # show the changes, write nothing
```

The name is the text people see; the slug is the package name and Docker image prefix (lowercase letters, digits and dashes). The script changes:

| File | What |
| --- | --- |
| `pyproject.toml` | `name` (the slug) and `description`; `uv lock` then updates `uv.lock` |
| `docker-compose.yml` | Image names `<slug>-web` and `<slug>-worker` |
| `templates/partials/brand.html` | Brand in the sidebar, sign-in pages and footer |
| `templates/index.html` | Page title and heading |
| `conf/admin.py` | Admin site title, header and index title (`My Shop admin`) |
| `README.md` | First heading |

It uses only the standard library, so it works before `uv sync`, and it can be run again with another name. The Python package stays `conf`, and `LICENSE` and `.env` are not touched. Once the project is named, delete `scripts/` if you don't need it.

## Continuous integration

`.github/workflows/ci.yml` runs on every pull request and on pushes to `main`, as four parallel jobs:

| Job | Runs |
| --- | --- |
| `lint` | `flake8` and `isort --check-only` |
| `test` | `pytest`, with `conf.settings.test` (SQLite) |
| `migrations` | `makemigrations --check --dry-run`, which fails if a model change has no migration |
| `docker` | Builds the image without pushing it |

All use the locked dependencies (`UV_LOCKED`), so a stale `uv.lock` fails the build. To reproduce a failure locally, run `make lint`, `uv run isort --check-only .`, `make test` and `docker build .`.

## Adding an app

```bash
mkdir apps/blog
uv run --env-file .env python manage.py startapp blog apps/blog
```

Then set `name = 'apps.blog'` in `apps/blog/apps.py`, add `'apps.blog'` to `INSTALLED_APPS` and include its URLs in `conf/urls.py`.

## Dependencies

```bash
uv add <package>          # runtime
uv add --dev <package>    # development only
uv lock --upgrade && uv sync   # update
```

Commit `pyproject.toml` and `uv.lock` together. If you use Docker, rebuild with `docker compose build`.

Image fields need Pillow, which is not installed: add it with `uv add pillow` when a project first uses one.
