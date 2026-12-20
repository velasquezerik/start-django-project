# Docker

`docker-compose.yml` defines three services:

| Service | Runs |
| --- | --- |
| `web` | Migrations, then the development server on port 8000 |
| `worker` | Celery with autoreload |
| `redis` | The task broker, reachable as `cache` |

It does not include a database. The containers connect to a PostgreSQL server that you run separately.

## Setup

1. Have PostgreSQL 15 or newer running. A quick way to get one:

   ```bash
   docker run -d --name dev-postgres -e POSTGRES_PASSWORD=postgres -p 5432:5432 -v dev-postgres:/var/lib/postgresql/data postgres:17
   ```

2. Copy `.env.example` to `.env`, as in the [quick start](../README.md#quick-start), with two changes: remove `CELERY_TASK_ALWAYS_EAGER`, so that tasks go to the worker, and use `ALLOWED_HOSTS=web,localhost,127.0.0.1`.

3. Create `.env.docker`, which both services require, with `cp .env.docker.example .env.docker`. It contains:

   ```text
   DATABASE_URL=postgres://postgres:postgres@host.docker.internal:5432/postgres
   ```

   `host.docker.internal` is your machine, as seen from Docker Desktop. On Linux, use your machine's IP address, or add `extra_hosts: ["host.docker.internal:host-gateway"]` to the `web` and `worker` services.

4. Start everything:

   ```bash
   docker compose up
   ```

Open <http://127.0.0.1:8000>.

## Common tasks

With the services running:

```bash
docker compose exec web make createsuperuser
docker compose exec web make makemigrations
docker compose exec web make test-celery
docker compose exec web pytest
docker compose logs -f worker
docker compose down
```

The source folder is mounted into the containers, so code changes apply without rebuilding. Dependencies are installed in the image at `/home/user/venv`: after changing them, run `docker compose build`.
