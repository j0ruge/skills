---
missao: 20261128-retrofit-watch-temporario-codex
fase: DOCS
status: done
sessao: 01a22564-c933-7261-b723-f3cf309c5e35
data: 2026-11-29 00:55
gate: >-
  Em 31550a3, `test -e /tmp/.git && TMPDIR=/tmp bash scripts/test-retrofit-watch.sh`
  retornou 0 com 658 testes sem pulos, incluindo colheita e fixture de duas skills.
  `env -u GIT_DIR -u GIT_WORK_TREE bash -c 'source .sdd/config.sh; eval "$TEST_CMD"'`
  retornou 0, com 155 testes da loja (3 pulos previstos), 144 de atribuição e validação de versões.
  `PYTHONPATH=tests/launcher python3 -B -m unittest test_retrofit_watch_launcher`
  retornou 0 com 19 testes. `bash -n scripts/test-retrofit-watch.sh` e
  `shellcheck scripts/test-retrofit-watch.sh` retornaram 0. A documentação e a entrada K8 estão no commit 23a0b42.
---

# Handoff — DOCS — Suíte ampla da retrofit-watch no sandbox Codex

## TL;DR

O README aponta para o comando da suíte ampla. O guia da campanha explica o isolamento, a limpeza e quando o temporário é preservado.
A descoberta rodou 658 testes sem pulos no sandbox, e as 19 sondas do lançador passaram. O Kaizen registra o antes e o depois.
Para a fase PR, use o checklist abaixo e o aceite da revisão final em `40-review-r6.md`.

## Estado do repo

- **Branch:** `plan/loja-l4-temporario-codex`, sem upstream configurado no Git privado. Base integrada verificada em `7ea8e8a` (`origin/main` local).
- **Último commit:** `23a0b42` `Documenta como repetir e cancelar a suíte ampla da retrofit-watch`, commit de documentação anterior a este handoff.
- **Working tree:** limpa no início das provas e após o commit da documentação, antes deste handoff e da nota.
- **Suíte:** `env -u GIT_DIR -u GIT_WORK_TREE bash -c 'source .sdd/config.sh; eval "$TEST_CMD"'` em `31550a3` → rc 0, 155 testes da loja com 3 pulos previstos, 144 testes de atribuição sem pulos e `All checks passed.`
- **E2E:** sem `E2E_CMD` configurado. A jornada de terminal `test -e /tmp/.git && TMPDIR=/tmp bash scripts/test-retrofit-watch.sh` em `31550a3` retornou 0.

A jornada de terminal registrou:

```text
test_second_skill_of_the_same_plugin_is_recorded (test_auto_mode.AutoStopTest.test_second_skill_of_the_same_plugin_is_recorded) ... ok
test_write_harvest_is_private_and_outside_repos (test_auto_store.HarvestTest.test_write_harvest_is_private_and_outside_repos) ... ok
Ran 658 tests in 298.720s
OK
```

## O que foi feito

- `23a0b42` — mantém o comando e o link no README e concentra a operação na campanha. Documenta a preparação, a preservação do resultado do Python e a exceção de limpeza de R6.
- `23a0b42` — registra a medição antes/depois no `KAIZEN_LOG.md` e a recorrência do histórico extenso da tabela de plugins no item já aberto no `TODO.md`.
- `ebd8642` e `a96b268` — preservados os registros anteriores da resolução do temporário e das duas recorrências históricas. `bash /home/joruge/.wt/sdd-kit-8a56249/tests/check-todo.sh --check TODO.md --baseline 7ea8e8a` passou com o conteúdo de `23a0b42`.

## Artefatos

| Arquivo | O que contém |
|---|---|
| `README.md` | Comando sob demanda e link para a operação. |
| `docs/campaigns/20261125-loja-skills/campaign.md` | Pré-requisitos, códigos de saída, cancelamento e sondas dirigidas. |
| `KAIZEN_LOG.md` | Medição e padronização de L4. |
| `TODO.md` | Resolução pendente de pós-merge e recorrências sem duplicatas. |

## Checklist de divergências (drift)

