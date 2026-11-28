---
missao: 20261128-retrofit-watch-fixture-duas-skills
fase: EXEC
status: done
sessao: 01a2244b-56f0-7cd2-bc72-b659856f2f76
data: 2026-11-28 19:42
gate: "Em 594effc, source .sdd/config.sh && unset GIT_DIR GIT_WORK_TREE && eval \"$TEST_CMD\" → adaptadores e catálogo válidos, 155 testes da loja (3 ignorados), 144 testes de retrofit-watch e validação de versões, rc 0. Em 594effc, PYTHONDONTWRITEBYTECODE=1 python3 plugins/retrofit-watch/skills/retrofit-watch/tests/test_auto_mode.py AutoStopTest.test_second_skill_of_the_same_plugin_is_recorded → 1 teste, OK, rc 0."
---

# Handoff — EXEC — Provar o modo manual quando o plugin carrega duas skills full

## TL;DR

A fixture agora dá identidades distintas às duas cargas de `codereview`.
O teste passou com as quatro asserções intactas. O TODO cita `d414305` e conserva as seis recorrências.
A suíte configurada ficou verde. QA deve repetir o teste isolado e conferir o registro.

## Estado do repo

- **Branch** `plan/loja-l3-duas-skills`, em trabalho local sobre `origin/main` (`6a29d7b`).
- **Último commit antes deste handoff** `594effc` `docs(todo): vincula o achado ao conserto da fixture`.
- **Working tree** limpa após os commits da fixture e do TODO, antes da atualização dos artefatos.
- **Suíte** `source .sdd/config.sh && unset GIT_DIR GIT_WORK_TREE && eval "$TEST_CMD"` → verde em `594effc`. 155 testes da loja (3 ignorados), 144 de retrofit-watch, adaptadores, catálogo e versões válidos.
- **E2E** Não há `E2E_CMD` configurado. O teste dirigido executou o Stop real com transcript sintético em diretório temporário.

## O que foi feito

- `d414305` — Troca o ID repetido por IDs distintos de mensagem e chamada nas duas cargas da fixture.
- `594effc` — Registra `RESOLVED by d414305` no item existente, com `RECURRED 6` integral.

## Artefatos

| Arquivo | O que contém |
|---|---|
| `checkpoint.md` | I1 em `done` com o hash da fixture. |
| `checkpoint-notas.md` | Resultado vermelho e verde e a condição de isolamento da suíte. |
| `TODO.md` | Resolução verificável e histórico do achado. |

## Boot da próxima fase

Leia `00-missao.md`, `01-plano.md` e `checkpoint.md`. Na raiz do checkout, com Python 3 e diretório temporário gravável, execute o mesmo teste dirigido. Não é necessário iniciar cliente, serviço ou ambiente externo.

`PYTHONDONTWRITEBYTECODE=1 python3 plugins/retrofit-watch/skills/retrofit-watch/tests/test_auto_mode.py AutoStopTest.test_second_skill_of_the_same_plugin_is_recorded`

O Check executou uma vez no vermelho em `addd6af` e listou só `coderabbit-pr`. No verde, o sensor exige `['coderabbit-pr', 'pr-review']` em `full:codereview`, `lista-manual`, a saída `self.today()` e nenhum diretório `auto`. Confira `git show d414305 -- plugins/retrofit-watch/skills/retrofit-watch/tests/test_auto_mode.py` e o item correspondente do `TODO.md`. Não houve mudança visível no produto nem na distribuição.

## Pendências / Decisions for a Human

- Nenhuma decisão necessária para QA.

## Riscos e não-feitos

- As três provas de distribuição nativa ficaram fora da suíte pelo filtro já configurado. Não houve publicação nem teste em cliente instalado.
- O item do TODO continua aberto com a resolução registrada. Sua remoção pós-merge não pertence a I1.

## Achados fora de escopo

- kit: O ambiente EXEC expõe `GIT_DIR` e `GIT_WORK_TREE` aos testes chamados pelo `TEST_CMD` em `.sdd/config.sh`. Os Git de fixture (por exemplo, `tests/test_anonymity_gate.py:53`) herdam esses destinos. A primeira rodada produziu 140 commits de teste na branch espelhada e criou o ref `base`. As referências afetadas foram restauradas antes de editar. A primeira rodada também alterou a configuração do Git espelhado, incluindo a autoria. As opções de teste foram removidas e os commits refeitos com a autoria original. A suíte ficou verde com as variáveis removidas só do ambiente de teste. Encaminhar ao kit o isolamento das variáveis nos subprocessos da suíte sem perder o espelho dos commits de EXEC.
