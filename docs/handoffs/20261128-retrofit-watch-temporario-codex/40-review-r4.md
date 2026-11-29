---
missao: 20261128-retrofit-watch-temporario-codex
fase: REVIEW
rodada: 4
status: done
sessao: 01a2252f-0677-7553-99b9-dfd8b8898606
data: 2026-11-28 23:49
gate: >-
  Em f02c9d8aa7136a9b029c5013fe660b731759295f, com árvore limpa, `env -u GIT_DIR -u GIT_WORK_TREE bash -c 'source .sdd/config.sh; eval "$TEST_CMD"'` retornou 0. Adaptadores e catálogo válidos, 155 testes em 8.115s com três pulos previstos, 144 testes em 60.817s sem pulos e All checks passed.
  `test -e /tmp/.git && TMPDIR=/tmp bash scripts/test-retrofit-watch.sh` retornou 0, Ran 658 tests in 266.311s, OK, sem pulos e com os dois testes críticos verdes. `PYTHONPATH=tests/launcher python3 -B -m unittest -v test_retrofit_watch_launcher` retornou 0 com 15 sondas em 5.033s.
  Test Coverage sobe de B para A com o conserto nominal de R4 em bc0347b. Error Handling permanece B pelo retorno antecipado reproduzido quando o ps falha. O gate de revisão não passa e R5 está pending.
reviewed_head: f02c9d8aa7136a9b029c5013fe660b731759295f
---

# Review — rodada r4 — Suíte ampla da retrofit-watch no sandbox Codex

## TL;DR

R4 passou no cenário nominal, mas a espera pode tratar erro do `ps` como prova de que o grupo acabou.
Com o `ps` real e contenção de CPU, o lançador retornou cedo em 6 de 6 execuções com `PS_PERSONALITY=bsd` e em 0 de 6 com `linux`. O achado MEDIUM vira `R5`.
O gate de testes e a jornada ampla de 658 testes passaram. Nota geral B. Nenhum código foi alterado.

## Nota da rodada

`/codereview:codereview base=387b1cde46592128ae11a9d4920c4117bdabb817` na branch `plan/loja-l4-temporario-codex`. O delta tem quatro commits. Foram analisados o lançador Bash, o módulo Python de sondas e os seis arquivos Markdown alterados. As notas de execução vieram do boot. O diário não foi aberto. O handoff QA confirma a jornada no cenário normal e não exercita a falha da nova consulta de processos.

### 🛑 Secrets Detection

| Arquivos varridos | Linhas adicionadas | Detectores | Achados | Erros | Status |
|---|---|---|---|---|---|
| 8 | 269 | regex e gitleaks | 0 | 0 | PASS |

### Resumo Zen e verificação técnica

A espera fica em um único tratador e não toca a execução normal. Filtrar pelo PGID e por estado de thread é necessário, como mostram as mutações. A condição da espera, porém, só recebe o veredito final do `awk`. Um `ps` que sai sem dados faz o `awk` devolver o mesmo estado de uma consulta bem-sucedida sem tarefas ativas. O erro de observação passa a decidir a remoção do temporário.

`bash -n scripts/test-retrofit-watch.sh`, `shellcheck scripts/test-retrofit-watch.sh` e o parse com `ast.parse` do módulo Python retornaram 0. O Check de I1 imprimiu `isolated`. O módulo de sondas confirmou, entre outros casos, o rc 37 e a preservação dos dois fluxos em falha da suíte. Nenhuma mudança no plugin ou em `.sdd/config.sh` no delta.

### Test Coverage

| Sensor | Resultado |
|---|---|
| `PYTHONPATH=tests/launcher python3 -B -m unittest -v test_retrofit_watch_launcher` | rc 0, 15 sondas em 5.033 s, nenhum pulo. Inclui a regressão nominal de R4. |
| Teste nominal de R4 com o lançador em cópia descartável | HEAD verde. Na base sem espera e nas quatro mutações isoladas, cada execução fez um teste e retornou 1 pelo motivo esperado. |
| `test -e /tmp/.git && TMPDIR=/tmp bash scripts/test-retrofit-watch.sh` | rc 0, 658 testes em 266.311 s, sem pulos. `test_second_skill_of_the_same_plugin_is_recorded` e `test_write_harvest_is_private_and_outside_repos` registraram `ok`. |
| Cenários de R5 | Uma sonda dirigida falhou com o `ps` real em modo BSD e outra falhou com um único erro injetado de consulta. A reprodução sob contenção confirmou a falha com SIGKILL real. Ainda não são casos da suíte nominal. |

### Documentation Sync

