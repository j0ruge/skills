# Notas de execução — Suíte ampla da retrofit-watch no sandbox Codex

> **Append-only.** Uma linha por evento; nunca reescreva o arquivo, nunca o releia inteiro.
>
> Este arquivo nasceu em `20260904-a-dieta-de-contexto`, separado do `checkpoint.md` por medição:
> as notas eram **69% daquele arquivo** (67 166 B de 97 865 B em `20260901-o-revisor-so-acha`), e
> aquele arquivo era **44,7% de tudo que a missão releu** — 160 leituras, 1 114 571 B. Enquanto
> tabela e notas dividiam o arquivo havia um piso mecânico: em sessão headless o `Edit` exige um
> `Read` prévio, então toda sessão que atualizasse a tabela pagava o arquivo inteiro. Separadas,
> escrever nota é `>>` e custa **zero leitura**.
>
> O prompt de boot **inlina as últimas 10 notas** (`BOOT_NOTES_TAIL` no `bin/sdd`) e manda
> explicitamente **não abrir este arquivo**. Se você precisa de uma nota mais antiga, ela é
> história — e história se lê no `git log`, não no boot de toda sessão.

## Notas de execução

> Uma linha por evento relevante: bloqueio, decisão tomada, desvio do plano com justificativa.
> É o que a próxima sessão lê para não repetir um erro que já custou caro.

