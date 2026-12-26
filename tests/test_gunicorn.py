import runpy
from pathlib import Path

import pytest
from django.conf import settings

CONFIG = Path(settings.BASE_DIR) / 'gunicorn.conf.py'


@pytest.mark.parametrize(('port', 'expected'), [(None, '8000'), ('', '8000'), ('5000', '5000')])
def test_bind_follows_port(monkeypatch, port, expected):
    monkeypatch.delenv('PORT', raising=False)
    if port is not None:
        monkeypatch.setenv('PORT', port)

    assert runpy.run_path(str(CONFIG))['bind'] == f'0.0.0.0:{expected}'
