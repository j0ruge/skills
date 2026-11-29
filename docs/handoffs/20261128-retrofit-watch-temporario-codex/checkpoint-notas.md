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
