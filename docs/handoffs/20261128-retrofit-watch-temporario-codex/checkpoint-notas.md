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