| Área alterada | Documento correspondente | Status | Evidência |
|---|---|---|---|
| `scripts/test-retrofit-watch.sh` — execução e isolamento | `README.md`, `docs/campaigns/20261125-loja-skills/campaign.md` | ✅ | Comando, pai temporário fixo e isolamento do Git herdado conferidos com o lançador e documentados em `23a0b42`. |
| `scripts/test-retrofit-watch.sh` — cancelamento e limpeza de I1 a R6 | `docs/campaigns/20261125-loja-skills/campaign.md` | ✅ | Preservação após falhas consecutivas da consulta e limites da limpeza documentados em `23a0b42`. |
| `tests/launcher/test_retrofit_watch_launcher.py` | `docs/campaigns/20261125-loja-skills/campaign.md` | ✅ | Comando separado para as 19 sondas dirigidas conferido em `31550a3` e registrado em `23a0b42`. |
| Medição de isolamento e descoberta ampla | `KAIZEN_LOG.md` | ✅ | Entrada própria da missão, com antes, depois e padronização, em `23a0b42`. |
| Resolução do temporário e recorrências | `TODO.md` | ✅ | Resolução e Git herdado em `ebd8642`, rastreabilidade em `a96b268`, divisão do README em `23a0b42`. |
| Planejamento e aceite de L4 — `00-missao.md`, `01-plano.md`, `plan-approval.md` | — | n/a | São registros históricos do escopo, base integrada e aceite. A receita viva está na campanha. |
| Evidências de EXEC, QA e REVIEW — `20-handoff-exec.md`, `30-handoff-qa.md`, `40-review-r1.md` a `40-review-r6.md` | — | n/a | Cada relato se refere ao candidato da sua rodada. A nota A de R6 encerra a revisão e não altera a instrução de uso. |
| Incrementos e notas — `checkpoint.md`, `checkpoint-notas.md` | — | n/a | Os Checks registram a comprovação de I1 e R1–R6. Não há incremento de código em DOCS. |
| Convenções, glossário e arquitetura | `CLAUDE.md`, `CONTEXT.md`, `docs/adr/0001-retrofit-lean-publicacao.md` | n/a | O lançador local não muda convenção geral, termo de domínio ou a decisão de publicação do clone dedicado. |
| Distribuição da retrofit-watch e gate configurado | `plugins/retrofit-watch/CHANGELOG.md` | n/a | Não é uma mudança do plugin instalado. `git diff --exit-code 7ea8e8a HEAD -- plugins/retrofit-watch .sdd/config.sh` fica vazio. |

## Boot da próxima fase

Leia `00-missao.md`, `01-plano.md`, `checkpoint.md`, este arquivo e a revisão final
`40-review-r6.md`. Use `git diff --stat 7ea8e8a HEAD` para delimitar L4 em relação a L3
e confirme a ref da base antes da publicação. O PR descreve uma ferramenta de manutenção sob demanda.
O `TEST_CMD` continua limitado como antes. Para repetir a prova ampla no sandbox, use o comando
de E2E acima e confira as duas linhas críticas, a contagem e o código de saída.

## Pendências / Decisions for a Human

Nenhuma decisão nova. A retirada do achado resolvido do TODO pertence ao pós-merge.

## Riscos e não-feitos

- O lançador usa `/dev/shm` gravável e fora de Git. Se não confirmar a saída do grupo, preserva o temporário e informa o caminho em stderr.
- As três provas da loja que pedem Bubblewrap aninhado continuam fora do sandbox. Não houve mudança em plugin, versão, configuração ou distribuição.
- O histórico da tabela de plugins não foi reorganizado neste lote.

## Achados fora de escopo

- O histórico extenso da tabela de plugins continua em `TODO.md` sob **Separar o histórico de releases da tabela de plugins no README**. A missão foi acrescentada à linha `RECURRED`.

## Entradas do TODO conferidas

- **A suíte ampla da retrofit-watch precisa de um temporário fora de Git** — âncora em `_harvest_dir` e `RESOLVED by 68b1ffa` válidos. Mantida até a integração.
- **A receita histórica de suíte do plano herda o Git privado do runner** — recorrência em `ebd8642`, com evidência no [handoff de execução](20-handoff-exec.md#achados-fora-de-escopo).
- **Medições históricas da atribuição sem saída preservada** — recorrência em `a96b268`, com evidência na [revisão R3](40-review-r3.md#achados-fora-de-escopo).
- **Separar o histórico de releases da tabela de plugins no README** — âncora `Available Plugins` mantida no README e proposta de divisão preservada no item existente.