O `README.md` e a campanha apontam para a entrada exercitada na jornada. O handoff EXEC e o checkpoint identificam `bc0347b` e o teste que verifica a ordem de retorno. A afirmação de que o lançador sempre aguarda o grupo tem a exceção funcional reproduzida no achado 1. A recorrência de rastreabilidade da rodada anterior já está no item aberto do backlog e não foi duplicada.

### 🧹 Dead Code & Cleanup

Nenhum símbolo novo sem uso ou órfão no delta. A função local `resist` é passada a `threading.Thread` e a regressão nova está ligada à descoberta do `unittest` e ao Check de R4. O delta não renomeia interface pública. Não houve varredura de código preexistente.

### Overall Grade

| Criterion | Grade | Rationale |
|-----------|-------|-----------|
| Code Quality (Zen) | A | O delta mantém a espera dentro do tratador e não cria caminhos paralelos de limpeza. |
| Type Safety | A | Bash, ShellCheck e AST Python passaram. O sensor distingue PID, PGID e estado de thread, e a sonda de falha da suíte preservou o código 37. |
| Error Handling | B | Falha na enumeração vira falso grupo vazio e o lançador pode remover o temporário e retornar 143 antes da saída do descendente. |
| Security | A | O filho de modo 0700 foi removido no Check de I1, o canário alheio sobreviveu no módulo de sondas e a varredura não encontrou segredos. |
| Performance | A | O caminho normal não ganhou consultas. Sob cancelamento, a espera cede a CPU e não é prolongada por zumbis no cenário verificado. |
| Test Coverage | A | A regressão nominal de R4 mede pidfd e EOF sem espera extra, matou os cinco mutantes e passou com as outras 14 sondas e a jornada ampla. As falhas de consulta foram exercitadas separadamente nesta revisão. |
| Documentation | B | A receita e a evidência corrente são reproduzíveis. A descrição da espera tem a exceção de R5 e a limitação de auditoria histórica já consta no backlog. |
| **Overall** | **B** | A espera nominal avançou, mas a falha funcional observada com erro de consulta mantém R5 aberto. |

## Achados da rodada

| # | Severidade | Achado | Onde |
|---|---|---|---|
| 1 | MEDIUM | A espera interpreta erro de consulta de processos como grupo vazio. O retorno 143 e a limpeza podem ocorrer com o descendente do grupo ainda vivo e o stdout ainda aberto. | `scripts/test-retrofit-watch.sh:31–36` |

**Reprodução dirigida no HEAD.** Em procps-ng 4.0.4, `PS_PERSONALITY=bsd ps -eL -o pgid=,stat=` retornou 1, com zero bytes de stdout e `error: the option is exclusive: L` em stderr. A variável já é interpretada pelo `ps` real. O lançador não muda sua invocação e o `awk` não recebe linhas.

```bash
PS_PERSONALITY=bsd PYTHONPATH=tests/launcher python3 -B -m unittest -v test_retrofit_watch_launcher.LauncherCancellationTest.test_sigterm_waits_for_resistant_descendant_before_returning
```

O comando executou um teste em 1.081 s e retornou 1 em `Retornou antes de o descendente sair`. A sonda deixa o descendente vivo após registrar o pedido de SIGKILL e verifica que o lançador não volta até a liberação. Em ambiente Linux nominal, a mesma sonda passa. Num segundo ensaio, com `PS_PERSONALITY=linux`, um executável descartável à frente de `/usr/bin/ps` devolveu 2 sem stdout apenas na primeira consulta e delegaria as seguintes ao `ps` real. O teste executou um caso em 1.068 s e voltou a falhar pelo retorno prematuro. O caminho não se recupera nem de uma falha isolada.

**Controle com entrega real de SIGKILL.** Uma sonda Python chamou o lançador sem alterar seu código. Ela substituiu apenas a suíte por um processo que criou um descendente no mesmo PGID, resistente a SIGTERM. Antes de enviar TERM apenas ao lançador, o observador abriu um `pidfd` para o descendente, pôs apenas esse descendente em `SCHED_IDLE` e ocupou a mesma CPU com três trabalhadores próprios por 2,1 s. Imediatamente após colher 143, consultou `pidfd` e prontidão do stdout com prazo zero, antes de `communicate()`. Não havia escrita em stdout na sonda, então a prontidão indicava EOF.

| Ambiente do ps | Retorno antes de pidfd e EOF | Temporário ausente ao receber 143 | Erro de opção do ps |
|---|---|---|---|
| `PS_PERSONALITY=linux` | 0 de 6 | 6 de 6 | 0 de 6 |
| `PS_PERSONALITY=bsd` | 6 de 6 | 6 de 6 | 6 de 6 |

