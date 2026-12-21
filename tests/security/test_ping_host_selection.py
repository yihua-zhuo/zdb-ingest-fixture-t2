import subprocess
from types import SimpleNamespace

from app import app


def test_ping_does_not_pass_caller_selected_host_to_ping(monkeypatch):
    invocations = []

    def fake_run(command, **kwargs):
        invocations.append(command)
        return SimpleNamespace(stdout="stubbed ping output")

    monkeypatch.setattr(subprocess, "run", fake_run)

    app.test_client().get("/ping", query_string={"host": "marker.invalid"})

    assert all(
        "marker.invalid" not in str(command) for command in invocations
    ), "caller-selected host was passed to ping"
