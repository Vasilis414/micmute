import json

import pytest

from micmute.backends import Backend, BackendError
from micmute.cli import main


class FakeBackend(Backend):
    name = "fake"

    def __init__(self, muted=False, stuck=False):
        self.muted = muted
        self.stuck = stuck
        self.changes = []

    def is_muted(self):
        return self.muted

    def set_muted(self, muted):
        self.changes.append(muted)
        if not self.stuck:
            self.muted = muted


@pytest.mark.parametrize(
    "command, before, after",
    [
        ("toggle", False, True),
        ("toggle", True, False),
        ("mute", False, True),
        ("mute", True, True),
        ("unmute", True, False),
        ("unmute", False, False),
    ],
)
def test_commands(capsys, command, before, after):
    backend = FakeBackend(before)
    assert main([command], lambda: backend) == 0
    assert backend.muted is after
    assert capsys.readouterr().out == ("muted\n" if after else "unmuted\n")


def test_status_changes_nothing(capsys):
    backend = FakeBackend(True)
    assert main(["status"], lambda: backend) == 0
    assert backend.changes == []
    assert capsys.readouterr().out == "muted\n"


@pytest.mark.parametrize("argv", [["status", "--json"], ["--json", "status"]])
def test_json(capsys, argv):
    assert main(argv, lambda: FakeBackend(True)) == 0
    assert json.loads(capsys.readouterr().out) == {"muted": True, "backend": "fake"}


def test_never_claims_success_when_the_state_did_not_change(capsys):
    assert main(["mute"], lambda: FakeBackend(False, stuck=True)) == 1
    captured = capsys.readouterr()
    assert captured.out == "" and "did not mute" in captured.err


def test_errors(capsys):
    def fail():
        raise BackendError("no microphone")

    assert main(["toggle"], fail) == 1
    assert capsys.readouterr().err == "micmute: error: no microphone\n"
    assert main(["toggle", "--json"], fail) == 1
    assert json.loads(capsys.readouterr().out) == {"error": "no microphone"}


def test_unknown_command_is_a_usage_error():
    with pytest.raises(SystemExit) as info:
        main(["explode"])
    assert info.value.code == 2


def test_failed_readback_after_mute_reports_error_as_json(capsys):
    class FailedReadback(FakeBackend):
        def is_muted(self):
            raise BackendError("microphone disconnected")

    backend = FailedReadback()
    assert main(["mute", "--json"], lambda: backend) == 1
    assert backend.changes == [True]
    captured = capsys.readouterr()
    assert json.loads(captured.out) == {"error": "microphone disconnected"}
    assert captured.err == ""
