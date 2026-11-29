---
missao: 20261128-retrofit-watch-temporario-codex
fase: REVIEW
rodada: 2
status: done
sessao: 01a2249a-3d7d-7283-911d-90de823bb6f8
data: 2026-11-28 21:06
gate: >-
  Em fac49941005d4c8e6ed00a63d672395033f80b4f, com árvore limpa, `env -u GIT_DIR -u GIT_WORK_TREE bash -c 'source .sdd/config.sh; eval "$TEST_CMD"'` retornou 0. Adaptadores e catálogo válidos, 155 testes da loja com 3 pulos previstos, 144 de atribuição sem pulos e All checks passed.
  A jornada `test -e /tmp/.git && TMPDIR=/tmp bash scripts/test-retrofit-watch.sh` retornou 0 com Ran 658 tests in 257.762s, OK e nenhum pulo. `PYTHONPATH=tests/launcher python3 -B -m unittest -v test_retrofit_watch_launcher` retornou 0 com 12 testes.
  A revisão não passa. Security caiu de A para B. Error Handling e Test Coverage ficaram em B mesmo com os dois casos da r1 corrigidos. R2 e R3 estão pending.
reviewed_head: fac49941005d4c8e6ed00a63d672395033f80b4f
---

# Review — rodada r2 — Suíte ampla da retrofit-watch no sandbox Codex

## TL;DR

O delta de `04657b18f2b03172506aae791d6ea4925e967228` a `fac49941005d4c8e6ed00a63d672395033f80b4f` fecha os dois casos originais de R1. O gate de testes e a jornada ampla de 658 testes passaram.
A r2 reproduziu dois defeitos novos de cancelamento, um HIGH e um MEDIUM. Nota geral B, com `R2` e `R3` pendentes. Nenhuma correção de código foi feita nesta rodada.

## Nota da rodada

**Rodada.** `/codereview:codereview base=04657b18f2b03172506aae791d6ea4925e967228`, na branch `plan/loja-l4-temporario-codex`. Três commits. O intervalo inclui o lançador, o teste dedicado, cinco arquivos Markdown e o diário de execução. O diário foi excluído da leitura e da varredura conforme o boot, e a r1 entrou como registro histórico. Dois verificadores independentes leram 17 unidades alteradas em README, campanha, handoff EXEC e checkpoint. A nota de Documentation cobre esse recorte.

### 🛑 Secrets Detection

| Arquivos varridos | Linhas adicionadas | Detectores | Achados | Erros | Status |
|---|---|---|---|---|---|
| 7 de 7 no escopo | 445 | regex e Gitleaks | 0 | 0 | PASS |

### Resumo Zen e verificação técnica

O lançador mantém uma única chamada à descoberta, com argv e descritores explícitos. `bash -n scripts/test-retrofit-watch.sh` e `shellcheck scripts/test-retrofit-watch.sh` (0.10.0) retornaram 0. A análise do módulo de teste com `ast.parse` também passou. Os dois problemas confirmados estão na propriedade do diretório limpo e no critério de encerramento do grupo.

| Categoria | CRITICAL | HIGH | MEDIUM | LOW |
|---|---|---|---|---|
| Integridade da limpeza | 0 | 1 | 0 | 0 |
| Cancelamento de subprocessos | 0 | 0 | 1 | 0 |
| Segredos, desempenho, tipos e código morto | 0 | 0 | 0 | 0 |

### Test Coverage

| Código | Estado | Evidência |
|---|---|---|
| `scripts/test-retrofit-watch.sh` | `WITH_TESTS` (1/1) | `tests/launcher/test_retrofit_watch_launcher.py:64–68` invoca o lançador real. Foram 12 testes sem pulos, incluindo os dois sensores nominais de R1, os sinais no grupo, o rc 37 e a escalada para um líder resistente. |
| Limites da cobertura | Dois cenários vermelhos fora das 12 sondas | O teste durante `mktemp` envia o sinal depois da alocação. A escalada testada em `tests/launcher/test_retrofit_watch_launcher.py:182–210` mantém o líder vivo. Nenhum dos dois cobre a condição invertida encontrada nesta rodada. |

