---
missao: 20261128-retrofit-watch-temporario-codex
fase: EXEC
status: done
sessao: 01a22535-f911-7a02-ab31-bf762626ce4c
data: 2026-11-29 00:36
gate: "Em ed9371e, TEST_CMD rc 0 com 155 testes da loja (3 pulos configurados) e 144 do Stop. As 19 sondas do lançador e ShellCheck passaram. A descoberta ampla pelo sdd-codex --sandbox-check retornou 0, com 658 testes em 267.118 s, sem pulos e com os dois sensores críticos verdes."
---

# Handoff — EXEC — Suíte ampla da retrofit-watch no sandbox Codex

## TL;DR

R6 restringe o ambiente da consulta do grupo e preserva o temporário se as falhas persistirem. O launcher devolve o código do sinal e informa o caminho em stderr.
O gate da loja, as 19 sondas dirigidas e a descoberta ampla de 658 testes passaram. O Check de R6 cobre os dois casos novos.

## Estado do repo

- **Branch:** `plan/loja-l4-temporario-codex` — local, sem upstream configurado.
- **Último commit de produto:** `ed9371e` `Limita as tentativas de confirmar a saída do grupo`.
- **Working tree:** limpa nas verificações de R6.
- **Base integrada:** `7ea8e8a` (pós-merge de L3), ancestral confirmado. Contém a correção `d414305`, o merge `2b37d8f` e a retirada da fixture do TODO em `201c385`.
- **Suíte:** `env -u GIT_DIR -u GIT_WORK_TREE TMPDIR=/var/tmp PYTHONDONTWRITEBYTECODE=1 bash -c 'source .sdd/config.sh && eval "$TEST_CMD"'` em `ed9371e` → rc 0, 155 testes da loja com três pulos previstos, 144 testes de atribuição sem pulos e `All checks passed.` na validação.
- **E2E:** `test -e /tmp/.git && df -h /dev/shm` em `68b1ffa` → rc 0, marcador presente e 16 GiB disponíveis em `/dev/shm`.
- **Descoberta ampla:** `sdd-codex --sandbox-check` com `test -e /tmp/.git && TMPDIR=/tmp bash scripts/test-retrofit-watch.sh` em `ed9371e` → rc 0, 658 testes sem pulos.

```text
test_second_skill_of_the_same_plugin_is_recorded (test_auto_mode.AutoStopTest.test_second_skill_of_the_same_plugin_is_recorded) ... ok
test_write_harvest_is_private_and_outside_repos (test_auto_store.HarvestTest.test_write_harvest_is_private_and_outside_repos) ... ok
Ran 658 tests in 293.545s
OK
```

## O que foi feito

- `68b1ffa` — adiciona o lançador e documenta a execução sob demanda. A guarda de colheita continua intacta.
- `ebd8642` — vincula o TODO do temporário ao conserto e registra a recorrência das variáveis Git herdadas.

O Check de I1 passou de `probe_rc=1` em `0fb5a07`, com a recusa de `/tmp`, a `isolated` em `68b1ffa`. A sonda chama a guarda real e verifica o modo `0700` e a remoção do diretório. A prova curta do plano confirmou rc 37, stdout e stderr idênticos byte a byte e a remoção após falha. A recusa com marcador ancestral e a falha simulada de `mktemp` não iniciaram Python. Sinais SIGINT e SIGTERM ao grupo da execução removeram o filho e retornaram 130 e 143, respectivamente.

`git diff 7ea8e8a HEAD -- plugins/retrofit-watch .sdd/config.sh` não produziu saída. O validador de `TODO.md` aceitou 37 itens com suas âncoras.

### Rodada r1 — cancelamento

- `c68a025` — cobre os achados #1 e #2. O lançador instala os traps antes de criar o
  temporário e aguarda o caminho antes da limpeza. Com a suíte ativa, encaminha TERM ao grupo
  dedicado, força o encerramento se o processo não reagir e espera sua saída antes de limpar.

No código original, o SIGTERM só ao PID com suíte ativa excedeu o prazo de 3 s. Durante
`mktemp`, o lançador saiu com -15 e deixou o diretório. As duas regressões passaram
com rc 143 após a correção. As demais sondas cobrem os outros sinais, as janelas junto ao
fork, a escalada e o diagnóstico de falha da criação. A prova de I1 em
`01-plano.md § Green` também foi repetida e confirmou stdout, stderr e rc 37 byte a byte,
com remoção do diretório.
A matriz de sabotagem em `checkpoint-notas.md` registra os vermelhos e a única
reposição equivalente, a do trap antigo já depois da alocação.

O Check de R1 imprimiu `verified` e a sonda de I1 manteve `isolated`. A descoberta real
em `c68a025` confirmou as mesmas jornadas de colheita e L3:

