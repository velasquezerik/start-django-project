import subprocess
import sys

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


@pytest.mark.parametrize('code', [SLEEP, IGNORE_SIGTERM])
def test_stop_worker_stops_only_that_process(start, monkeypatch, code):
    monkeypatch.setattr(celery_autoreload, 'SHUTDOWN_TIMEOUT', 0.5)
    worker, other = start(code), start(SLEEP)

    celery_autoreload.stop_worker(worker)

    assert worker.poll() is not None
    assert other.poll() is None
