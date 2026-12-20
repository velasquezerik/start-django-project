import atexit
import subprocess
import sys

from django.core.management.base import BaseCommand
from django.utils import autoreload

from conf import celery_app

WORKER_COMMAND = [sys.executable, '-m', 'celery', '-A', 'conf', 'worker', '-l', 'info']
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
    worker = subprocess.Popen(WORKER_COMMAND)
    # A reload exits this process: stop the worker it started, and only that one
    atexit.register(stop_worker, worker)
    worker.wait()


class Command(BaseCommand):
    help = 'Run a Celery worker that restarts on code changes. For development only.'

    def handle(self, *args, **options):
        self.stdout.write('Starting celery worker with autoreload...')
        autoreload.run_with_reloader(run_worker)