### Documentation Sync

| Área | Estado | Evidência |
|---|---|---|
| README e comando dirigido da campanha | OK | `README.md:510–513` e `docs/campaigns/20261125-loja-skills/campaign.md:34–40` apontam para as duas entradas que passaram. |
| Cancelamento da suíte | STALE (behavior) | `docs/campaigns/20261125-loja-skills/campaign.md:37–38` dá o cancelamento como concluído. A divergência com o descendente vivo é o achado #2, sem tarefa de prosa separada. |
| Handoff e checkpoint | OK no delta examinado | Os sensores de R1 e I1 e a jornada foram conferidos. O handoff distingue o resultado do executor do limite conhecido de SIGKILL dirigido ao próprio lançador. |

### 🧹 Dead Code & Cleanup

Nenhum símbolo novo órfão ou ramo morto confirmado no delta. `cancel` é acionada pelos quatro traps e o teste dedicado é invocado pelo checkpoint, pela campanha e pela descoberta nominal do `unittest`. Código preexistente fora da varredura.

### Overall Grade

| Criterion | Grade | Rationale |
|-----------|-------|-----------|
| Code Quality (Zen) | A | O delta concentra o cancelamento num handler e mantém uma única descoberta. Não há duplicação da interface nem símbolos órfãos introduzidos. |
| Type Safety | A | Caminhos e argumentos são delimitados, a sintaxe Bash e a AST do teste foram conferidas e o rc 37 é preservado pela sonda. |
| Error Handling | B | Os dois cenários originais melhoraram, mas o cancelamento ainda pode remover um diretório alheio ou retornar com um descendente ativo. |
| Security | B | O trap de saída pode remover uma árvore que o lançador não criou. O modo privado e o isolamento de Git seguem verdes e a varredura não encontrou segredos. |
| Performance | A | A jornada executa a descoberta uma vez, sem espera adicional no caminho normal. O laço de espera foi observado apenas no cancelamento e é limitado a dez pausas de 0,1 s. |
| Test Coverage | B | Os 12 testes dedicados e os 658 da jornada passaram, mas as duas reproduções mostram lacunas no cancelamento antes da alocação e após a saída do líder. |
| Documentation | B | A receita é executável e os números estão ancorados. A garantia de cancelamento da campanha está incompleta pelo comportamento do achado #2. |
| **Overall** | **B** | Os dois casos de R1 passaram independentemente. O delta introduz uma regressão de integridade e deixa uma lacuna funcional no cancelamento do grupo. |

## Achados da rodada

| # | Severidade | Achado | Onde |
|---|---|---|---|
| 1 | HIGH | O trap de saída pode apagar um diretório que não foi criado pelo lançador. Ele lê `tmp_dir` antes de a primeira atribuição sobrescrever um valor exportado com o mesmo nome. A janela exige um ambiente herdado e um sinal capturado antes da alocação, mas basta para perda de arquivos acessíveis ao operador. | `scripts/test-retrofit-watch.sh:34–41` |
| 2 | MEDIUM | O cancelamento pode deixar um descendente ativo no mesmo grupo e o chamador esperando EOF. Após esperar pelo grupo, a escalada para SIGKILL depende da existência do PID líder. Se só o líder terminar com TERM, o lançador sai 143 e remove o temporário com o grupo ainda ativo. | `scripts/test-retrofit-watch.sh:19–32`, `docs/campaigns/20261125-loja-skills/campaign.md:37–38` |

