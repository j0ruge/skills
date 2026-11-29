---
missao: 20261128-retrofit-watch-temporario-codex
fase: REVIEW
rodada: 1
status: done
sessao: 01a22485-7139-7011-b125-ddecab00e70f
data: 2026-11-28 20:44
gate: >-
  Em 04657b18f2b03172506aae791d6ea4925e967228, `env -u GIT_DIR -u GIT_WORK_TREE bash -c 'source .sdd/config.sh; eval "$TEST_CMD"'` retornou 0. Adaptadores e catálogo válidos, 155 testes da loja (3 pulos previstos), 144 de atribuição sem pulos e All checks passed na validação.
  `test -e /tmp/.git && TMPDIR=/tmp bash scripts/test-retrofit-watch.sh` retornou 0, Ran 658 tests in 304.161s, OK, sem pulos. A árvore estava limpa antes dos artefatos da rodada.
  A rodada não fecha. Error Handling e Test Coverage ficam em B após reproduzir #1 e #2. R1 pendente.
reviewed_head: 04657b18f2b03172506aae791d6ea4925e967228
---

# Review — rodada r1 — Suíte ampla da retrofit-watch no sandbox Codex

## TL;DR

Revisão completa de `7ea8e8a...04657b18f2b03172506aae791d6ea4925e967228`. O gate configurado passou e a descoberta ampla executou 658 testes sem pulos.
Dois achados MEDIUM de cancelamento reproduzidos, agrupados em `R1`. Nota geral B. Nenhuma alteração de código ou de configuração.

## Nota da rodada

### 🛑 Secrets Detection

**Status** `PASS`, zero ocorrências. A varredura do diff com regex e Gitleaks cobriu 11 arquivos e 397 linhas adicionadas, sem erros.

A revisão examinou um lançador Bash e nove documentos em cinco commits. As notas de execução foram consideradas somente pela cauda fornecida no boot.

### Resumo Zen e verificação técnica

O lançador tem fluxo curto, expansão de caminhos entre aspas e saídas explícitas nas falhas de preparação. `bash -n scripts/test-retrofit-watch.sh` e `shellcheck scripts/test-retrofit-watch.sh` (0.10.0) retornaram 0. O problema está no ciclo de vida dos sinais, não na seleção dos testes, nos tipos ou em dependências novas.

| Categoria | CRITICAL | HIGH | MEDIUM | LOW |
|---|---|---|---|---|
| Bugs de cancelamento | 0 | 0 | 2 | 0 |
| Segredos, segurança, desempenho e tipos | 0 | 0 | 0 | 0 |
| Prosa isolada e código morto | 0 | 0 | 0 | 0 |

### Test Coverage

| Arquivo | Estado | Evidência |
|---|---|---|
| `scripts/test-retrofit-watch.sh` | `NO_TESTS` dedicado (0/1 arquivos de código com teste atualizado no diff) | O Check de I1 imprimiu `isolated`. A sonda confirmou modo `0700`, remoção do filho, os argumentos da descoberta, o isolamento de Git e a preservação byte a byte de stdout e stderr com rc 37. |

A descoberta ampla executou `test_second_skill_of_the_same_plugin_is_recorded` e `test_write_harvest_is_private_and_outside_repos` com `ok`. Não houve falso verde por filtro ou pulo. A sonda adicional reproduziu as duas lacunas de interrupção que não são cobertas por I1 nem pela prova de sinal ao grupo.

### Documentation Sync

| Área | Estado | Evidência |
|---|---|---|
| Entrada de manutenção | OK | `README.md:511` e `docs/campaigns/20261125-loja-skills/campaign.md:35` indicam o mesmo comando da raiz. |
| Limpeza ao sair | STALE para cancelamento na criação | A promessa em `docs/campaigns/20261125-loja-skills/campaign.md:36` é contrariada pelo achado #2. É o mesmo defeito funcional de `R1`, sem correção de prosa separada. |
| Produção e gate | OK | `git diff --exit-code 7ea8e8a...HEAD -- plugins/retrofit-watch .sdd/config.sh` retornou 0 sem diff. O registro `RESOLVED by 68b1ffa` no backlog aponta para o commit do lançador. |

