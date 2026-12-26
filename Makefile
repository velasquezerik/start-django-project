# Inside Docker the environment already exists; on the host, run through uv
# and load .env if there is one.
ifdef IN_DOCKER
RUN =
else
RUN = uv run $(if $(wildcard .env),--env-file .env)
endif
MANAGE = $(RUN) python manage.py

.PHONY: install migrate makemigrations runserver prod-server celery prod-celery prod-beat test-celery shell createsuperuser static test coverage lint fix hooks rename messages compilemessages

install:
	uv sync

migrate:
	$(MANAGE) migrate
	$(MANAGE) create_roles

makemigrations:
	$(MANAGE) makemigrations

runserver:
	$(RUN) sh -c 'exec python manage.py runserver 0.0.0.0:$${PORT:-8000}'

prod-server:
	$(RUN) gunicorn conf.wsgi:application

celery:
	$(MANAGE) celery_autoreload

prod-celery:
	$(RUN) celery -A conf worker -l info

# Queues the scheduled tasks. Run only one
prod-beat:
	$(RUN) celery -A conf beat -l info

test-celery:
	$(MANAGE) test_celery

shell:
	$(MANAGE) shell

createsuperuser:
	$(MANAGE) createsuperuser

static:
	$(MANAGE) collectstatic

test:
	uv run pytest

# Tests, then the lines and branches they did not run
coverage:
	uv run pytest --cov

lint:
	uv run ruff check .

# Fix what Ruff can, such as the import order
fix:
	uv run ruff check --fix .

# Run the pre-commit hooks on each commit
hooks:
	uv run pre-commit install

# Update the .po files with the text marked for translation. Needs GNU gettext
messages:
	$(MANAGE) makemessages --all --add-location=file --ignore ".venv"

# Compile the .po files into the .mo files that Django reads. Commit both
compilemessages:
	$(MANAGE) compilemessages --ignore ".venv"

# Rename a project started from the template: make rename NAME="My Shop" [SLUG=my-shop]
rename:
	@test -n "$(NAME)" || { echo 'Usage: make rename NAME="My Shop" [SLUG=my-shop]'; exit 1; }
	python3 scripts/rename_project.py "$(NAME)" $(if $(SLUG),--slug "$(SLUG)")
