# Inside Docker the environment already exists; on the host, run through uv
# and load .env if there is one.
ifdef IN_DOCKER
RUN =
else
RUN = uv run $(if $(wildcard .env),--env-file .env)
endif
MANAGE = $(RUN) python manage.py

.PHONY: install migrate makemigrations runserver prod-server celery prod-celery test-celery shell createsuperuser static test lint isort

install:
	uv sync

migrate:
	$(MANAGE) migrate

makemigrations:
	$(MANAGE) makemigrations

runserver:
	$(MANAGE) runserver 0.0.0.0:8000

prod-server:
	$(RUN) gunicorn conf.wsgi:application --bind 0.0.0.0:8000

celery:
	$(MANAGE) celery_autoreload

prod-celery:
	$(RUN) celery -A conf worker -l info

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

lint:
	uv run flake8

isort:
	uv run isort .
