import atexit
import subprocess
import sys
import tempfile
from pathlib import Path

from django.core.management.base import BaseCommand
from django.utils import autoreload

from conf import celery_app

# -B also runs Celery Beat inside the worker, which is only meant for development
WORKER_COMMAND = [sys.executable, '-m', 'celery', '-A', 'conf', 'worker', '-l', 'info', '-B']
# Seconds a worker has to finish its running tasks before it is killed
SHUTDOWN_TIMEOUT = 10


def stop_worker(worker):
    worker.terminate()
    try:
        worker.wait(timeout=SHUTDOWN_TIMEOUT)
    except subprocess.TimeoutExpired:
        worker.kill()
        worker.wait()


def run_worker():
    autoreload.raise_last_exception()
    # The reloader only watches imported modules, so import the task modules
    celery_app.loader.import_default_modules()
    # Beat unpickles its schedule file, so it goes in a new folder that only this user can write to,
    # never under a fixed name in a shared temporary folder
    schedule_dir = tempfile.TemporaryDirectory(prefix='celerybeat-')
    # Exit handlers run last first: this one after the worker has stopped
    atexit.register(schedule_dir.cleanup)
    worker = subprocess.Popen([*WORKER_COMMAND, '--schedule', str(Path(schedule_dir.name) / 'schedule')])
    # A reload exits this process: stop the worker it started, and only that one
    atexit.register(stop_worker, worker)
    worker.wait()


class Command(BaseCommand):
    help = 'Run a Celery worker that restarts on code changes. For development only.'

    def handle(self, *args, **options):
        self.stdout.write('Starting celery worker with autoreload...')
        autoreload.run_with_reloader(run_worker)
