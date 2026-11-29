---
missao: 20261128-retrofit-watch-temporario-codex
fase: QA
status: done
sessao: 01a2247d-9132-7043-b8d2-d149835bb0b9
data: 2026-11-28 20:36
gate: Em `26a6b35`, `test -e /tmp/.git && TMPDIR=/tmp bash scripts/test-retrofit-watch.sh` retornou 0 com `Ran 658 tests in 297.710s`, `OK` sem pulos e colheita e fixture de L3 com `ok`. `env -u GIT_DIR -u GIT_WORK_TREE bash -c 'source .sdd/config.sh; eval "$TEST_CMD"'` retornou 0 com `Ran 155 tests in 8.507s`, `OK (skipped=3)`, `Ran 144 tests in 61.346s`, `OK` e `All checks passed.`
---

# Handoff — QA — Suíte ampla da retrofit-watch no sandbox Codex

> Escrito no fim de cada fase. A próxima fase é uma **sessão nova sem memória**: se algo que ela
> precisa saber não está aqui (ou nos artefatos linkados), está perdido.

## TL;DR

Uma jornada de manutenção validada no sandbox Codex, com 658 testes e nenhum pulo.
Nenhum achado novo confirmado, nenhuma spec nova, nenhum incremento de fix e nenhuma decisão para o humano.

## Estado do repo

- **Branch:** `plan/loja-l4-temporario-codex`, sem upstream configurado no Git privado da sessão.
- **Último commit:** `26a6b35` `docs(sdd): encerra a execução com a descoberta ampla verde`, HEAD das provas antes deste handoff.
- **Working tree:** limpa antes de escrever este handoff.
- **Suíte:** `env -u GIT_DIR -u GIT_WORK_TREE bash -c 'source .sdd/config.sh; eval "$TEST_CMD"'` → rc 0. A suíte da loja reportou 155 testes com 3 pulos e a de atribuição reportou 144 sem pulos. O validador encerrou com `All checks passed.`
- **E2E:** sem `E2E_CMD` ou `APP_URL`. A jornada de terminal `test -e /tmp/.git && TMPDIR=/tmp bash scripts/test-retrofit-watch.sh` concluiu com `Ran 658 tests in 297.710s`, `OK` e rc 0.

## O que foi feito

- `26a6b35` — Repeti a descoberta ampla da raiz, com `/tmp/.git` presente, `TMPDIR=/tmp` e Git privado herdado. A saída registrou `test_write_harvest_is_private_and_outside_repos ... ok` e `test_second_skill_of_the_same_plugin_is_recorded ... ok`.
- `26a6b35` — O Check de I1 imprimiu exatamente `isolated`. A prova de **Green** confirmou o filho direto com modo `0700`, o desarme de `GIT_DIR` e `GIT_WORK_TREE`, a remoção do filho e a preservação byte a byte de stdout e stderr com rc 37.
- `26a6b35` — Na mesma entrada, sondas com `pwd` apontando para `/tmp` e com `mktemp` devolvendo erro confirmaram rc 1 e diagnóstico em stderr antes de chamar o Python. Um `SIGTERM` no grupo de uma sonda do lançador retornou 143 e removeu o filho.

## Artefatos

| Arquivo | O que contém |
|---|---|
| `docs/handoffs/20261128-retrofit-watch-temporario-codex/30-handoff-qa.md` | Resultado da jornada de terminal e do gate configurado. |
| `docs/handoffs/20261128-retrofit-watch-temporario-codex/checkpoint.md` | Check reproduzível e incremento I1 em `done` no commit `68b1ffa`. |
| `docs/handoffs/20261128-retrofit-watch-temporario-codex/01-plano.md` | Prova **Green** de propagação do código 37 e dos dois fluxos. |

Sem registro novo de bug, spec ou relatório de navegador.

## Boot da próxima fase

Para REVIEW, leia `00-missao.md`, `01-plano.md` e `checkpoint.md` deste diretório. Use `7ea8e8a`, base integrada com L3, para revisar a jornada de manutenção.

```bash
git diff 7ea8e8a...HEAD -- scripts/test-retrofit-watch.sh README.md docs/campaigns/20261125-loja-skills/campaign.md
git diff --exit-code 7ea8e8a...HEAD -- plugins/retrofit-watch .sdd/config.sh
test -e /tmp/.git && TMPDIR=/tmp bash scripts/test-retrofit-watch.sh
```

O segundo comando não apontou mudanças em produção nem no gate configurado. Os sensores existentes de colheita e da fixture de L3 rodaram na descoberta ampla. Para repetir o gate com o Git privado herdado, use o comando registrado em **Suíte**.

## Pendências / Decisions for a Human

Nenhuma.

## Riscos e não-feitos

- As três provas de distribuição nativa ficaram puladas no gate configurado, conforme a restrição de Bubblewrap aninhado do sandbox.
- A prova de interrupção cobriu `SIGTERM` no grupo do lançador com uma sonda no lugar da suíte. A jornada real terminou normalmente.
- O validador emitiu três avisos não bloqueantes em arquivos inalterados pela missão. Eram sobre orçamento de texto em `codereview` e campos de metadados em `release` e `ticket`. Não houve falha associada observada na jornada.

## Achados fora de escopo

Nenhum achado novo confirmado que exigisse registro no `TODO.md`.
