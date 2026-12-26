"""Gunicorn and Celery read their number of processes from variables themselves. Check that they still do."""
import os
import subprocess
import sys

import pytest
from celery.bin.celery import main as celery_command
from django.conf import settings

from conf import celery_app


def test_gunicorn_workers_follow_web_concurrency():
    result = subprocess.run(
        [sys.executable, '-m', 'gunicorn', '--print-config', 'conf.wsgi:application'],
        cwd=settings.BASE_DIR, env={**os.environ, 'WEB_CONCURRENCY': '3'}, capture_output=True, text=True,
    )

    assert result.returncode == 0, result.stderr
    assert ['workers', '=', '3'] in [line.split() for line in result.stdout.splitlines()]


def test_celery_concurrency_follows_its_variable(monkeypatch):
    options = {}

    class Worker:
        exitcode = 0

        def __init__(self, **kwargs):
            options.update(kwargs)

        def start(self):
            pass

    monkeypatch.setattr(celery_app, 'Worker', Worker)
    monkeypatch.setattr(sys, 'argv', ['celery', '-A', 'conf', 'worker'])
    monkeypatch.setenv('CELERY_WORKER_CONCURRENCY', '3')

    with pytest.raises(SystemExit):
        celery_command()

    assert options['concurrency'] == 3
