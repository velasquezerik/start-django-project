# Celery

The Celery app is in `conf/celery.py`. It reads the settings that start with `CELERY_`, and `conf/__init__.py` loads it so that the web process uses them too.

## Writing a task

Put tasks in `<app>/tasks.py`; they are discovered automatically.

```python
from celery import shared_task


@shared_task
def add(a, b):
    return a + b
```

Call it with `add.delay(1, 2)`.

## Results

Return values are kept only when `CELERY_RESULT_BACKEND` is set, as in both Compose files, and for one day. Then `add.delay(1, 2).get(timeout=10)` returns `3`. Do not wait for a result while serving a request.

## Time limits

A task gets `SoftTimeLimitExceeded` after `CELERY_TASK_SOFT_TIME_LIMIT` seconds (default 300), and is killed after `CELERY_TASK_TIME_LIMIT` (default 360). For one that needs more, set its own: `@shared_task(soft_time_limit=900, time_limit=960)`.

## Retries

Tasks are not retried unless they ask for it:

```python
@shared_task(autoretry_for=(ConnectionError,), retry_backoff=True, max_retries=3)
def sync_orders():
    ...
```

This retries up to 3 times after a `ConnectionError`, waiting longer each time. Name the errors that may pass on their own, and only retry tasks that are safe to run twice.

## Scheduled tasks

Celery Beat queues the tasks listed in `CELERY_BEAT_SCHEDULE`, in `conf/settings/base.py`, using `TIMEZONE`. The template schedules one, `clear_expired_sessions`, daily at 03:00. To add another:

```python
'send-report': {
    'task': 'apps.misc.tasks.send_report',
    'schedule': crontab(hour=8, minute=0, day_of_week='monday'),
},
```

In development, `make celery` runs Beat inside the worker. In production it is its own process: the `beat` service of `docker-compose.prod.yml`, or `make prod-beat`. **Run exactly one**, or every task is queued twice.

## Running a worker

**With Docker:** `docker compose up` starts Redis and a worker.

**Without Docker:** start a Redis server, set these in `.env`, and run `make celery`:

```text
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_TASK_ALWAYS_EAGER=off
```

**Without Redis:** set `CELERY_TASK_ALWAYS_EAGER=on` and tasks run immediately in the calling process.

`make test-celery` queues the sample task in `apps/misc/tasks.py`.

`make celery` is for development: it restarts its own worker when the code changes, giving running tasks 10 seconds to finish.

**In production:** run `make prod-celery`, a plain worker without autoreload, and one [Beat](#scheduled-tasks) process.
