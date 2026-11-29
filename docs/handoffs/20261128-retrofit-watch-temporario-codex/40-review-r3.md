---
missao: 20261128-retrofit-watch-temporario-codex
fase: REVIEW
rodada: 3
status: done
sessao: 01a224b1-52f8-7532-afe6-388dcb00608f
data: 2026-11-28 21:33
gate: >-
  Em 387b1cde46592128ae11a9d4920c4117bdabb817, com árvore limpa, `env -u GIT_DIR -u GIT_WORK_TREE bash -c 'source .sdd/config.sh; eval "$TEST_CMD"'` retornou 0. Adaptadores e catálogo válidos, 155 testes da loja com três pulos previstos, 144 de atribuição sem pulos e All checks passed.
  `test -e /tmp/.git && TMPDIR=/tmp bash scripts/test-retrofit-watch.sh` retornou 0 com Ran 658 tests in 280.273s, OK, sem pulos e com os dois sensores críticos verdes. `timeout 30s env PYTHONPATH=tests/launcher python3 -B -m unittest -v test_retrofit_watch_launcher` retornou 0 com 14 testes em 3.597s.
  Security subiu de B para A com R2. Error Handling e Test Coverage permanecem em B porque o lançador ainda pode retornar antes de o descendente encerrar. Há movimento em relação à r2, mas o gate de revisão não passa e R4 está pending.
reviewed_head: 387b1cde46592128ae11a9d4920c4117bdabb817
---

# Review — rodada r3 — Suíte ampla da retrofit-watch no sandbox Codex

## TL;DR

O delta de `fac49941005d4c8e6ed00a63d672395033f80b4f` a `387b1cde46592128ae11a9d4920c4117bdabb817` fecha os casos nominais de R2 e R3. O gate configurado, as 14 sondas e a jornada de 658 testes passaram.
Sob contenção de CPU, o grupo recebe SIGKILL, mas o lançador pode retornar 143 e remover o temporário antes de o descendente encerrar e liberar os fluxos. O achado MEDIUM vira `R4`. A nota geral é B. Nenhum código foi alterado.

## Nota da rodada

**Rodada.** `/codereview:codereview base=fac49941005d4c8e6ed00a63d672395033f80b4f` na branch `plan/loja-l4-temporario-codex`. Cinco commits. Sete arquivos no escopo de leitura, um de código Bash, um de testes e cinco de prosa. O diário de execução foi excluído da leitura e da varredura. A nota de Documentation cobre as 96 unidades alteradas dos cinco arquivos Markdown, lidas por dois verificadores independentes.

### 🛑 Secrets Detection

| Arquivos varridos | Linhas adicionadas | Detectores | Achados | Erros | Status |
|---|---|---|---|---|---|
| 7 de 7 no escopo | 253 | regex e Gitleaks | 0 | 0 | PASS |

### Resumo Zen e verificação técnica

A condição nova preserva os dois caminhos de escalada, grupo e PID. A prova de encerramento distingue a aceitação do SIGKILL da saída efetiva do descendente. `bash -n scripts/test-retrofit-watch.sh`, `shellcheck scripts/test-retrofit-watch.sh` e `ast.parse` sobre o módulo de teste retornaram 0. Não há nova dependência no lançador nem descoberta adicional no caminho normal.

### Test Coverage

| Código | Estado | Evidência |
|---|---|---|
| `scripts/test-retrofit-watch.sh` | `WITH_TESTS` (1/1) | O teste invoca a entrada real em `tests/launcher/test_retrofit_watch_launcher.py:65–70`. As 14 sondas passaram, incluindo as duas regressões da r2, a alternativa por PID e o sentinela de rc 37 com stdout, stderr e limpeza. |
| Ordem de encerramento | Lacuna reproduzida | A sonda de R3 consulta o `pidfd` depois de `communicate(timeout=0.3)` e ainda dá 0,3 s para o descritor ficar pronto. Assim não comprova que a saída e o EOF já ocorreram ao receber 143. |
| Jornada ampla | OK sem pulos | A descoberta executou 658 testes em 280.273s. `test_second_skill_of_the_same_plugin_is_recorded` e `test_write_harvest_is_private_and_outside_repos` terminaram com `ok`. O Check de I1 imprimiu `isolated`. |

### Documentation Sync

| Área | Estado | Evidência |
|---|---|---|
| README e campanha | OK no caso nominal | Os dois comandos reproduzem a descoberta e as sondas. O envio de SIGKILL ao grupo após a saída do líder foi confirmado. O achado 1 distingue o envio do sinal do encerramento observado pelo chamador. |
| Handoff e checkpoint | Resultados atuais reproduzidos | SHA, comandos e resumos históricos estão identificados. Parte das saídas históricas não tem um registro bruto referenciado, conforme o achado 2. |

### 🧹 Dead Code & Cleanup