**#1. Reprodução.** Em duas execuções no HEAD, o observador exportou `tmp_dir` apontando exclusivamente para um diretório-canário próprio, fora de `/dev/shm`. Um trap DEBUG fornecido via `BASH_ENV` sincronizou o SIGTERM ao PID na primeira atribuição de `tmp_dir`, antes de rodar `mktemp` e depois de instalados os traps do lançador. O marco de sincronização foi gravado, o lançador saiu 143 sem stderr e o arquivo-canário sumiu. Na cópia descartável do lançador da base da r2, o mesmo ponto retornou -15 e deixou o canário intacto. Nenhum caminho de usuário foi usado na prova.

**#2. Reprodução.** Em duas execuções no HEAD, um substituto curto de `python3` registrou seu PID, o PID do descendente e o temporário. O observador confirmou que os dois processos estavam no grupo dedicado, distinto do lançador, e enviou TERM apenas ao PID do lançador. O líder saiu, o descendente registrou que recebeu TERM e continuou ativo, e o lançador saiu 143 com o temporário já removido. Os descritores herdados permaneceram abertos por mais que o prazo de 0,3 s da prova de EOF, mesmo após o retorno do lançador. Com um descendente cooperativo como controle, houve o mesmo rc e limpeza, sem processo restante nem descritores abertos. O observador encerrou e recolheu somente os processos da sonda. A evidência não pressupõe a existência de um descendente resistente na jornada ampla que passou.

## Incrementos de conserto (R<n>)

| R<n> | Achado | Check escrito no checkpoint |
|---|---|---|
| R2 | #1 HIGH | `test_sigterm_before_mktemp_preserves_inherited_directory` roda um teste sem pulo, preserva o canário após entrega sincronizada de TERM antes de `mktemp` e não inicia a suíte. Depois executa a jornada ampla e exige os dois sensores críticos e `OK`. |
| R3 | #2 MEDIUM | `test_sigterm_kills_resistant_descendant_after_suite_exits` roda um teste sem pulo, prova que o líder sai antes da escalada, que o descendente recebeu TERM no mesmo grupo e que já não está ativo ao retornar 143, com temporário ausente e EOF. Depois repete a jornada ampla com as mesmas asserções. |

## O que virou incremento

- **R1 da r1, fechado em `c68a0255e3eb4b28d19ba02b8a3c06e5e15275d9`.** Em uma árvore descartável com o lançador da base `04657b18f2b03172506aae791d6ea4925e967228`, os dois testes nominais executaram e devolveram rc 1. O primeiro excedeu o prazo de 3 s e o segundo devolveu -15 em vez de 143. No HEAD da r2, ambos entraram nas 12 sondas verdes. A jornada exigida pelo Check de R1 também foi executada no sandbox, com rc 0, as duas linhas críticas com `ok` e `Ran 658 tests in 257.762s`, sem pulos.
- R2 e R3 são defeitos distintos do delta e não reabrem os dois cenários nominais de R1. As linhas exatas adicionadas ao checkpoint são estas.

```text
| R2 | Preservar diretório alheio ao receber SIGTERM antes de alocar o temporário | `if t=$(PYTHONPATH=tests/launcher python3 -B -m unittest test_retrofit_watch_launcher.LauncherCancellationTest.test_sigterm_before_mktemp_preserves_inherited_directory 2>&1) && [[ $t == *'Ran 1 test in '* && $t == *$'\nOK' ]] && o=$(TMPDIR=/tmp bash scripts/test-retrofit-watch.sh 2>&1) && [[ $o == *'test_second_skill_of_the_same_plugin_is_recorded (test_auto_mode.AutoStopTest.test_second_skill_of_the_same_plugin_is_recorded) ... ok'* && $o == *'test_write_harvest_is_private_and_outside_repos (test_auto_store.HarvestTest.test_write_harvest_is_private_and_outside_repos) ... ok'* && $o == *$'\nOK' ]]; then echo verified; else printf '%s\n' "$t" "$o" >&2; echo failed; fi` → `verified` | pending | — |
| R3 | Encerrar descendente resistente do mesmo grupo após a saída do Python no cancelamento | `if t=$(PYTHONPATH=tests/launcher python3 -B -m unittest test_retrofit_watch_launcher.LauncherCancellationTest.test_sigterm_kills_resistant_descendant_after_suite_exits 2>&1) && [[ $t == *'Ran 1 test in '* && $t == *$'\nOK' ]] && o=$(TMPDIR=/tmp bash scripts/test-retrofit-watch.sh 2>&1) && [[ $o == *'test_second_skill_of_the_same_plugin_is_recorded (test_auto_mode.AutoStopTest.test_second_skill_of_the_same_plugin_is_recorded) ... ok'* && $o == *'test_write_harvest_is_private_and_outside_repos (test_auto_store.HarvestTest.test_write_harvest_is_private_and_outside_repos) ... ok'* && $o == *$'\nOK' ]]; then echo verified; else printf '%s\n' "$t" "$o" >&2; echo failed; fi` → `verified` | pending | — |
```