```text
test_second_skill_of_the_same_plugin_is_recorded (test_auto_mode.AutoStopTest.test_second_skill_of_the_same_plugin_is_recorded) ... ok
test_write_harvest_is_private_and_outside_repos (test_auto_store.HarvestTest.test_write_harvest_is_private_and_outside_repos) ... ok
Ran 658 tests in 271.056s
OK
```

`bash -n scripts/test-retrofit-watch.sh` e `shellcheck scripts/test-retrofit-watch.sh`
retornaram 0. O diff contra `7ea8e8a` continua vazio para o plugin e `.sdd/config.sh`.

### Rodada r2 — preservação do temporário e encerramento do grupo

- `49e7f71` (R2) — inicializa o caminho antes de instalar o trap de saída. A sonda mostrou
  que SIGTERM antes de `mktemp` devolve 143 sem apagar o canário herdado nem iniciar a suíte.
- `3519ba6` (R3) — verifica o grupo antes de decidir se envia SIGKILL e preserva a alternativa
  por PID junto ao fork. A regressão confirma que o descendente recebeu TERM no grupo e
  continuou ativo após a saída do líder. No vermelho, o lançador saiu 143, removeu o
  temporário e não entregou EOF em 0,3 s. No verde, o mesmo cancelamento termina com 143,
  temporário ausente, EOF e confirmação de saída do descendente via `pidfd`.

As duas sabotagens foram verificadas com grupo de teste próprio, limite de 15 s e teto
de memória virtual de 256 MiB. Restaurar a condição antiga fez a sonda de EOF falhar.
Remover a alternativa por PID fez falhar a sonda da janela sem grupo.

A jornada ampla do Check de R3 devolveu `verified` com `/tmp/.git` presente:

```text
test_second_skill_of_the_same_plugin_is_recorded (test_auto_mode.AutoStopTest.test_second_skill_of_the_same_plugin_is_recorded) ... ok
test_write_harvest_is_private_and_outside_repos (test_auto_store.HarvestTest.test_write_harvest_is_private_and_outside_repos) ... ok
Ran 658 tests in 299.996s
OK
```

`bash -n scripts/test-retrofit-watch.sh` e `shellcheck scripts/test-retrofit-watch.sh`
retornaram 0. O diff contra `7ea8e8a` continua vazio para o plugin e `.sdd/config.sh`.

### Rodada r3 — espera pela saída do grupo

- `bc0347b` (R4) — depois de aguardar o líder, o lançador verifica as tarefas do grupo
  até não haver nenhuma viva. A varredura inclui threads, ignora zumbis e pausa entre
  consultas. A limpeza e o retorno só ocorrem depois dessa espera.

Na base `a96b268`, a regressão falhou porque o lançador retornou enquanto a sonda ainda
segurava a entrega de SIGKILL. Com o conserto, a sonda confirmou o temporário presente
antes de liberar o sinal ao grupo. Assim que recebeu 143, observou o `pidfd` pronto,
EOF nos dois fluxos sem conceder espera adicional e o temporário ausente. Um pai fora
do grupo mantém o descendente zumbi durante as verificações. A sonda também mantém
uma thread viva com o líder de threads já zumbi antes de liberar o sinal.

As cinco sabotagens ficaram vermelhas com grupo próprio do teste, timeout de 15 s e
teto de memória virtual de 256 MiB. As causas estão nas notas de execução. O controle
sem mutação executou 15 sondas. `bash -n scripts/test-retrofit-watch.sh` e
`shellcheck scripts/test-retrofit-watch.sh` retornaram 0. O diff contra `7ea8e8a`
segue vazio para o plugin e `.sdd/config.sh`.

O Check de R4 devolveu `verified`. A jornada ampla com `/tmp/.git` presente não teve pulos:

```text
test_second_skill_of_the_same_plugin_is_recorded (test_auto_mode.AutoStopTest.test_second_skill_of_the_same_plugin_is_recorded) ... ok
test_write_harvest_is_private_and_outside_repos (test_auto_store.HarvestTest.test_write_harvest_is_private_and_outside_repos) ... ok
Ran 658 tests in 293.500s
OK
```

### Rodada r4 — falhas na consulta de processos

- `5410bae` — fixa a personalidade Linux apenas na chamada de `ps` e só permite que
  uma consulta bem-sucedida, sem tarefas ativas no grupo, encerre a espera.

Em `5a2c45c`, as duas regressões falharam pelo retorno prematuro em 2.160 s. No
conserto, passaram em 2.775 s no Check de R5. A primeira usa o `ps` real com
`PS_PERSONALITY=bsd` herdado. A segunda injeta um erro de código 2 na primeira
consulta e exige uma nova consulta bem-sucedida antes de liberar SIGKILL. Ambas
retêm a saída do descendente e conferem o temporário enquanto ele está vivo.
Ao liberar SIGKILL, exigem 143, `pidfd` pronto, EOF imediato nos dois fluxos e
remoção do temporário.

