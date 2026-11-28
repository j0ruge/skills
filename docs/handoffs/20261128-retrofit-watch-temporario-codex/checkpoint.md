---
missao: 20261128-retrofit-watch-temporario-codex
atualizado: 2026-11-28 20:27
---

# Checkpoint — Suíte ampla da retrofit-watch no sandbox Codex

| ID | Incremento | Check (comando → esperado) | Status | Commit |
|---|---|---|---|---|
| I1 | Isolar o temporário da suíte ampla | `export TMPDIR=/tmp PYTHONPATH=plugins/retrofit-watch/skills/retrofit-watch/scripts; python3() { command python3 -B -c 'import os, rw_store; from types import SimpleNamespace; p=rw_store._harvest_dir(SimpleNamespace(data_dir=os.environ["TMPDIR"])); assert p.parent.as_posix()=="/dev/shm" and (p.stat().st_mode & 0o777)==0o700; print(p)'; }; export -f python3; run=(python3 -B -m unittest discover -s plugins/retrofit-watch/skills/retrofit-watch/tests -p 'test_*.py' -v); if [[ -f scripts/test-retrofit-watch.sh ]]; then run=(bash scripts/test-retrofit-watch.sh); fi; p=$("${run[@]}"); rc=$?; if ((rc)); then echo "probe_rc=$rc"; elif [[ $p == /dev/shm/?* && ! -e $p ]]; then echo isolated; else echo invalid; fi` → `isolated` | done | 68b1ffa |

## Incrementos de fix (QA e REVIEW)

As fases QA e REVIEW acrescentam `F<n>` e `R<n>` à tabela quando aplicável. As notas de execução ficam em `checkpoint-notas.md`.
