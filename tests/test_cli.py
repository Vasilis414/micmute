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


@pytest.mark.parametrize(
    "shell, registration",
    [
        ("bash", "complete -F _micmute micmute"),
        ("zsh", "compdef _micmute micmute"),
        ("fish", "complete -c micmute"),
    ],
)
def test_completions_without_backend(capsys, shell, registration):
    with pytest.raises(SystemExit) as info:
        main(["--completions", shell], lambda: pytest.fail("selected an audio backend"))
    assert info.value.code == 0
    captured = capsys.readouterr()
    assert not captured.err
    assert registration in captured.out
    for word in ("mute", "unmute", "toggle", "status", "json", "completions"):
        assert word in captured.out


def test_unknown_completion_shell_is_a_usage_error(capsys):
    with pytest.raises(SystemExit) as info:
        main(["--completions", "unknown"], lambda: pytest.fail("selected an audio backend"))
    assert info.value.code == 2
    assert not capsys.readouterr().out