Nenhum símbolo recém-órfão no delta. `select` e `pidfd_open` participam da sonda nova, e a função local `resist` é registrada no tratador de TERM da sonda. As duas regressões são alcançadas pela descoberta do `unittest` e chamadas nominalmente pelos Checks. O delta não renomeia interface pública. Código preexistente fora da varredura.

### Overall Grade

| Criterion | Grade | Rationale |
|-----------|-------|-----------|
| Code Quality (Zen) | A | O delta mantém um único tratador e o fallback por PID. A lacuna reproduzida é de ordem de encerramento, não de duplicação nem código órfão. |
| Type Safety | A | A sintaxe Bash e a AST Python passaram. Caminhos, PID e PGID foram verificados antes dos sinais e o rc 37 foi preservado. |
| Error Handling | B | Após o líder sair, o lançador envia SIGKILL ao grupo mas pode devolver 143 antes de o descendente terminar e entregar EOF. |
| Security | A | O canário externo sobreviveu ao sinal antes de alocar. O filho de modo 0700 foi removido no Check de I1 e a varredura não encontrou segredos. |
| Performance | A | Há uma só descoberta no caminho normal. As dez pausas de 0,1 s continuam restritas ao cancelamento. |
| Test Coverage | B | As regressões originais ficam vermelhas na base e verdes no HEAD, mas o sensor ainda tolera a saída do descendente depois do retorno do lançador. |
| Documentation | B | A receita é reproduzível e o resumo atual foi verificado, mas parte das medições históricas não aponta para as saídas originais. |
| **Overall** | **B** | As duas falhas nominais da r2 foram corrigidas. O retorno prematuro observado sob contenção mantém um incremento funcional aberto. |

## Achados da rodada

| # | Severidade | Achado | Onde |
|---|---|---|---|
| 1 | MEDIUM | O cancelamento pode devolver 143 e limpar o temporário com o descendente do grupo ainda em encerramento e com os fluxos abertos. O ramo novo envia SIGKILL quando o líder já saiu, mas depois só espera pelo líder. | `scripts/test-retrofit-watch.sh:27–35`, `tests/launcher/test_retrofit_watch_launcher.py:152–161` |
| 2 | LOW | As saídas brutas de parte das medições históricas não são localizáveis a partir dos artefatos. Isso limita a auditoria daqueles resultados exatos, não a repetição dos comandos no HEAD. | `docs/handoffs/20261128-retrofit-watch-temporario-codex/40-review-r2.md:8–11,28–30`, `docs/handoffs/20261128-retrofit-watch-temporario-codex/20-handoff-exec.md:86–88` |

**Achado 1 — reprodução no HEAD.** Em uma sonda Python 3.12 com prazo global de 42 s, um substituto de `python3`, em diretório descartável, criou um descendente resistente a TERM. O observador confirmou que líder e filho estavam no grupo dedicado e que o lançador estava fora dele. Abriu `pidfd` para os dois, enviou TERM só ao PID do lançador e esperou seu rc com `Popen.wait()` bloqueante. Imediatamente depois consultou, com prazo zero, o `pidfd` do filho e a prontidão de leitura do stdout, que permanecia sem dados. Todos os casos retornaram 143, registraram TERM no filho e removeram o diretório. Em seis controles sem contenção o filho e o EOF já estavam prontos. Em 13 de 15 execuções com o filho em `nice(19)` e três processos de cálculo em uma mesma CPU, nenhum estava pronto ao retorno. Em todas as 15, `communicate(timeout=0.3)` e a confirmação pelo `pidfd` ainda passaram. A sonda liberou e recolheu apenas os próprios processos. Não houve indício de que o filho ignorou SIGKILL, de que a suíte real deixou processos ativos ou de que houve perda de dados.

O roteiro reproduz o caso sem editar o lançador: usar `subprocess.Popen(["bash", "scripts/test-retrofit-watch.sh"], start_new_session=True)` com stdout e stderr em pipes e o substituto primeiro no `PATH`. O substituto faz `os.fork()`, deixa o líder sair com TERM e registra o recebimento no filho sem sair. Fixar só esse filho e os três processos de cálculo a uma CPU permitida por `os.sched_getaffinity(0)`, baixar a prioridade só do filho e usar o PID do lançador para enviar TERM. Ao colher 143, as duas leituras de prontidão devem anteceder qualquer `communicate()`. Um teste de regressão deve sincronizar a finalização em vez de depender de disputa aleatória pelo processador.

## Incrementos de conserto (R<n>)

| R<n> | Achado | Check escrito no checkpoint |
|---|---|---|
| R4 | 1 MEDIUM | `test_sigterm_waits_for_resistant_descendant_before_returning` executa uma sonda sem pulo que distingue o envio de SIGKILL da saída do descendente. Antes de conceder qualquer prazo extra após o rc 143, exige `pidfd` pronto, EOF e temporário ausente. Depois exige a jornada ampla verde com os dois sensores críticos. |

