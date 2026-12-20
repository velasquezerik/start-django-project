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

Call it with `add.delay(1, 2)`. No result backend is configured, so you cannot read the return value later.

## Running a worker

**With Docker:** `docker compose up` starts Redis and a worker.

**Without Docker:** start a Redis server, set these in `.env`, and run `make celery`:

```text
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_TASK_ALWAYS_EAGER=off
```

**Without Redis:** set `CELERY_TASK_ALWAYS_EAGER=on` and tasks run immediately in the calling process.

`make test-celery` queues the sample task in `apps/misc/tasks.py`.

> `make celery` restarts the worker on code changes by killing every process that matches `bin/celery`, including workers of other projects on your machine.
