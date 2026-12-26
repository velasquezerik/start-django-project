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

## Running twice

A task stays in the queue until it has finished (`task_acks_late`), so it is not lost when its worker stops or dies. The price is that it can run more than once, partly or in full. **Write every task so that running it again is harmless:**

- Pass IDs, not objects, and read the current state in the task.
- Check whether the work is already done, for example with a `sent_at` field, and prefer `update_or_create` to `create`.
- Group related database writes in `transaction.atomic()`.
- For outside effects such as payments or emails, use an idempotency key if the service takes one.

For a task that must never run twice, even at the risk of not running at all, use `@shared_task(acks_late=False)`.

## Interrupted tasks

| What happens | The task |
| --- | --- |
| The worker is stopped, as in a deploy | Has `CELERY_WORKER_SOFT_SHUTDOWN_TIMEOUT` seconds (default 20) to finish, then goes back to the queue |
| Its process is killed, such as for using too much memory | Is retried after its `default_retry_delay` (3 minutes), up to its `max_retries` (default 3), then fails |
| The whole worker is killed, or the server loses power | Runs again after Redis' visibility timeout, one hour |
| It raises an error or passes its time limit | Fails, and is only retried as set in [Retries](#retries) |

The first row needs `REMAP_SIGTERM=SIGQUIT` in the worker's environment, which the production image sets. Without it, a stopped worker waits for its tasks to finish, and one that is killed for taking too long leaves them for the hour. Set it yourself if you run the worker outside that image.

The platform must wait longer than the timeout before it kills the worker: `docker-compose.prod.yml` sets `stop_grace_period: 30s`, and `docker run` and many platforms allow 10 seconds by default. A worker with running tasks takes the whole timeout to stop, even if they finish sooner.

A task still running after an hour is delivered again while the first one runs. If you give a task a `time_limit` or `countdown` that long, raise `broker_transport_options={'visibility_timeout': ...}` with it.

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
