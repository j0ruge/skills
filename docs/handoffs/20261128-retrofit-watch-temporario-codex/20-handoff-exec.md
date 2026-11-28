---
missao: 20261128-retrofit-watch-temporario-codex
fase: EXEC
status: done
sessao: 01a2248b-fcc5-7640-9885-835ac69beb95
data: 2026-11-28 20:58
gate: >-
  Em c68a025, `env -u GIT_DIR -u GIT_WORK_TREE bash -c 'source .sdd/config.sh; eval "$TEST_CMD"'` retornou 0. Adaptadores e catálogo válidos, 155 testes da loja com 3 pulos previstos, 144 testes de atribuição sem pulos e All checks passed na validação.
  `PYTHONPATH=tests/launcher python3 -B -m unittest test_retrofit_watch_launcher` executou 12 sondas com OK. O Check de R1 no checkpoint imprimiu verified.
  `test -e /tmp/.git && TMPDIR=/tmp bash scripts/test-retrofit-watch.sh` retornou 0, Ran 658 tests in 271.056s, OK, sem pulos.
---

# Handoff — EXEC — Suíte ampla da retrofit-watch no sandbox Codex

## TL;DR

R1 corrige o cancelamento no lançador, durante a criação do temporário e com a suíte ativa.
As 12 sondas dirigidas passaram e a descoberta ampla executou 658 testes sem pulos.
Para QA, basta repetir o Check de R1 e o gate da loja no sandbox. Não há serviço para subir.

## Estado do repo

- **Branch:** `plan/loja-l4-temporario-codex` — local, sem upstream configurado.
- **Último commit:** `c68a025` `fix(retrofit-watch): encerra a suíte e limpa o temporário ao cancelar` antes deste registro.
- **Working tree:** limpo na validação de `68b1ffa` e antes de escrever o registro de encerramento.
- **Base integrada:** `7ea8e8a` (pós-merge de L3), ancestral confirmado. Contém a correção `d414305`, o merge `2b37d8f` e a retirada da fixture do TODO em `201c385`.
- **Suíte:** `env -u GIT_DIR -u GIT_WORK_TREE bash -c 'source .sdd/config.sh; eval "$TEST_CMD"'` em `68b1ffa` → rc 0, 155 testes com 3 pulos previstos e 144 testes sem pulos. O validador concluiu com `All checks passed.`
- **E2E:** `test -e /tmp/.git && df -h /dev/shm` em `68b1ffa` → rc 0, marcador presente e 16 GiB disponíveis em `/dev/shm`.
- **Descoberta ampla:** `test -e /tmp/.git && TMPDIR=/tmp bash scripts/test-retrofit-watch.sh` em `68b1ffa` → rc 0, sem pulos.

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

Para verificar apenas R1, rode `PYTHONPATH=tests/launcher python3 -B -m unittest test_retrofit_watch_launcher`. O Check no
checkpoint executa as duas regressões nominais e a jornada ampla com `TMPDIR=/tmp`.

## Pendências / Decisions for a Human

Nenhuma decisão pendente.

## Riscos e não-feitos

- O lançador depende de `/dev/shm` gravável e fora de Git, conforme o plano. Sem esse pai, a preparação falha antes de Python.
- O lançador não consegue limpar após um SIGKILL dirigido a ele próprio.
- As três provas de distribuição com Bubblewrap ficaram fora desta execução no sandbox, conforme a configuração vigente.
- O item resolvido fica no TODO até o pós-merge. O registro no `KAIZEN_LOG.md` pertence à fase DOCS.

## Achados fora de escopo

- As variáveis `GIT_DIR` e `GIT_WORK_TREE` herdadas desviaram os Git das fixtures na primeira chamada direta do `TEST_CMD`. A suíte da loja mostrou 2 falhas, 147 erros e 3 pulos. Foram restauradas as refs alteradas pela execução e a árvore foi conferida contra `0fb5a07`. A repetição sem as duas variáveis passou, sem editar a configuração. A recorrência está em `TODO.md`, no item **A receita histórica de suíte do plano herda o Git privado do runner**.
