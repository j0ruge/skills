---
missao: 20261128-retrofit-watch-fixture-duas-skills
fase: QA
status: skipped
sessao: 01a22454-619b-7c10-b4a1-165b644d69de
data: 2026-11-28 19:47
gate: Em `81ef005`, `git diff origin/main...HEAD --stat` e a leitura do diff confirmaram que só mudaram a fixture de teste, o TODO e os documentos da missão. `env -u GIT_DIR -u GIT_WORK_TREE PYTHONDONTWRITEBYTECODE=1 python3 plugins/retrofit-watch/skills/retrofit-watch/tests/test_auto_mode.py AutoStopTest.test_second_skill_of_the_same_plugin_is_recorded` retornou 0, com `Ran 1 test` e `OK`. `env -u GIT_DIR -u GIT_WORK_TREE PYTHONDONTWRITEBYTECODE=1 bash -c 'set -e; . .sdd/config.sh; bash -c "$TEST_CMD"'` retornou 0, com 155 testes (3 ignorados), 144 testes e `All checks passed.`.
---

# Handoff — QA — Provar o modo manual quando o plugin carrega duas skills full

> Escrito no fim de cada fase. A próxima fase é uma **sessão nova sem memória**: se algo que ela
> precisa saber não está aqui (ou nos artefatos linkados), está perdido.

## TL;DR

QA `skipped`. O diff só muda a fixture, o TODO e os documentos da missão, sem alterar produto ou distribuição.
O teste dirigido e a suíte configurada passaram. O TODO continua apontando para `d414305` e conserva as seis recorrências.
Não houve jornada de produto, achado novo, spec, incremento de fix ou decisão para o humano.

## Estado do repo

- **Branch:** `plan/loja-l3-duas-skills` — sem upstream configurado e quatro commits à frente da referência local `origin/main` (`6a29d7b`) antes do handoff.
- **Último commit verificado:** `81ef005` — encerra a execução da prova de duas skills.
- **Working tree:** limpa antes da gravação deste handoff.
- **Suíte:** `env -u GIT_DIR -u GIT_WORK_TREE PYTHONDONTWRITEBYTECODE=1 bash -c 'set -e; . .sdd/config.sh; bash -c "$TEST_CMD"'` em `81ef005` retornou 0. Adaptadores e catálogo válidos, 155 testes da loja com 3 ignorados e 144 testes da retrofit-watch com `OK`. O validador encerrou com `All checks passed.`.
- **E2E:** não executado, pois o diff não altera nenhuma jornada de produto.

## O que foi feito

- `d414305` — o teste passou a usar pares distintos de ID de mensagem e ID de chamada para `coderabbit-pr` e `pr-review`. As quatro asserções são idênticas às da base.
- `594effc` — o item existente em `TODO.md:214` recebeu `RESOLVED by d414305`. A âncora ainda aponta para o método na linha 203 e a linha `RECURRED 6` foi preservada byte a byte.
- Em `81ef005`, o teste dirigido confirmou, no mesmo método, `['coderabbit-pr', 'pr-review']` em `full:codereview`, a razão `lista-manual`, a saída igual a `self.today()` e a ausência do diretório `auto`.
- A comparação com `origin/main` mostrou apenas a fixture, o TODO e os arquivos em `docs/handoffs/20261128-retrofit-watch-fixture-duas-skills/`. Nenhum hook de produto, catálogo ou arquivo de distribuição mudou.

## Artefatos

| Arquivo | O que contém |
|---|---|
| `plugins/retrofit-watch/skills/retrofit-watch/tests/test_auto_mode.py:203` | Teste existente do Stop com duas cargas identificadas e as quatro asserções preservadas. |
| `TODO.md:214` | Hash da correção e seis recorrências conservadas. |
| `checkpoint.md` | I1 continua `done` em `d414305`, sem incrementos de fix. |

Nenhum relatório de jornada, spec E2E ou registro de bug novo.

## Boot da próxima fase

Leia `00-missao.md`, `01-plano.md` e `checkpoint.md`. Para conferir o escopo em REVIEW, rode o comando abaixo e compare o método com a base. Em `TODO.md:214`, confira que o hash é o da fixture, não o do registro, e que a linha `RECURRED 6` continua intacta.

`git show d414305 -- plugins/retrofit-watch/skills/retrofit-watch/tests/test_auto_mode.py`

O comando dirigido registrado em `gate:` é a prova comportamental. A suíte configurada não descobre `test_auto_mode.py`, por isso essa medição foi feita em separado.

## Pendências / Decisions for a Human

Nenhuma.

## Riscos e não-feitos

- Não foram executados os três testes de distribuição nativa, ignorados por `SKILLS_SKIP_NATIVE_DISTRIBUTION=1` na suíte configurada.
- Nenhum cliente ou serviço externo foi iniciado. A verificação do Stop usou o transcript sintético esperado pelo plano.

## Achados fora de escopo

Nenhum achado novo.
