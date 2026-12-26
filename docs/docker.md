# Docker

`docker-compose.yml` is for development. It defines four services:

| Service | Runs |
| --- | --- |
| `web` | Migrations, then the development server on `PORT`, 8000 by default |
| `worker` | Celery with autoreload |
| `db` | PostgreSQL 17, with its data in the `db-data` volume |
| `redis` | The task broker and the cache |

`web` and `worker` build the `dev` stage of the `Dockerfile`, which has `make`, uv and the development dependencies. For servers there is a separate file: see [Deployment](deployment.md#docker-compose-on-one-server).

## Setup

1. Copy `.env.example` to `.env`, as in the [quick start](../README.md#quick-start).

2. Start everything:

   ```bash
   docker compose up
   ```

Open <http://127.0.0.1:8000>.

Compose sets `DATABASE_URL`, `CACHE_URL`, `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND` and `CELERY_TASK_ALWAYS_EAGER` itself, over `.env`, so the same file also works without Docker. The database and Redis are not reachable from your machine; to query the database, run `docker compose exec db psql -U postgres`.

## Common tasks

With the services running:

```bash
docker compose exec web make createsuperuser
docker compose exec web make makemigrations
docker compose exec web make test-celery
docker compose exec web pytest
docker compose logs -f worker
docker compose down       # keeps the database
docker compose down -v    # deletes it
```

The source folder is mounted into the containers, so code changes apply without rebuilding. Dependencies are installed in the image at `/home/user/venv`: after changing them, run `docker compose build`.
