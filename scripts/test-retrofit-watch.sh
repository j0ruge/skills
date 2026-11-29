#!/usr/bin/env bash

parent=$(cd -P -- /dev/shm && pwd -P) || {
    printf 'Não foi possível acessar /dev/shm para a suíte da retrofit-watch.\n' >&2
    exit 1
}

ancestor=$parent
while :; do
    if [[ -e ${ancestor%/}/.git ]]; then
        printf 'O temporário da suíte ficaria dentro de Git (%s).\n' "$ancestor" >&2
        exit 1
    fi
    [[ $ancestor == / ]] && break
    ancestor=${ancestor%/*}
    ancestor=${ancestor:-/}
done

cancel() {
    if [[ -n $! ]]; then
        kill -TERM -- "-$!" 2>/dev/null
        # Um TERM enviado antes de o filho preparar os sinais pode se perder.
        for _ in {1..10}; do
            kill -0 -- "-$!" 2>/dev/null || break
            sleep 0.1
        done
        if kill -0 -- "-$!" 2>/dev/null || kill -0 "$!" 2>/dev/null; then
            kill -KILL -- "-$!" 2>/dev/null || kill -KILL "$!" 2>/dev/null
        fi
        wait "$!" 2>/dev/null
        # O líder de threads pode virar zumbi sem que as demais tenham saído.
        local processes active scan_failures=0
        while :; do
            if processes=$(unset I_WANT_A_BROKEN_PS; PS_PERSONALITY=linux ps -eL -o pgid=,stat= 2>/dev/null) &&
                active=$(awk -v group="$!" '$1 == group && $2 !~ /^[ZX]/ { print 1; exit }' <<< "$processes" 2>/dev/null); then
                [[ -n $active ]] || break
                scan_failures=0
            elif (( ++scan_failures >= 50 )); then
                printf 'Confirmação da saída do grupo indisponível. Temporário preservado em %s.\n' "$tmp_dir" >&2
                tmp_dir=
                break
            fi
            sleep 0.01
        done
    fi
    exit "$1"
}
tmp_dir=
trap '[[ -z $tmp_dir ]] || rm -rf -- "$tmp_dir"' EXIT
trap 'cancel 129' HUP
trap 'cancel 130' INT
trap 'cancel 131' QUIT
trap 'cancel 143' TERM

# O Bash só executa o trap do lançador depois que a substituição entrega o caminho.
tmp_dir=$(trap '' HUP INT QUIT TERM; umask 077; mktemp -d -- "${parent%/}/retrofit-watch.XXXXXXXX") || {
    printf 'Não foi possível criar o temporário privado em %s.\n' "$parent" >&2
    exit 1
}

unset GIT_DIR GIT_WORK_TREE
export TMPDIR="$tmp_dir"
set -m
python3 -B -m unittest discover -s plugins/retrofit-watch/skills/retrofit-watch/tests -p 'test_*.py' -v &
wait "$!"
