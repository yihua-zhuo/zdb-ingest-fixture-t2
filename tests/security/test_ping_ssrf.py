import subprocess
from unittest.mock import patch

from app import app


def test_ping_does_not_probe_the_caller_selected_host():
    selected_host = 'localhost'
    completed = subprocess.CompletedProcess(
        args=[], returncode=0, stdout='probe complete', stderr=''
    )

    with patch('subprocess.run', return_value=completed) as run:
        response = app.test_client().get(
            '/ping', query_string={'host': selected_host}
        )

    assert response.status_code < 500
    call = run.call_args
    assert call is None or selected_host not in call.args[0], (
        'caller-selected host was passed to ping'
    )