### 🧹 Dead Code & Cleanup

Sem símbolo órfão introduzido. O novo comando é referenciado pelo README e pela campanha. As três variáveis locais são lidas no próprio lançador e os handlers registrados por `trap` são acionados pelo shell. A varredura de código morto preexistente ficou fora do escopo.

### Overall Grade

| Criterion | Grade | Rationale |
|-----------|-------|-----------|
| Code Quality (Zen) | A | Lançador curto, sem duplicação de descoberta nem lógica de catálogo ou produção. |
| Type Safety | A | Expansões usadas como caminhos e argumentos foram delimitadas e o contrato de nove argumentos foi verificado na sonda. |
| Error Handling | B | O PID pode ficar preso à suíte depois de SIGTERM e ainda há uma janela de vazamento antes do registro da limpeza. |
| Security | A | O modo privado, a recusa de marcador ancestral e o isolamento das duas variáveis Git foram verificados. A pré-varredura não acusou segredos. |
| Performance | A | Uma caminhada curta de ancestrais e uma descoberta sem duplicação nem custo novo no gate configurado. |
| Test Coverage | B | Há provas da jornada, da colheita e do rc 37, mas nenhuma regressão cobre as duas janelas de SIGTERM reproduzidas. |
| Documentation | B | A instrução de execução confere, mas o temporário nem sempre é removido ao sair. O achado funcional #2 explica a divergência. |
| **Overall** | **B** | A jornada normal passou, mas a limpeza sob interrupção é parte explícita do contrato e ainda falha em dois pontos. |

## Achados da rodada

| # | Severidade | Achado | Onde |
|---|---|---|---|
| 1 | MEDIUM | Um SIGTERM dirigido só ao PID do lançador não interrompe a suíte em primeiro plano. O lançador fica esperando o Python e mantém o temporário, mesmo depois do pedido de cancelamento. | `scripts/test-retrofit-watch.sh:27` e `scripts/test-retrofit-watch.sh:31` |
| 2 | MEDIUM | Um SIGTERM depois que `mktemp` criou o filho e antes de devolver seu caminho encerra o lançador sem limpeza. Os traps ainda não estão instalados. | `scripts/test-retrofit-watch.sh:19` e `scripts/test-retrofit-watch.sh:23` |

**Reprodução no HEAD revisado.** O observador executou o lançador real via `subprocess.Popen(["bash", "scripts/test-retrofit-watch.sh"], start_new_session=True, ...)`. As substituições de executáveis foram isoladas via `PATH` em um diretório de prova fora do checkout.

- **#1.** Um substituto de `python3` registrou o `TMPDIR` recebido e aguardou por 60 s. Depois de confirmar que o arquivo de prontidão e o diretório existiam, o observador chamou `proc.terminate()` (SIGTERM apenas ao PID). `proc.wait(timeout=1.5)` expirou, o Python ainda aguardava e o diretório ainda existia. Enviar SIGTERM ao grupo de prova em seguida encerrou a execução com rc 143 e removeu o filho. Esse controle reproduz o caso por grupo do EXEC.
- **#2.** Um substituto de `mktemp` executou `/usr/bin/mktemp` com os mesmos argumentos, gravou o caminho criado no arquivo de prontidão e ficou aguardando autorização antes de devolvê-lo em stdout. O observador confirmou a criação, enviou SIGTERM só ao PID do lançador e liberou o substituto 150 ms depois. `proc.wait()` retornou `-15` (terminado pelo sinal), o Python não chegou a iniciar e o filho ainda existia. O observador removeu apenas o filho registrado pela própria prova.

