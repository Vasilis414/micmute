_micmute() {
    _arguments \
        '(- *)'{-h,--help}'[Show help and exit]' \
        '(- *)--version[Show version and exit]' \
        '(- *)--completions[Print completions and exit]:shell:(bash zsh fish)' \
        '--json[Print machine-readable output]' \
        '1:command:(toggle mute unmute status)'
}
compdef _micmute micmute
