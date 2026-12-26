from datetime import timedelta

from django.contrib.sessions.models import Session
from django.utils import timezone

from apps.misc.tasks import clear_expired_sessions
from conf import celery_app


def test_only_expired_sessions_are_cleared(db):
    now = timezone.now()
    Session.objects.create(session_key='old', session_data='', expire_date=now - timedelta(days=1))
    Session.objects.create(session_key='current', session_data='', expire_date=now + timedelta(days=1))

    assert clear_expired_sessions.apply().successful()

    assert list(Session.objects.values_list('session_key', flat=True)) == ['current']


def test_scheduled_tasks_exist(db):
    # Importing the tasks runs Django's checks, which use the database
    celery_app.loader.import_default_modules()

    for entry in celery_app.conf.beat_schedule.values():
        assert entry['task'] in celery_app.tasks
