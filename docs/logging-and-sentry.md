# Logging and Sentry

## Logging

Logs go to the console, where Docker or your platform collects them: `docker compose logs -f web`. The `django` loggers log from `INFO`, and libraries from `WARNING`.

To also write them to a file, set `LOG_TO_FILE=on`. The file is `django.log` in `LOGS_ROOT` (default `logs/`, created if missing), and rotates at 15 MB, keeping 10 old files. The folder must be writable, or Django does not start. With several processes or containers, prefer the console, as each rotates the file on its own.

In your code:

```python
import logging

logger = logging.getLogger(__name__)
logger.info('Order %s created', order_id)
```

Modules under `apps/` log from `DEBUG` level to the console, and from `INFO` to the file.

## Sentry

```text
USE_SENTRY=on
SENTRY_DSN=<the DSN of your Sentry project>
```

Errors from the web server and from Celery tasks are sent, including anything logged with `logger.error`. The value of `ENV` is sent as the Sentry environment. The setup is in `conf/sentry.py`.

| Name | Default | Description |
| --- | --- | --- |
| `SENTRY_RELEASE` | none | Version of the code, such as `shop@1.2.0` or a commit, to see which release broke. Set it on each deploy: the image has no `.git` to read it from |
| `SENTRY_SAMPLE_RATE` | `1.0` | Share of errors sent, from 0 to 1 |
| `SENTRY_TRACES_SAMPLE_RATE` | unset | Share of requests and tasks traced for performance. Unset turns tracing off; start low, such as `0.1` |
| `SENTRY_SEND_PII` | `off` | Send personal data |

### Personal data

By default these are not sent: the signed-in user and IP address, cookies, most headers, request bodies, query strings, SQL parameters and task arguments. `SENTRY_SEND_PII=on` sends them, as the Sentry SDK does by default, still hiding values under names such as `password` or `token`. Check your privacy obligations first.

Either way, password reset and email confirmation keys are removed from URLs, and local variables are never sent, as they can hold those keys. Error and log messages are sent as written, so keep personal data out of them.

For more options, see [Sentry's Django guide](https://docs.sentry.io/platforms/python/integrations/django/).
