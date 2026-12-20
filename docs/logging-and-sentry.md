# Logging and Sentry

## Logging

The `django` and `apps` loggers write to the console and to `django.log` in `LOGS_ROOT` (default `logs/`). The file rotates at 15 MB, keeping 10 old files.

In your code:

```python
import logging

logger = logging.getLogger(__name__)
logger.info('Order %s created', order_id)
```

Modules under `apps/` log from `DEBUG` level to the console and from `INFO` to the file.

## Sentry

```text
USE_SENTRY=on
SENTRY_DSN=<the DSN of your Sentry project>
```

The value of `ENV` is sent as the Sentry environment. The setup is minimal; see [Sentry's Django guide](https://docs.sentry.io/platforms/python/integrations/django/) for more options.
