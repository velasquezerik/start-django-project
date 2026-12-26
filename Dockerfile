# uv, as a stage of its own so that Dependabot sees its version
FROM ghcr.io/astral-sh/uv:0.14.0 AS uv

# Pull base image
FROM python:3.14

# set default environment variables
ENV PYTHONFAULTHANDLER=1 \
  PYTHONDONTWRITEBYTECODE=1 \
  PYTHONUNBUFFERED=1 \
  PYTHONHASHSEED=random \
  LANG=C.UTF-8 \
  IN_DOCKER=1 \
  UV_PYTHON_DOWNLOADS=never \
  UV_PROJECT_ENVIRONMENT=/home/user/venv \
  PATH=/home/user/venv/bin:$PATH

# Create user
RUN groupadd user && useradd --create-home --home-dir /home/user -g user user

# Install system dependencies
RUN apt-get update && apt-get install python3-dev gcc build-essential libpq-dev git -y

# Needed for SAML support
RUN  apt-get -y install libxml2-dev libxmlsec1-dev libxmlsec1-openssl

# Install uv
COPY --from=uv /uv /uvx /bin/

# Set work directory
WORKDIR /home/user/app/

# Install python dependencies, outside the code folder so that mounting the
# source over it keeps them
COPY pyproject.toml uv.lock .python-version /home/user/app/
RUN uv sync --locked

# Create dynamic directories
RUN mkdir /home/user/app/logs
RUN mkdir /home/user/app/media

COPY . /home/user/app/

USER user

EXPOSE 8000

# CMD python manage.py runserver 0.0.0.0:8000
# CMD gunicorn conf.wsgi:application --log-file - -bind 0.0.0.0:8000 --reload