- 2026-11-28 20:27 · `I1` · Base `7ea8e8a` contém L3. Com Git privado herdado, o gate de base falhou e as fixtures moveram a ponta local. A ponta original e a árvore foram conferidas após restaurar as refs afetadas. Sem `GIT_DIR` e `GIT_WORK_TREE`, o gate passou. O lançador devolveu `isolated` e preservou o rc 37 e os fluxos. A descoberta ampla em `68b1ffa` executou 658 testes sem pulos, rc 0.
2026-11-28 20:44 · `R1` · REVIEW r1: agrupa os achados #1 e #2 de SIGTERM. O sinal ao PID não encerrou a suíte durante a prova e, na criação, deixou o temporário. As duas regressões e a redescoberta ampla fecham o incremento.
- 2026-11-28 20:49 · `R1` · R1 sabotage: função cancel devolve sem agir → `test_sigterm_during_mktemp_removes_private_dir` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: teste do PID ativo invertido → `test_sigterm_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: encaminhamento ao grupo troca pelo PID → `test_sigterm_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: espera da suíte cancelada removida → `test_sigterm_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: saída do cancelamento troca por rc 0 → `test_sigterm_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: fecho do if de cancelamento removido → `bash -n` vermelho (rc 2)
- 2026-11-28 20:50 · `R1` · R1 sabotage: fecho da função de cancelamento removido → `bash -n` vermelho (rc 2)
- 2026-11-28 20:50 · `R1` · R1 sabotage: trap de limpeza desativado → `test_suite_failure_keeps_streams_status_and_cleanup` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: trap novo de HUP removido → `test_sighup_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: trap antigo de HUP reposto depois da alocação → `test_sighup_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: trap novo de INT removido → `test_sigint_group_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: trap antigo de INT reposto depois da alocação → `test_sigint_group_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: trap novo de QUIT removido → `test_sigquit_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: trap antigo de QUIT reposto depois da alocação → `test_sigquit_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: trap novo de TERM removido → `test_sigterm_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: trap antigo de TERM reposto depois da alocação → `test_sigterm_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: alocação voltou à substituição sem proteção de sinais → `test_sigterm_to_group_during_mktemp_removes_private_dir` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: alocação antiga reposta antes dos traps → `test_sigterm_during_mktemp_removes_private_dir` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: grupo exclusivo da suíte desativado → `test_sigterm_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: chamada da suíte volta a ser síncrona → `test_sigterm_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: chamada síncrona antiga reposta antes da assíncrona → `test_suite_failure_keeps_streams_status_and_cleanup` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: wait final perde o status de falha da suíte → `test_suite_failure_keeps_streams_status_and_cleanup` vermelho (rc 1)
- 2026-11-28 20:50 · `R1` · R1 sabotage: trap EXIT antigo reposto depois da alocação → equivalente nesse ponto, com caminho já preenchido e mesmo rm; as nove sondas permanecem verdes
- 2026-11-28 20:53 · `R1` · R1 sabotage: função cancel devolve sem agir → `test_sigterm_during_mktemp_removes_private_dir` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: teste do PID ativo invertido → `test_sigterm_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: encaminhamento ao grupo troca pelo PID → `test_sigterm_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: período de espera reduzido a uma rodada → `test_sigterm_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: consulta de término sai imediatamente → `test_sigterm_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: intervalo entre consultas removido → `test_sigterm_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: fecho do laço de espera removido → `bash -n` vermelho (rc 2)
- 2026-11-28 20:53 · `R1` · R1 sabotage: checagem do PID antes da escalada invertida → `test_cancel_stops_suite_even_if_it_misses_sigterm` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: escalada de cancelamento desativada → `test_cancel_stops_suite_even_if_it_misses_sigterm` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: escalada não alcança o PID antes da formação do grupo → `test_sigterm_immediately_after_fork_without_group_stops_suite` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: fecho do if de escalada removido → `bash -n` vermelho (rc 2)
- 2026-11-28 20:53 · `R1` · R1 sabotage: espera da suíte cancelada removida → `test_cancel_stops_suite_even_if_it_misses_sigterm` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: saída do cancelamento troca por rc 0 → `test_sigterm_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: fecho do if de cancelamento removido → `bash -n` vermelho (rc 2)
- 2026-11-28 20:53 · `R1` · R1 sabotage: fecho da função de cancelamento removido → `bash -n` vermelho (rc 2)
- 2026-11-28 20:53 · `R1` · R1 sabotage: trap de limpeza desativado → `test_suite_failure_keeps_streams_status_and_cleanup` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: trap novo de HUP removido → `test_sighup_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: trap antigo de HUP reposto depois da alocação → `test_sighup_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: trap novo de INT removido → `test_sigint_group_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: trap antigo de INT reposto depois da alocação → `test_sigint_group_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: trap novo de QUIT removido → `test_sigquit_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: trap antigo de QUIT reposto depois da alocação → `test_sigquit_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: trap novo de TERM removido → `test_sigterm_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: trap antigo de TERM reposto depois da alocação → `test_sigterm_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: alocação voltou à substituição sem proteção de sinais → `test_sigterm_to_group_during_mktemp_removes_private_dir` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: alocação antiga reposta antes dos traps → `test_sigterm_during_mktemp_removes_private_dir` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: grupo exclusivo da suíte desativado → `test_sigterm_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: chamada da suíte volta a ser síncrona → `test_sigterm_pid_stops_active_suite` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: chamada síncrona antiga reposta antes da assíncrona → `test_suite_failure_keeps_streams_status_and_cleanup` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: wait final perde o status de falha da suíte → `test_suite_failure_keeps_streams_status_and_cleanup` vermelho (rc 1)
- 2026-11-28 20:53 · `R1` · R1 sabotage: trap EXIT antigo reposto depois da alocação → equivalente nesse ponto, com caminho já preenchido e mesmo rm; as doze sondas permanecem verdes
- 2026-11-28 20:58 · `R1` · A primeira descoberta, sobreposta à sabotagem, executou os testes, mas leu o lançador durante uma mutação e foi descartada. A prova final foi iniciada só após restaurar o arquivo.
- 2026-11-28 20:58 · `R1` · Os dois sensores nominais falharam no lançador original por timeout e rc -15. Em `c68a025`, 12 sondas dirigidas passaram, I1 devolveu `isolated`, R1 devolveu `verified` e a descoberta ampla terminou sem pulos (Ran 658 tests in 271.056s). O gate configurado passou.
- 2026-11-28 21:06 · `R2` · Achado #1 da r2 (HIGH): SIGTERM antes de `mktemp` removeu um diretório-canário herdado em `tmp_dir`, ao contrário da cópia da base. Sensor nominal de preservação e jornada ampla no Check.
- 2026-11-28 21:06 · `R3` · Achado #2 da r2 (MEDIUM): o líder saiu com TERM, mas o descendente do grupo manteve os descritores abertos após rc 143 e limpeza. Sensor nominal de encerramento do grupo e jornada ampla no Check.
- 2026-11-28 21:15 · `R2` · O gate inicial herdou GIT_DIR e GIT_WORK_TREE e as fixtures criaram 140 commits vazios, uma ref e sobrescreveram a configuração no Git privado. A base, as refs e a identidade privadas foram restauradas, com o índice intacto. O problema já consta no TODO para esta missão. Com as duas variáveis removidas somente para o TEST_CMD, a base e o delta passaram.
- 2026-11-28 21:15 · `R2` · R2 sabotage: inicialização vazia de tmp_dir removida antes do trap EXIT → test_sigterm_before_mktemp_preserves_inherited_directory vermelho pela perda do canário (rc 1). Controle de 13 sondas verde com grupo próprio, timeout de 15 s e teto de memória de 256 MiB.
- 2026-11-28 21:15 · `R2` · Em , a sonda nominal ficou verde com rc 143 do lançador, sem alocação nem início da suíte. I1 devolveu  e R2 devolveu . A descoberta ampla com /tmp/.git executou 658 testes em 300,456 s, sem pulos, incluindo os dois sensores críticos. O TEST_CMD desarmado passou com 155 testes da loja (3 pulos previstos), 144 do plugin e a validação de versões.
- 2026-11-28 21:15 · `R2` · Complemento da nota anterior: o commit de código é `49e7f71`. Os resultados literais omitidos foram `isolated` (I1) e `verified` (R2).
- 2026-11-28 21:23 · `R3` · A sonda nominal reproduziu rc 143 e limpeza, mas sem EOF em 0,3 s. O controle de 14 sondas passou em grupo próprio, com timeout de 15 s e teto de memória virtual de 256 MiB.
- 2026-11-28 21:23 · `R3` · R3 sabotage: condição antiga reposta, verificando apenas o PID líder → `test_sigterm_kills_resistant_descendant_after_suite_exits` vermelho pela falta de EOF em 0,3 s (rc 1).
- 2026-11-28 21:23 · `R3` · R3 sabotage: alternativa por PID removida, verificando apenas o grupo → `test_sigterm_immediately_after_fork_without_group_stops_suite` vermelho pelo prazo de 3 s do lançador (rc 1).
- 2026-11-28 21:23 · `R3` · Em `3519ba6`, I1 devolveu `isolated` e R3 devolveu `verified`. A descoberta ampla com `/tmp/.git` executou os dois sensores críticos (Ran 658 tests in 299.996s, OK, sem pulos). O TEST_CMD sem as variáveis do Git privado passou antes e depois da mudança com 155 testes da loja (3 pulos previstos), 144 do plugin e validação de versões.
2026-11-28 21:33 · `R4` · Achado 1 da r3 (MEDIUM): sob contenção, SIGTERM devolveu 143 e removeu o temporário antes de o descendente encerrar e entregar EOF em 13 de 15 tentativas. O Check exige observar a finalização sem espera extra e repetir a jornada ampla.
- 2026-11-28 21:44 · `R4` · Na base a96b268, a regressão falhou porque o lançador retornou antes de a sonda liberar SIGKILL. O verde verificou rc 143, pidfd pronto, EOF imediato nos dois fluxos e temporário ausente.
- 2026-11-28 21:44 · `R4` · R4 sabotage: laço de espera removido → test_sigterm_waits_for_resistant_descendant_before_returning vermelho por retorno prematuro (rc 1).
- 2026-11-28 21:44 · `R4` · R4 sabotage: ps sem listar threads → test_sigterm_waits_for_resistant_descendant_before_returning vermelho por retorno prematuro com thread viva (rc 1).
- 2026-11-28 21:44 · `R4` · R4 sabotage: filtro de grupo invertido → test_sigterm_waits_for_resistant_descendant_before_returning vermelho pelo prazo de 3 s do lançador (rc 1).
- 2026-11-28 21:44 · `R4` · R4 sabotage: filtro de zumbis removido → test_sigterm_waits_for_resistant_descendant_before_returning vermelho pelo prazo de 3 s mesmo após a saída do descendente (rc 1).
- 2026-11-28 21:44 · `R4` · R4 sabotage: pausa trocada por operação nula → test_sigterm_waits_for_resistant_descendant_before_returning vermelho por não ceder a CPU entre consultas (rc 1).
- 2026-11-28 21:44 · `R4` · No conteúdo de `bc0347b`, I1 devolveu `isolated`, R4 devolveu `verified` e a descoberta passou com Ran 658 tests in 293.500s, sem pulos. O TEST_CMD desarmado passou, com 155 testes da loja (3 pulos previstos), 144 do plugin e a validação de versões. O controle sob os mesmos tetos das sabotagens passou com 15 sondas.
- intervention: sdd run --phase REVIEW (the starting phase was forced from the CLI) — REVIEW — 2026-11-28 23:42 · written by the runner
- 2026-11-28 23:49 · R5 · r4 achado 1 MEDIUM: ps em modo BSD herdado ou com falha isolada faz o lançador tomar erro por grupo vazio. Na contenção com SIGKILL real, retornou 143 e limpou antes de pidfd e EOF em 6/6 contra 0/6 no controle.
- 2026-11-29 00:00 · `R5` · R5 sabotage: personalidade Linux removida → test_sigterm_waits_with_bsd_ps_personality vermelho por prazo de 3 s após liberar SIGKILL (rc 1).
- 2026-11-29 00:00 · `R5` · R5 sabotage: status de erro do ps descartado → test_sigterm_retries_after_failed_process_scan vermelho por retorno prematuro (rc 1).
- 2026-11-29 00:00 · `R5` · R5 sabotage: tarefas ativas ignoradas pelo awk → test_sigterm_retries_after_failed_process_scan vermelho por retorno prematuro (rc 1).
- 2026-11-29 00:00 · `R5` · R5 sabotage: saída do laço impedida com grupo vazio → test_sigterm_retries_after_failed_process_scan vermelho por prazo de 3 s após liberar SIGKILL (rc 1).
- 2026-11-29 00:00 · `R5` · R5 sabotage: pipeline anterior recolocado → test_sigterm_retries_after_failed_process_scan vermelho por retorno prematuro (rc 1).
- 2026-11-29 00:00 · `R5` · Em 5a2c45c, as duas regressões falharam por retorno prematuro. Em 5410bae, I1 devolveu isolated, R5 devolveu verified e a descoberta ampla com /tmp/.git passou com Ran 658 tests in 279.316s, OK, sem pulos. O TEST_CMD desarmado passou antes e depois com 155 testes da loja (3 pulos previstos), 144 do plugin e validação de versões. O controle das sabotagens passou com 17 sondas.

- 2026-11-29 00:36 · `R6` · Duas regressões em vermelho por timeout na base; em `ed9371e`, ambas verdes. A consulta descarta a opção legada, retenta erros e preserva o temporário se continuar sem confirmação. Passaram 19 testes dirigidos, TEST_CMD, Bash, ShellCheck e 658 testes no sandbox, rc 0 e sem pulos.
- 2026-11-29 00:55 · `DOCS` · README e guia da campanha alinhados ao lançador, K8 e TODO conferidos em `23a0b42`. Em `31550a3`, a descoberta ampla rodou 658 testes sem pulos, o TEST_CMD passou e as 19 sondas dirigidas ficaram verdes.
