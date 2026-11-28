---
missao: 20261128-retrofit-watch-fixture-duas-skills
fase: DOCS
status: done
sessao: 01a22460-3975-7883-8c94-43a2a61b608f
data: 2026-11-28 19:59
gate: "Em fc39e10, env -u GIT_DIR -u GIT_WORK_TREE PYTHONDONTWRITEBYTECODE=1 bash -c 'set -e; . .sdd/config.sh; bash -c \"$TEST_CMD\"; python3 plugins/retrofit-watch/skills/retrofit-watch/tests/test_auto_mode.py AutoStopTest.test_second_skill_of_the_same_plugin_is_recorded' → rc 0. Adaptadores, catálogo e versões válidos, 155 testes da loja (3 ignorados), 144 testes de retrofit-watch e 1 teste dirigido. Em fc39e10, bash /home/joruge/.wt/sdd-kit-8a56249/tests/check-todo.sh --check TODO.md → rc 0, 39 itens com âncoras válidas."
---

# Handoff — DOCS — Provar o modo manual quando o plugin carrega duas skills full

## TL;DR

A fixture agora representa duas chamadas distintas, sem alterar o comportamento do produto.
A documentação de uso continua válida. A correção e as seis recorrências estão registradas no TODO.
A suíte configurada, o teste dirigido e a checagem do TODO passaram. A próxima fase é PR.

## Estado do repo

- **Branch** `plan/loja-l3-duas-skills`, seis commits à frente da referência local `origin/main` (`6a29d7b`) antes deste handoff.
- **Último commit verificado** `fc39e10` — encerra a revisão com a prova manual reproduzida.
- **Working tree** limpa antes da gravação dos artefatos desta fase.
- **Suíte** `env -u GIT_DIR -u GIT_WORK_TREE PYTHONDONTWRITEBYTECODE=1 bash -c 'set -e; . .sdd/config.sh; bash -c "$TEST_CMD"; python3 plugins/retrofit-watch/skills/retrofit-watch/tests/test_auto_mode.py AutoStopTest.test_second_skill_of_the_same_plugin_is_recorded'` → verde em `fc39e10`, com 155 testes da loja (3 ignorados), 144 de retrofit-watch e um teste dirigido. Adaptadores, catálogo e versões válidos.
- **E2E** não executado. O diff não altera jornada de produto. O teste dirigido exercitou o Stop com um transcript sintético.

## O que foi feito

- `d414305` — distingue as cargas de `coderabbit-pr` e `pr-review` pelos IDs de chamada e mensagem. As quatro asserções do teste continuam intactas.
- `594effc` — vincula a resolução no TODO à correção da fixture e conserva as seis recorrências.
- `fc39e10` — registra no TODO a redação histórica desatualizada nas pendências do plano para triagem separada.

## Artefatos

| Arquivo | O que contém |
|---|---|
| `45-docs.md` | Checklist de divergências e verificação dos itens do TODO. |
| `TODO.md` | Resolução verificável da fixture e achado documental separado. |
| `checkpoint.md` | I1 em `done` e nenhum incremento de conserto. |

## Boot da próxima fase

Leia `00-missao.md`, `checkpoint.md` e este handoff antes de preparar o PR. Confira a mudança funcional com `git show d414305 -- plugins/retrofit-watch/skills/retrofit-watch/tests/test_auto_mode.py`. O teste exige as duas skills na ordem esperada, a razão `lista-manual`, a saída manual e a ausência do diretório `auto`. Use a referência local `origin/main` para a comparação e preserve o registro de resolução no TODO até o merge.

## Pendências para o humano

Nenhuma decisão pendente para esta missão.

## Riscos e não-feitos

- As três provas de distribuição nativa ficaram fora da suíte pela configuração existente.
- O registro resolvido segue aberto no TODO até o merge. Não houve alteração de produto, catálogo, versão ou publicação.

## Achados fora de escopo

- Redação de aceite e teste vermelho na seção de pendências da missão → `TODO.md` › Documentação da loja. O achado histórico não reabre o aceite.

## Drift checklist

| Área tocada pelo diff | Documento correspondente | Status | Evidência |
|---|---|---|---|
| Fixture `plugins/retrofit-watch/skills/retrofit-watch/tests/test_auto_mode.py` | `docs/superpowers/plans/2026-11-23-retrofit-watch-modo-autonomo.md` | n/a | O plano já prevê as duas skills e a razão `lista-manual`. Só os IDs das cargas sintéticas mudaram em `d414305`. |
| Instalação, uso e distribuição da retrofit-watch | `README.md`, `plugins/retrofit-watch/CHANGELOG.md`, `plugins/retrofit-watch/skills/retrofit-watch/references/modo-autonomo.md` | n/a | Nenhum hook, comando, configuração, versão ou pacote mudou. A descrição do modo manual continua válida. |
| Convenções, vocabulário e arquitetura | `CLAUDE.md`, `CONTEXT.md`, `docs/adr/0001-retrofit-lean-publicacao.md`, `docs/retrofit-watch/clone-dedicado.md` | n/a | O teste reaproveita o helper existente, sem definir convenção, termo ou decisão arquitetural. O clone dedicado não é exercitado por esta fixture. |
| Resolução do achado da fixture | `TODO.md` | ✅ | `594effc` registra `RESOLVED by d414305` e mantém a linha `RECURRED 6` idêntica à base. |
| Achado documental de REVIEW | `TODO.md` | ✅ | `fc39e10` registra o achado em Documentação da loja, com âncora e fonte válidas. A triagem não altera o registro histórico da missão. |
| Planejamento, aceite e execução | `00-missao.md`, `01-plano.md`, `plan-approval.md`, `checkpoint.md`, `20-handoff-exec.md`, `checkpoint-notas.md` | ✅ | `addd6af` registra plano e aceite. `81ef005` registra a prova e I1 em `done`. A redação antiga das pendências foi triada em `fc39e10`. |
| QA e REVIEW | `30-handoff-qa.md`, `40-review-r1.md` | ✅ | `13333c4` documenta QA `skipped` por não haver jornada alterada. `fc39e10` encerra a revisão sem incremento de conserto. |
| Registro de melhoria | `KAIZEN_LOG.md` | n/a | A missão declara `kaizen_log: skipped`. A evidência e o histórico da fixture ficam no teste, no checkpoint e no item do TODO, conforme o aceite. |

## Achados do TODO conferidos

- **A fixture de duas skills full do mesmo plugin já falha na base** — a âncora continua apontando para o teste, o hash resolve para o commit da fixture e a linha com as seis recorrências é idêntica à da base.
- **As pendências da missão de duas skills ainda descrevem um aceite em aberto** — item único na seção aberta, com âncora em `00-missao.md`, motivo, direção, fonte no handoff de REVIEW e autoria datada. Mantido para triagem.