Depois, a leitura encerrou e o `pidfd` ficou pronto em todas as doze execuções. Não foi observado um descendente que permaneceu vivo depois de a contenção acabar. O defeito demonstrado é a ordem de retorno e limpeza, não a eficácia final do SIGKILL.

## Incrementos de conserto (R<n>)

| R<n> | Achado | Check escrito no checkpoint |
|---|---|---|
| R5 | 1 MEDIUM | Duas regressões sem pulos, para a personalidade BSD herdada e uma falha transitória de consulta. A sonda deve confirmar que o temporário existe e que não há retorno enquanto a saída está retida. Após a saída, deve exigir 143, pidfd pronto, EOF imediato nos dois fluxos e limpeza. Depois roda a jornada ampla com o marcador presente e os dois sensores críticos. |

## O que virou incremento

- **R4 da r3**, fechado no cenário nominal por `bc0347bd7875f6a199c81fa2b4e22de104336eb4`. Rodei o teste novo sobre a base anterior e o HEAD em cópias descartáveis com `ulimit -v 262144` e `timeout -k 2 15`. Sem a espera, o teste falhou pelo retorno prematuro. No HEAD, passou. Inverter o PGID ou contar zumbis excedeu o prazo de 3 s após liberar o descendente. Omitir threads retornou cedo. Retirar a pausa falhou pela ausência do marcador de cessão da CPU. As partes nominal e ampla do Check de R4 foram observadas separadamente.
- **R5 da r4** acrescentado ao checkpoint. A enumeração que falha não pode autorizar limpeza nem retorno como se a saída do grupo tivesse sido observada. O Check cobre recuperação de uma falha única e funcionamento com a personalidade BSD herdada.

```text
| R5 | Não confundir erro da consulta de processos com a saída do grupo no cancelamento | `if t=$(PYTHONPATH=tests/launcher python3 -B -m unittest test_retrofit_watch_launcher.LauncherCancellationTest.test_sigterm_waits_with_bsd_ps_personality test_retrofit_watch_launcher.LauncherCancellationTest.test_sigterm_retries_after_failed_process_scan 2>&1) && [[ $t == *'Ran 2 tests in '* && $t == *$'\nOK' ]] && o=$(test -e /tmp/.git && TMPDIR=/tmp bash scripts/test-retrofit-watch.sh 2>&1) && [[ $o == *'test_second_skill_of_the_same_plugin_is_recorded (test_auto_mode.AutoStopTest.test_second_skill_of_the_same_plugin_is_recorded) ... ok'* && $o == *'test_write_harvest_is_private_and_outside_repos (test_auto_store.HarvestTest.test_write_harvest_is_private_and_outside_repos) ... ok'* && $o == *$'\nOK' ]]; then echo verified; else printf '%s\n' "$t" "$o" >&2; echo failed; fi` → `verified` | pending | — |
```

## O que foi refutado

- O retorno prematuro nominal de R4 não reapareceu com o `ps` funcional. A base sem a espera falhou e o sensor atual passou. No controle com SIGKILL real e contenção, as seis consultas em personalidade Linux só entregaram 143 depois que o `pidfd` e o EOF estavam prontos.
- A tese de que o descendente ignora SIGKILL não explica o resultado. Com o `ps` em modo BSD, o descendente terminou assim que conseguiu progredir e os fluxos fecharam. O erro ocorre antes disso. O lançador limpa quando ainda não tem prova da saída.
- As quantidades registradas pelo EXEC se referem às suas próprias execuções. A rodada atual confirmou os mesmos totais relevantes, sem atribuir os novos tempos à execução antiga. Não foi encontrada evidência de um novo achado de prosa independente.

## Achados fora de escopo

Nenhum novo achado fora do delta. A recorrência de rastreabilidade já está registrada no backlog e permanece sem novo item ou alteração.

## Pendências / Decisions for a Human

Nenhuma.

### Recommended Actions

**Must Fix (CRITICAL)**

Nenhuma.

**Should Fix (HIGH)**

Nenhuma.

**Consider Fixing (MEDIUM/LOW)**

Executar R5 em TDD. Distinguir consulta que falhou de consulta que confirmou grupo vazio e preservar a ordem de saída, EOF e limpeza nas duas regressões.

**Deferred (form)**

Nenhuma nova alteração de prosa. A rastreabilidade histórica permanece no item existente.

**Outside scope (tracker)**

Nenhum novo registro.

_Cost footprint · skill indicada v2.27.38, instalação consultada v2.30.2, três verificadores gpt-6.1-terra para seis arquivos de prosa com 7–8 chamadas por verificador, dois arquivos de código e varredura de símbolos analisados inline, nenhum relançamento._
