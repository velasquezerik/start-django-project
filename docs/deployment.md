# Deployment

**The template is set up for development. It is not ready for production as it is.**

Before deploying a project:

- Set `DJANGO_SETTINGS_MODULE=conf.settings.production` (the default), `DEBUG=off`, a new `SECRET_KEY`, `ALLOWED_HOSTS`, `DATABASE_URL` and `CSRF_TRUSTED_ORIGINS`. The app does not start without the secret key, the hosts and the database. Commands that run at build time, such as `collectstatic`, need them too. See [Settings modules](configuration.md#settings-modules).
- Run Gunicorn (`make prod-server`) instead of `runserver`. Compose still runs the development server.
- Run the worker with `make prod-celery`. Compose still runs the autoreloading one.
- Serve static and media files. With `DEBUG=off` Django does not, so use Google Cloud Storage or a web server in front. `nginx/default.conf` is a starting point, but Compose does not run it and its paths do not match the image.
- Serve the site over HTTPS. Redirects, secure cookies and HSTS are on by default; behind a proxy, see [HTTPS](configuration.md#https). Check the result with:

  ```bash
  uv run --env-file .env python manage.py check --deploy
  ```

- Configure a real [mail server](configuration.md#email).
- Build an image without development dependencies. The `Dockerfile` installs them.
