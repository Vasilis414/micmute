_micmute() {
    local cur=${COMP_WORDS[COMP_CWORD]} word i
    local commands=(toggle mute unmute status)
    local options=(-h --help --version --completions)
    local json=--json
    COMPREPLY=()
    for ((i=1; i<COMP_CWORD; i++)); do
        case ${COMP_WORDS[i]} in
            mute|unmute|toggle|status) commands=() ;;
            --json) json= ;;
            --) options=(); json= ;;
            --completions)
                if ((i + 1 != COMP_CWORD)); then return 0; fi
                commands=(bash zsh fish)
                options=()
                json=
                ;;
            -h|--help|--version) return 0 ;;
        esac
    done
    for word in "${commands[@]}" "${options[@]}" "$json"; do
        if [[ -n $word && $word == "$cur"* ]]; then
            COMPREPLY+=("$word")
        fi
    done
}
complete -F _micmute micmute