Como controles, a falha de acesso ao pai, a presença de um arquivo `.git` ancestral e o `mktemp` devolvendo 71 produziram rc 1 com diagnóstico em stderr e sem iniciar Python. A recusa do marcador foi medida em cópia descartável, alterando apenas o caminho fixo do pai para não tocar a montagem ou o marcador reais.

## Incrementos de conserto (R<n>)

| R<n> | Achado | Check escrito no checkpoint |
|---|---|---|
| R1 | #1 e #2 | Executar os dois testes nominais de cancelamento, depois repetir a descoberta real com `TMPDIR=/tmp` e exigir os dois sensores críticos e o resumo `OK`. |

Os testes nominais devem executar de fato. O primeiro deve sincronizar pelo início do processo de teste, enviar SIGTERM só ao lançador enquanto o filho estiver bloqueado, exigir rc 143 em prazo limitado, processo de teste encerrado e filho temporário ausente. O segundo deve sincronizar pela criação do diretório, enviar SIGTERM antes de `mktemp` devolver o caminho e exigir que não sobre diretório nem inicie a descoberta. O teste deve limpar os próprios processos e diretórios mesmo quando falhar. Os sensores de cancelamento ficam sob demanda em `tests/launcher/`, sem ampliar a descoberta do `TEST_CMD`.

## O que virou incremento

Os achados #1 e #2 compartilham o mesmo ciclo de cancelamento e entram juntos em `R1`. Linha adicionada ao checkpoint:

```text
| R1 | Cobrir os achados #1 e #2 da r1 no cancelamento da suíte | `if ! PYTHONPATH=tests/launcher python3 -B -m unittest test_retrofit_watch_launcher.LauncherCancellationTest.test_sigterm_pid_stops_active_suite test_retrofit_watch_launcher.LauncherCancellationTest.test_sigterm_during_mktemp_removes_private_dir; then echo cancellation_failed; elif o=$(TMPDIR=/tmp bash scripts/test-retrofit-watch.sh 2>&1) && [[ $o == *'test_second_skill_of_the_same_plugin_is_recorded (test_auto_mode.AutoStopTest.test_second_skill_of_the_same_plugin_is_recorded) ... ok'* && $o == *'test_write_harvest_is_private_and_outside_repos (test_auto_store.HarvestTest.test_write_harvest_is_private_and_outside_repos) ... ok'* && $o == *$'\nOK' ]]; then echo verified; else printf '%s\n' "$o" >&2; echo journey_failed; fi` → `verified` | pending | — |
```

## O que foi refutado

- O apontamento de que a receita do gate teria `\"` literais no argumento de `bash -c` não se confirma. `20-handoff-exec.md:61` e `30-handoff-qa.md:25` contêm exatamente `eval "$TEST_CMD"`, sem barras invertidas. A receita idêntica executada nesta rodada retornou 0 e rodou as duas suítes previstas.
- Não há falha genérica de todo SIGTERM. O controle por grupo obteve rc 143 e removeu o temporário. O primeiro achado é sobre o sinal enviado só ao PID e o segundo, sobre a janela antes dos traps.

## Achados fora de escopo

Nenhum achado novo fora de escopo ou exclusivamente de prosa. A recorrência das variáveis Git herdadas já foi registrada pelo EXEC e não foi repetida sem isolamento nesta rodada.

## Pendências / Decisions for a Human

Nenhuma.

### Recommended Actions

**Must Fix (CRITICAL)**

Nenhuma.

**Should Fix (HIGH)**

Nenhuma.

**Consider Fixing (MEDIUM/LOW)**

Executar `R1` em TDD e reavaliar o cancelamento, a preservação do status e a jornada ampla na próxima rodada.

**Deferred (form)**

Nenhuma.

_Cost footprint: skill v2.30.2 (cópia instalada, após conferir a 2.27.38 solicitada), 4 agentes de documentação gpt-6.1-terra, 0 verificadores, código e varredura inline, 21 leituras completas nos agentes (inclui evidências repetidas), 8–14 chamadas por agente, 8 chamadas de orquestração na fase A._
