# The last stage, production, is what `docker build` gives by default.
# Compose builds the dev stage.

# uv, as a stage of its own so that Dependabot sees its version
FROM ghcr.io/astral-sh/uv:0.14.0 AS uv

# What both images share
FROM python:3.14.11-slim-trixie AS base

ENV PYTHONFAULTHANDLER=1 \
  PYTHONDONTWRITEBYTECODE=1 \
  PYTHONUNBUFFERED=1 \
  PYTHONHASHSEED=random \
  LANG=C.UTF-8 \
  IN_DOCKER=1 \
  PATH=/home/user/venv/bin:$PATH

RUN groupadd user && useradd --create-home --home-dir /home/user -g user user

WORKDIR /home/user/app/

# The runtime dependencies, outside the code folder so that mounting the source
# over it keeps them
FROM base AS dependencies

ENV UV_PYTHON_DOWNLOADS=never \
  UV_PROJECT_ENVIRONMENT=/home/user/venv \
  UV_COMPILE_BYTECODE=1 \
  UV_LINK_MODE=copy

COPY --from=uv /uv /uvx /bin/
COPY pyproject.toml uv.lock .python-version /home/user/app/
RUN uv sync --locked --no-dev

# Development: adds make, uv and the development dependencies
FROM dependencies AS dev

RUN apt-get update \
  && apt-get install --no-install-recommends -y make \
  && rm -rf /var/lib/apt/lists/*
RUN uv sync --locked

COPY . /home/user/app/
# The only folders the app writes to
RUN mkdir -p logs media && chown user:user logs media

USER user

EXPOSE 8000

# Production: the code and the runtime dependencies, with no build tools
FROM base AS production

# Makes a Celery worker that is stopped return unfinished tasks to the queue. See docs/celery.md
ENV REMAP_SIGTERM=SIGQUIT

COPY --from=dependencies /home/user/venv /home/user/venv
COPY . /home/user/app/
# Collects the static files that WhiteNoise serves. The values only let the settings load
RUN SECRET_KEY=build ALLOWED_HOSTS=localhost DATABASE_URL=sqlite:////tmp/unused.db \
  python manage.py collectstatic --noinput
# The only folders the app writes to, the last one for Celery Beat
RUN mkdir -p logs media /home/user/beat && chown user:user logs media /home/user/beat

USER user

EXPOSE 8000

# gunicorn.conf.py listens on PORT, 8000 by default. Gunicorn reads the number of workers from WEB_CONCURRENCY. Its heartbeat
# files go in memory, as a slow container disk can stall the workers
CMD ["gunicorn", "conf.wsgi:application", "--worker-tmp-dir", "/dev/shm", "--access-logfile", "-"]
