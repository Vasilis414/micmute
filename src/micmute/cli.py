"""Command-line interface."""

from __future__ import annotations

import argparse
import json
import sys
from importlib import resources
from typing import Callable, Optional, Sequence

from micmute import __version__
from micmute.backends import Backend, BackendError, select_backend


class PrintCompletions(argparse.Action):
    """Emit the requested shell script before a command or backend is needed."""

    def __call__(self, parser, namespace, values, option_string=None):
        script = resources.files("micmute").joinpath("completions").joinpath(f"micmute.{values}")
        print(script.read_text(encoding="utf-8"), end="")
        parser.exit()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="micmute",
        description="Mute, unmute or toggle the default microphone.",
    )
    parser.add_argument(
        "command",
        choices=("toggle", "mute", "unmute", "status"),
        help="what to do with the default microphone",
    )
    parser.add_argument("--json", action="store_true", help="print machine-readable output")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument(
        "--completions",
        action=PrintCompletions,
        choices=("bash", "zsh", "fish"),
        help="print a shell completion script and exit",
    )
    return parser


def execute(command: str, backend: Backend) -> bool:
    """Carry out ``command`` and return the resulting mute state."""
    if command == "status":
        return backend.is_muted()
    wanted = not backend.is_muted() if command == "toggle" else command == "mute"
    backend.set_muted(wanted)
    # Ask the system again instead of assuming: a wrong "muted" is costly.
    if backend.is_muted() != wanted:
        raise BackendError(f"the microphone did not {'mute' if wanted else 'unmute'}")
    return wanted


def main(
    argv: Optional[Sequence[str]] = None,
    get_backend: Callable[[], Backend] = select_backend,
) -> int:
    args = build_parser().parse_args(argv)
    try:
        backend = get_backend()
        muted = execute(args.command, backend)
    except BackendError as exc:
        if args.json:
            print(json.dumps({"error": str(exc)}))
        else:
            print(f"micmute: error: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps({"muted": muted, "backend": backend.name}))
    else:
        print("muted" if muted else "unmuted")
    return 0