## O que foi refutado

- A suspeita de que a espera em background quebrou a descoberta ou mascarou o rc foi refutada. A descoberta ampla executou de fato 658 testes e a sonda `test_suite_failure_keeps_streams_status_and_cleanup` confirmou stdout, stderr, rc 37 e remoção do filho.
- A divergência da campanha levantada pelo verificador foi confirmada no grupo resistente e agrupada no achado #2. A gravidade funcional é MEDIUM porque depende de descendente que não sai com TERM e o comando é local, sob demanda. O controle cooperativo não reproduz a falha.
- A ausência de evidência da jornada apontada pelo verificador do handoff não se sustenta. O resumo histórico consta em `20-handoff-exec.md:65–70`, conforme exigido no plano, e a execução independente acima confirmou contagem, ausência de pulos e os dois sensores. Os 257.762 s medem esta execução, não substituem a duração histórica.
- Os resultados do checkpoint também foram conferidos. O Check de I1 imprimiu `isolated` e as duas partes do Check de R1 foram executadas, com as regressões e a jornada verdes. O literal histórico `verified` consta no handoff e no boot. Não foi preciso rodar a mesma descoberta novamente para observar o comparador imprimir o literal.
- `git diff --exit-code 7ea8e8a HEAD -- plugins/retrofit-watch .sdd/config.sh` retornou 0 e a lista de caminhos na mesma comparação contou zero. O apontamento do verificador sobre esse diff não se confirmou.

## Achados fora de escopo

Nenhum achado de código fora do delta ou exclusivamente de prosa a registrar. A divergência de documentação tem causa funcional em R3 e fica vinculada a ele.

## Pendências / Decisions for a Human

Nenhuma decisão de produto pendente. A regressão de Security e a estagnação de Error Handling e Test Coverage ficam registradas no gate. As letras não autorizam encerrar a missão como aprovada.

### Recommended Actions

**Must Fix (CRITICAL)**

Nenhuma.

**Should Fix (HIGH)**

Executar R2 em TDD. A limpeza precisa agir apenas sobre o filho criado pela própria execução.

**Consider Fixing (MEDIUM/LOW)**

Executar R3 em TDD. O líder sair não comprova que o grupo terminou. A regressão deve falhar antes que qualquer rotina de limpeza da própria sonda encerre o descendente.

**Deferred (form)**

Nenhuma.

**Outside scope (tracker)**

Nenhum. Os verificadores não cortaram achados.

_Cost footprint: skill v2.30.2 (instalada, comparada com a 2.27.38 solicitada), 0 agentes por arquivo, 2 verificadores gpt-6.1-terra, varredura inline, 2 arquivos de código e testes lidos integralmente, 9–22 chamadas por verificador e 9 chamadas de triagem e classificação de escopo. A cópia instalada acrescenta a classificação de unidades e o roteamento de verificação de prosa._
