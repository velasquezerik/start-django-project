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
| `make runserver` | Development server on `PORT`, 8000 by default |
| `make prod-server` | Gunicorn on `PORT`, 8000 by default |
| `make migrate` / `make makemigrations` | Database migrations; `migrate` also creates the default roles |
| `make createsuperuser` | Create an administrator |
| `make shell` | Django shell |
| `make celery` | Celery worker with autoreload |
| `make prod-celery` | Celery worker without autoreload |
| `make test-celery` | Queue the sample task |
| `make static` | Collect static files |
| `make test` | Tests |
| `make coverage` | Tests with a coverage report |
| `make rename NAME="My Shop"` | Rename a project started from the template |
| `make lint` / `make fix` | Check the code with Ruff, or fix what it can |
| `make hooks` | Install the pre-commit hooks |
| `make messages` / `make compilemessages` | Update and compile translations (needs GNU gettext) |

Any other management command: `uv run --env-file .env python manage.py <command>`.

## Code style

[Ruff](https://docs.astral.sh/ruff/) checks errors and import order, with a line length of 120. It is configured in `pyproject.toml`; `.editorconfig` gives editors the same length. The formatter (`ruff format`) is not used.

Run `make hooks` once per clone to check each commit with [pre-commit](https://pre-commit.com/). The hooks in `.pre-commit-config.yaml` run Ruff and check whitespace, YAML, TOML, merge markers and large files. Some fix the files and stop the commit: stage the changes and commit again.

## Tests

```bash
make test
```

See [Testing](testing.md) for running a single test, running them in Docker, what they cover and how to add one.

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
| `docker-compose.prod.yml` | Project name `<slug>-prod` and image name `<slug>` |
| `conf/settings/base.py` | Default of `BRAND_NAME` |
| `README.md` | First heading |

It uses only the standard library, so it works before `uv sync`, and it can be run again with another name. The Python package stays `conf`, and `LICENSE` and `.env` are not touched. Once the project is named, delete `scripts/` if you don't need it.

## Continuous integration

`.github/workflows/ci.yml` runs on every pull request and on pushes to `main`, as five parallel jobs:

| Job | Runs |
| --- | --- |
| `lint` | `pre-commit run --all-files`, which includes Ruff |
| `test` | `pytest --cov`, with `conf.settings.test` (SQLite) |
| `test-postgres` | `pytest` on PostgreSQL 17 |
| `migrations` | `makemigrations --check --dry-run`, which fails if a model change has no migration |
| `docker` | Builds the image without pushing it |

All use the locked dependencies (`UV_LOCKED`), so a stale `uv.lock` fails the build. To reproduce a failure locally, run `uv run pre-commit run --all-files`, `make test` and `docker build .`.

## Adding an app

```bash
mkdir apps/blog
uv run --env-file .env python manage.py startapp blog apps/blog
```

`startapp` creates `apps/blog/tests.py`: replace it with a `tests/` folder holding an empty `__init__.py` and your `test_*.py` files (see [Testing](testing.md#add-a-test)).

Then set `name = 'apps.blog'` in `apps/blog/apps.py`, add `'apps.blog'` to `INSTALLED_APPS` and include its URLs in `conf/urls.py`.

## Dependencies

```bash
uv add <package>          # runtime
uv add --dev <package>    # development only
uv lock --upgrade && uv sync   # update
```

Commit `pyproject.toml` and `uv.lock` together. If you use Docker, rebuild with `docker compose build`.

Dependabot (`.github/dependabot.yml`) opens pull requests each month for Python packages, GitHub Actions, Docker images and pre-commit hooks. To get pull requests for security fixes too, turn on Dependabot alerts and security updates in the repository settings.

It does not cover the files loaded from jsDelivr in `templates/base.html`: update those [by hand](templates.md), with their hashes. It skips new Python versions, which also need `.python-version` and `requires-python`.

Image fields need Pillow, which is not installed: add it with `uv add pillow` when a project first uses one.
