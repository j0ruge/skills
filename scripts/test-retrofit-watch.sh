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

tmp_dir=$(umask 077; mktemp -d -- "${parent%/}/retrofit-watch.XXXXXXXX") || {
    printf 'Não foi possível criar o temporário privado em %s.\n' "$parent" >&2
    exit 1
}
trap 'rm -rf -- "$tmp_dir"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 131' QUIT
trap 'exit 143' TERM

unset GIT_DIR GIT_WORK_TREE
export TMPDIR="$tmp_dir"
python3 -B -m unittest discover -s plugins/retrofit-watch/skills/retrofit-watch/tests -p 'test_*.py' -v
