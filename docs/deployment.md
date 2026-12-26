# Deployment

**The template is set up for development. It is not ready for production as it is.**

Before deploying a project:

- Set `DJANGO_SETTINGS_MODULE=conf.settings.production` (the default), `DEBUG=off`, a new `SECRET_KEY`, `ALLOWED_HOSTS`, `DATABASE_URL` and `CSRF_TRUSTED_ORIGINS`. The app does not start without the secret key, the hosts and the database. Commands that run at build time, such as `collectstatic`, need them too. See [Settings modules](configuration.md#settings-modules).
- Use the [production image](#production-image), or run Gunicorn (`make prod-server`) instead of `runserver`. `docker-compose.yml` runs the development server.
- Run the worker without autoreload. `docker-compose.yml` runs the autoreloading one.
- Collect the static files (`make static`); the Docker image already has them. WhiteNoise serves them.
- Serve uploads. With `DEBUG=off` Django does not, so use Amazon S3, Google Cloud Storage or a web server in front.
- Serve the site over HTTPS. Redirects, secure cookies and HSTS are on by default; behind a proxy, see [HTTPS](configuration.md#https). Check the result with:

  ```bash
  uv run --env-file .env python manage.py check --deploy
  ```

- Configure a real [mail server](configuration.md#email).

## Docker Compose on one server

`docker-compose.prod.yml` runs the site with its own PostgreSQL and Redis:

| Service | Runs |
| --- | --- |
| `migrate` | Migrations and default roles, once on each deploy |
| `web` | Gunicorn on `127.0.0.1:8000`, or the port in `PORT` |
| `worker` | Celery, without autoreload |
| `beat` | Celery Beat, which queues the [scheduled tasks](celery.md#scheduled-tasks). Run only one |
| `db`, `redis` | PostgreSQL 17 and Redis, with their data in volumes |

1. On the server, copy `.env.production.example` to `.env.production` and fill it in.
2. Build and start, and again after each update of the code:

   ```bash
   docker compose --env-file .env.production -f docker-compose.prod.yml up -d --build
   ```

3. Put a proxy that serves HTTPS in front of port 8000 (or `PORT`). It must set `X-Forwarded-Proto` and `X-Forwarded-For`. With more than one proxy, such as a CDN in front, raise [`ALLAUTH_TRUSTED_PROXY_COUNT`](configuration.md#behind-a-proxy).
4. Create the first administrator:

   ```bash
   docker compose --env-file .env.production -f docker-compose.prod.yml exec web python manage.py createsuperuser
   ```

Every `docker compose` command for this file needs the same `--env-file` and `-f` options. `down -v` deletes the database and uploaded files. Back up the database, for example with `exec db pg_dump -U postgres postgres`.

## Health checks

| Path | Returns 200 when | Use it for |
| --- | --- | --- |
| `/health/` | The web process serves requests | Liveness: restart the container if it fails |
| `/health/ready/` | It can also query the database; otherwise 503 | Readiness: send traffic only when it passes |

Both answer over plain HTTP and for any host name, so probes need no `ALLOWED_HOSTS` entry. They do not check Redis or the Celery worker.

## Production image

`docker build` gives the production image: the code and the runtime dependencies, without `make`, uv, compilers or development packages. It runs Gunicorn on the port in `PORT`, 8000 by default, as set up in `gunicorn.conf.py`.

```bash
docker build -t my-project .
docker run --env-file production.env -p 8000:8000 my-project
```

Stop a worker container with `docker stop --time 30`, or the equivalent on your platform, so that it can [return unfinished tasks to the queue](celery.md#interrupted-tasks). `production.env` holds the variables above. Keep it out of Git and out of the image. Set `WEB_CONCURRENCY` to the number of Gunicorn workers (default 1) and `CELERY_WORKER_CONCURRENCY` to the processes of each Celery worker (default one for each CPU). Both are read when the process starts.

The same image runs the other processes, with a different command:

| Process | Command |
| --- | --- |
| Migrations and default roles, before starting a new version | `sh -c "python manage.py migrate && python manage.py create_roles"` |
| Celery worker | `celery -A conf worker -l info` |
| Celery Beat, only one | `celery -A conf beat -l info --schedule /home/user/beat/schedule` |

The image serves its static files, but not uploads.

With `STORAGE_BACKEND=s3` or `gcs`, static files are served from the bucket instead. Upload them before starting a new version:

```bash
docker compose --env-file .env.production -f docker-compose.prod.yml run --rm migrate python manage.py collectstatic --noinput
```
