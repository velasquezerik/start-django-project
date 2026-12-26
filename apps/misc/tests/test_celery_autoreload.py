import subprocess
import sys
from pathlib import Path

import pytest

from apps.misc.management.commands import celery_autoreload

SLEEP = 'import time; print("ready", flush=True); time.sleep(60)'
IGNORE_SIGTERM = 'import signal; signal.signal(signal.SIGTERM, signal.SIG_IGN); ' + SLEEP


@pytest.fixture
def start():
    processes = []

    def _start(code):
        process = subprocess.Popen([sys.executable, '-c', code], stdout=subprocess.PIPE)
        processes.append(process)
        process.stdout.readline()
        return process

    yield _start
    for process in processes:
        process.kill()
        process.wait()
        process.stdout.close()


def test_beat_schedule_is_in_a_private_folder(monkeypatch):
    started, exit_handlers = [], []

    class Worker:
        def __init__(self, command):
            folder = Path(command[command.index('--schedule') + 1]).parent
            started.append((folder, folder.stat().st_mode & 0o777))

        def wait(self):
            pass

    monkeypatch.setattr(celery_autoreload.subprocess, 'Popen', Worker)
    monkeypatch.setattr(celery_autoreload.atexit, 'register', lambda *handler: exit_handlers.append(handler))
    monkeypatch.setattr(celery_autoreload.celery_app.loader, 'import_default_modules', lambda: None)

    celery_autoreload.run_worker()
    celery_autoreload.run_worker()

    (first, mode), (second, _) = started
    assert first != second
    assert mode == 0o700
    for function, *args in exit_handlers:
        if not args:
            function()
    assert not first.exists() and not second.exists()


@pytest.mark.parametrize('code', [SLEEP, IGNORE_SIGTERM])
def test_stop_worker_stops_only_that_process(start, monkeypatch, code):
    monkeypatch.setattr(celery_autoreload, 'SHUTDOWN_TIMEOUT', 0.5)
    worker, other = start(code), start(SLEEP)

    celery_autoreload.stop_worker(worker)

    assert worker.poll() is not None
    assert other.poll() is None
