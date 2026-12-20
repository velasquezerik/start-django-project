# Deployment

**The template is set up for development. It is not ready for production as it is.**

Before deploying a project:

- Set `ENV=prod`, `DEBUG=off`, a new `SECRET_KEY`, `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`.
- Run Gunicorn (`make prod-server`) instead of `runserver`. Compose still runs the development server.
- Serve static and media files. With `DEBUG=off` Django does not, so use Google Cloud Storage or a web server in front. `nginx/default.conf` is a starting point, but Compose does not run it and its paths do not match the image.
- Configure HTTPS settings and secure cookies. This lists what is missing:

  ```bash
  uv run --env-file .env python manage.py check --deploy
  ```

- Configure a real [mail server](configuration.md#email).
- Build an image without development dependencies. The `Dockerfile` installs them.