As cinco sabotagens ficaram vermelhas com grupo próprio, timeout de 15 s com
SIGKILL 2 s depois e teto de memória virtual de 256 MiB. As causas estão nas
notas de execução. `bash -n scripts/test-retrofit-watch.sh` e
`shellcheck scripts/test-retrofit-watch.sh` retornaram 0. O diff contra
`7ea8e8a` segue vazio para o plugin e `.sdd/config.sh`.

O Check de R5 devolveu `verified` com `/tmp/.git` presente e sem pulos:

```text
test_second_skill_of_the_same_plugin_is_recorded (test_auto_mode.AutoStopTest.test_second_skill_of_the_same_plugin_is_recorded) ... ok
test_write_harvest_is_private_and_outside_repos (test_auto_store.HarvestTest.test_write_harvest_is_private_and_outside_repos) ... ok
Ran 658 tests in 279.316s
OK
```

### Rodada r5 — falha persistente da consulta

As duas sondas de R6 fizeram timeout na base revisada. Em `ed9371e`, ambas passaram. A consulta remove a opção legada apenas do seu próprio ambiente. O cancelamento só limpa após confirmar a ausência de tarefas ativas. Se a confirmação continuar indisponível após 50 falhas consecutivas, o launcher preserva o temporário, informa o caminho em stderr e devolve o código do sinal.

Foram 19 sondas dirigidas verdes. A prova ampla no sandbox executou 658 testes em 267.118 s, sem pulos, com a fixture de L3 e a colheita verdes.

## Artefatos

| Arquivo | O que contém |
|---|---|
| `scripts/test-retrofit-watch.sh` | Entrada Bash que isola e cancela a descoberta ampla. |
| `tests/launcher/test_retrofit_watch_launcher.py` | Sondas sob demanda de sinais, espera e limpeza. |
| `docs/campaigns/20261125-loja-skills/campaign.md` | Receita de operação no sandbox Codex. |
| `docs/handoffs/20261128-retrofit-watch-temporario-codex/checkpoint.md` | Check de isolamento e SHA da implementação. |
| `TODO.md` | Marca de resolução até a limpeza pós-merge e recorrência do Git herdado. |

## Boot da próxima fase

Leia `00-missao.md`, `01-plano.md` e `checkpoint.md` deste diretório. A jornada alterada é o comando de manutenção da suíte. Não há serviço para subir nem mudança no plugin distribuído.

No sandbox Codex, da raiz da loja, execute `test -e /tmp/.git && TMPDIR=/tmp bash scripts/test-retrofit-watch.sh`. Confira a última seção do plano se a prova for repetida a partir do host. Verifique o rc, o resumo e as duas linhas de teste crítico acima. O § Green de I1 em `01-plano.md` contém a prova do código sentinela. Para repetir o gate configurado em um shell com Git privado herdado, use `env -u GIT_DIR -u GIT_WORK_TREE bash -c 'source .sdd/config.sh; eval "$TEST_CMD"'`.

Para repetir as 19 sondas de cancelamento e limpeza, rode
`PYTHONPATH=tests/launcher python3 -B -m unittest -v test_retrofit_watch_launcher`.
O Check de R6 cobre a opção legada herdada e a indisponibilidade persistente da consulta.
R5 cobre modo BSD herdado e falha recuperável. R4 cobre a espera no cenário nominal.
O Check de R2 cobre SIGTERM antes de `mktemp` e o de I1 confirma o isolamento e a limpeza.

## Pendências / Decisions for a Human

Nenhuma decisão pendente.

## Riscos e não-feitos

- O lançador depende de `/dev/shm` gravável e fora de Git, conforme o plano. Sem esse pai, a preparação falha antes de Python.
- O lançador não consegue limpar após um SIGKILL dirigido a ele próprio.
- A espera cobre o grupo dedicado no Linux. Uma tarefa nele que ainda não possa reagir a SIGKILL
  adia a limpeza até encerrar. Processos que migram para outro grupo não estão cobertos.
- Após 50 falhas consecutivas de consulta, o launcher devolve o código do sinal e informa
  o caminho do temporário preservado em stderr.
- As três provas de distribuição com Bubblewrap ficaram fora desta execução no sandbox, conforme a configuração vigente.
- O item resolvido fica no TODO até o pós-merge. O registro no `KAIZEN_LOG.md` pertence à fase DOCS.

## Achados fora de escopo

- As variáveis `GIT_DIR` e `GIT_WORK_TREE` herdadas desviaram os Git das fixtures na primeira chamada direta do `TEST_CMD`. A suíte da loja mostrou 2 falhas, 147 erros e 3 pulos. Foram restauradas as refs alteradas pela execução e a árvore foi conferida contra `0fb5a07`. A repetição sem as duas variáveis passou, sem editar a configuração. A recorrência está em `TODO.md`, no item **A receita histórica de suíte do plano herda o Git privado do runner**.
