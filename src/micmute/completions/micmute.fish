complete -c micmute -f
complete -c micmute -s h -l help -d 'Show help and exit'
complete -c micmute -l version -d 'Show version and exit'
complete -c micmute -l completions -x -a 'bash zsh fish' -d 'Print completions and exit'
complete -c micmute -l json -d 'Print machine-readable output'
complete -c micmute -n 'not __fish_seen_subcommand_from toggle mute unmute status' -a 'toggle mute unmute status'