## O que virou incremento

- **R2 da r2, fechado em `49e7f71ba40a8547d1843a9333f129dd71dc886b`.** Na cópia descartável do lançador de `fac49941005d4c8e6ed00a63d672395033f80b4f`, `test_sigterm_before_mktemp_preserves_inherited_directory` falhou pela ausência do canário. No HEAD, passou com rc 143, sem iniciar a suíte ou a alocação e com o canário intacto.
- **R3 da r2, fechado em `3519ba671b86d8d508739ed1ccbe1d80cc47a174`.** Na mesma cópia, `test_sigterm_kills_resistant_descendant_after_suite_exits` excedeu os 0,3 s de espera por EOF. A dupla regressão executou dois testes e retornou 1 na base. No HEAD, a sonda nominal passou e `test_sigterm_immediately_after_fork_without_group_stops_suite` confirmou a preservação do fallback por PID. R4 trata do instante do retorno, não da ausência de SIGKILL de R3.
- **R4 da r3.** Linha acrescentada ao checkpoint.

```text
| R4 | Aguardar o fim do descendente resistente antes de retornar do cancelamento | `if t=$(PYTHONPATH=tests/launcher python3 -B -m unittest test_retrofit_watch_launcher.LauncherCancellationTest.test_sigterm_waits_for_resistant_descendant_before_returning 2>&1) && [[ $t == *'Ran 1 test in '* && $t == *$'\nOK' ]] && o=$(TMPDIR=/tmp bash scripts/test-retrofit-watch.sh 2>&1) && [[ $o == *'test_second_skill_of_the_same_plugin_is_recorded (test_auto_mode.AutoStopTest.test_second_skill_of_the_same_plugin_is_recorded) ... ok'* && $o == *'test_write_harvest_is_private_and_outside_repos (test_auto_store.HarvestTest.test_write_harvest_is_private_and_outside_repos) ... ok'* && $o == *$'\nOK' ]]; then echo verified; else printf '%s\n' "$t" "$o" >&2; echo failed; fi` → `verified` | pending | — |
```

## O que foi refutado

- A perda do diretório alheio e a falta de envio de SIGKILL ao grupo após a saída do líder não reapareceram nos cenários nominais. Ambos falharam especificamente no lançador da base e passaram com as mesmas sondas no HEAD.
- Os apontamentos sobre o gate, as 14 sondas, os Checks e a descoberta ampla não demonstram resultado funcional incorreto. Os comandos, os SHAs, o resumo `Ran 658 tests in 299.996s` e o `OK` histórico estão no handoff EXEC. A leitura do resumo sem sufixo de pulos é consistente com o `unittest`. A r3 repetiu o gate e a jornada, executou cada teste nominal de R2 e R3 separadamente e reutilizou a mesma saída da jornada nos dois comparadores. Ambos imprimiram `verified`. Os 280.273s medem esta execução, não a duração de R3.
- A falta de saída de `bash -n` e `shellcheck` não indica falha. Ambos foram repetidos no HEAD e retornaram 0 sem diagnóstico. A sondagem isolada na base comprova o vermelho dos dois defeitos originais. As notas fornecidas no boot registram a sabotagem adicional da alternativa por PID, e o sensor nominal dessa alternativa passou no HEAD.
- Os verificadores não encontraram evidência que contradiga a contagem, a duração ou o resultado da varredura da r2. Não foi possível reconstituir as saídas originais exatas a partir das referências históricas. A varredura atual retornou 0 achados e 0 erros. A lacuna de rastreabilidade foi mantida no achado 2 com severidade LOW e sem tarefa de código.

## Achados fora de escopo

- A falta de referência para parte das saídas históricas foi registrada como recorrência no item existente **Medições históricas da atribuição sem saída preservada**, em `TODO.md`. Nenhum novo item ou incremento de prosa.

## Pendências / Decisions for a Human

Nenhuma.

### Recommended Actions

**Must Fix (CRITICAL)**

Nenhuma.

**Should Fix (HIGH)**

Nenhuma.

**Consider Fixing (MEDIUM/LOW)**

Executar R4 em TDD e exigir que o teste observe a ordem antes de fazer qualquer espera extra por EOF ou pela saída do descendente.

**Deferred (form)**

A recorrência de rastreabilidade histórica foi registrada no backlog.

**Outside scope (tracker)**

Nenhum achado de código fora do delta e nenhum item cortado pelos verificadores.

_Cost footprint: skill 2.30.2 instalada, comparada com a 2.27.38 indicada. Um lançador e um módulo de teste lidos integralmente em análise inline. Dois verificadores gpt-6.1-terra, 96 unidades roteadas, 15 chamadas de verificação e nenhum relançamento. Varredura restrita a símbolos do delta. A classificação de unidades excluiu o diário explicitamente._
