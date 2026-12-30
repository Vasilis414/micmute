# micmute

[![CI](https://github.com/Vasilis414/micmute/actions/workflows/ci.yml/badge.svg)](https://github.com/Vasilis414/micmute/actions/workflows/ci.yml)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
<!-- Enable after the first PyPI release:
[![PyPI](https://img.shields.io/pypi/v/micmute)](https://pypi.org/project/micmute/)
-->

Mute, unmute or toggle your default microphone with one command. Bind it to a
key, call it from a script, or show the state in your status bar.

```console
$ micmute toggle
muted
$ micmute status
muted
```

## Features

- The same four commands on Linux, macOS and Windows
- No dependencies beyond Python 3.9+
- Mutes the device itself, so it works for every app that uses the default microphone
- Checks the result: it only prints `muted` after the system confirms it
- `--json` output for scripts and status bars

## Install

With [pipx](https://pipx.pypa.io/) (recommended for command-line tools):

```sh
pipx install git+https://github.com/Vasilis414/micmute
```

Or with pip:

```sh
python -m pip install git+https://github.com/Vasilis414/micmute
```

## Usage

| Command | Effect |
| --- | --- |
| `micmute toggle` | Switch between muted and unmuted |
| `micmute mute` | Mute |
| `micmute unmute` | Unmute |
| `micmute status` | Print the current state, change nothing |

Every command prints the resulting state. Add `--json` for machine-readable output:

```console
$ micmute status --json
{"muted": false, "backend": "pactl"}
```

The exit code is `0` on success, `1` if the microphone could not be read or
changed, and `2` for wrong usage. With `--json`, failures print
`{"error": "..."}`.

### Shell completions

Run the line for your shell to enable completion in the current session:

```bash
# Bash
source <(micmute --completions bash)

# Zsh (after compinit)
source <(micmute --completions zsh)

# Fish
micmute --completions fish | source
```

Add the same line to your shell's startup file to load it automatically.
Generating the script and pressing Tab do not access the microphone.

### Bind it to a key

Sway or i3:

```
bindsym $mod+m exec micmute toggle
```

On GNOME, KDE, macOS (Shortcuts) and Windows, create a custom shortcut that runs
`micmute toggle`. Use the full path of the command if it is not found.

## How it works

| System | Method |
| --- | --- |
| Linux | `pactl` (PulseAudio 15+ or PipeWire), otherwise `wpctl` (WirePlumber) |
| macOS | Input volume through `osascript` |
| Windows | Core Audio endpoint mute, called directly through `ctypes` |

**Good to know**

- macOS offers no input mute switch to scripts, so muting sets the input volume
  to 0 and unmuting restores the previous level. Some external devices have no
  adjustable input volume; micmute reports an error for those.
- Only the default microphone is affected. An app set to use another device
  keeps recording from it.

## Contributing

Contributions are welcome, see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE) © 2026 Vasilis Papaspyrou
