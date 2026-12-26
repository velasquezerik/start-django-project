from celery import shared_task
from django.core.management import call_command
from django.db import OperationalError


# Retries up to 3 times, waiting longer each time, while the database is unavailable.
# Only retry tasks that are safe to run twice, as this one is
@shared_task(autoretry_for=(OperationalError,), retry_backoff=True, max_retries=3)
def clear_expired_sessions():
    """Delete expired sessions, which Django never removes by itself."""
    call_command('clearsessions')


@shared_task
def task_dummy(a, b):
    print('Called task_dummy with a:%s b:%s' % (a, b))
