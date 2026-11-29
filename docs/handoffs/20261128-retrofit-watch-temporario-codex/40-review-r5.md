---
missao: 20261128-retrofit-watch-temporario-codex
fase: REVIEW
rodada: 5
status: done
sessao: 01a22465-9e15-7e23-aa3f-04beaec56f9a
data: 2026-11-29 00:27
gate: "Em 4136d46d73eed47787d22bec532e17533f6e9238, com a árvore limpa, TEST_CMD retornou 0. Adaptadores, catálogo e versões válidos, 155 testes da loja com três pulos configurados e 144 testes do Stop. As 17 sondas do lançador, bash -n, ShellCheck e o sensor do TODO com 37 itens passaram. O EXEC registrou 6/6 e 658 testes sem pulos em 5410bae. O gate de REVIEW fica abaixo da nota exigida pelo achado de cancelamento com erro persistente."
reviewed_head: 4136d46d73eed47787d22bec532e17533f6e9238
---

# Review — rodada r5 — Suíte ampla da retrofit-watch no sandbox Codex

## TL;DR

R5 corrige o retorno prematuro nos dois cenários da r4. A consulta precisa ter sucesso antes que a ausência de tarefas ativas autorize limpar.
Um achado MEDIUM permanece. Uma opção de compatibilidade do próprio procps sobrepõe a personalidade Linux e pode impedir indefinidamente o cancelamento.
As suítes e as 17 sondas passaram. Nota geral B.

## Nota da rodada

`sdd review-base` indicou `f02c9d8aa7136a9b029c5013fe660b731759295f`.
Três commits mudaram sete arquivos entre essa base e `4136d46d73eed47787d22bec532e17533f6e9238`.
Foram conferidos o lançador, a fixture de cancelamento, a receita na campanha e os registros de EXEC,
checkpoint e REVIEW. As mudanças de código e teste estão em `5410bae`. O commit candidato acrescenta
os registros de execução. O plugin e `.sdd/config.sh` ficaram fora do delta.

### Detecção de segredos

| Estado | Scanners | Escopo | Achados |
|---|---|---|---|
| `PASS` | regex e gitleaks, sem erros | Sete arquivos, 224 linhas adicionadas | 0 |

### Qualidade e riscos

`scripts/test-retrofit-watch.sh:32` conserva o retorno do `ps` ao capturar a saída.
O `&&` só encaminha a saída ao `awk` depois de uma consulta bem-sucedida. O filtro por PGID e estado
ignora tarefas em `Z` ou `X`. A presença de tarefa ativa ou um erro de consulta mantém a espera com
pausa de 0,01 s. A receita normal continua sem esse caminho de consulta.

### Cobertura de testes

| Prova | Revisão | Resultado |
|---|---|---|
| `TEST_CMD` de `.sdd/config.sh` | `4136d46` | rc 0. Adaptadores, catálogo e versões válidos, 155 testes da loja com três pulos previstos e 144 testes do Stop. |
| Sondas do lançador e verificações estáticas | `4136d46` | 17 sondas verdes, `bash -n` e ShellCheck com rc 0. O sensor do TODO confirmou 37 itens. |
| Regressões de R5 | `5a2c45c` e `5410bae` | Os dois casos falharam antes da correção pelo retorno prematuro e passaram depois. O EXEC registrou `verified` no Check de R5. |
| Descoberta ampla no sandbox | `5410bae` | rc 0, 658 testes, sem pulos. Os testes de colheita fora de Git e da fixture de duas skills passaram. EXEC 6/6. |

```bash
env -u GIT_DIR -u GIT_WORK_TREE TMPDIR=/var/tmp PYTHONDONTWRITEBYTECODE=1 \
  bash -c 'source .sdd/config.sh && eval "$TEST_CMD"'
PYTHONPATH=tests/launcher python3 -B -m unittest -v test_retrofit_watch_launcher
bash -n scripts/test-retrofit-watch.sh
shellcheck scripts/test-retrofit-watch.sh
test -e /tmp/.git && TMPDIR=/tmp bash scripts/test-retrofit-watch.sh
```

As medições da descoberta ampla e dos vermelhos são do EXEC. A revisão derivou o achado novo pelo
fluxo do Bash e pelo código da versão do procps, com evidência estática.

### Sincronia da documentação

`20-handoff-exec.md:189` registra a retenção do temporário quando a consulta falha persistentemente.
`docs/campaigns/20261125-loja-skills/campaign.md:43` apresenta o modo Linux como garantido diante
de outro modo herdado. A sobrescrita específica do achado 1 exige ajustar essa afirmação junto com
o lançador.

### Código morto e limpeza

As duas regressões usam o helper de cancelamento, aparecem na descoberta do módulo e são chamadas
explicitamente pelo Check de R5. Sem símbolos introduzidos sem uso ou tornados órfãos neste delta.

### Overall Grade

| Criterion | Grade | Rationale |
|---|---|---|
| Code Quality (Zen) | A | O `&&` mantém o status da coleta como condição da análise e concentra a espera num tratador. |
| Type Safety | A | A captura shell e a entrada do parser permanecem delimitadas. `bash -n` e ShellCheck passaram. |
| Error Handling | B | A personalidade ainda pode ser sobreposta pelo procps e transformar todo cancelamento nessa condição em espera infinita. |
| Security | A | A condição de erro impede a limpeza sem evidência da saída. A varredura do delta retornou zero achados. |
| Performance | A | O caminho normal não ganhou trabalho. O caminho de consulta funcional conserva a pausa ao esperar tarefas ativas. |
| Test Coverage | A | As duas regressões de R5 foram medidas antes e depois. Passaram as 17 sondas no candidato e os 658 testes no mesmo conteúdo do lançador. |
| Documentation | B | O EXEC registra a espera persistente. A garantia de personalidade na campanha é mais ampla que a implementação. |
| **Overall** | **B** | R5 corrige o retorno prematuro observado, mas ainda há uma condição concreta em que o cancelamento fica preso. |

## Achados da rodada

| # | Severidade | Achado | Onde |
|---|---|---|---|
| 1 | MEDIUM | O modo de compatibilidade `I_WANT_A_BROKEN_PS` do procps tem precedência sobre a personalidade Linux solicitada pelo lançador. A enumeração falha repetidamente e o laço não chega ao retorno nem à limpeza, inclusive se o grupo terminar. | `scripts/test-retrofit-watch.sh:32` |

No procps-ng 4.0.4, a presença da variável escolhe a personalidade `old` depois da leitura de
`PS_PERSONALITY`. `old` força o mesmo parser BSD em que `L` é exclusivo. Assim, a invocação do
lançador falha antes da enumeração. A opção vem do próprio procps da família medida no sandbox
e pode vir do ambiente do chamador. [Seleção de personalidade no procps-ng 4.0.4](https://gitlab.com/procps-ng/procps/-/blob/v4.0.4/src/ps/global.c#L339-384), [tratamento de `L` no parser BSD](https://gitlab.com/procps-ng/procps/-/blob/v4.0.4/src/ps/parser.c#L539-548), [seleção do parser e saída de erro](https://gitlab.com/procps-ng/procps/-/blob/v4.0.4/src/ps/parser.c#L1177-1229).

O mesmo laço conserva o temporário se qualquer componente da consulta falhar permanentemente.
Remover a variável de compatibilidade apenas do ambiente do `ps` corrige o caso concreto e
preserva as outras variáveis do chamador. Para uma falha persistente genérica, uma saída limitada
precisaria indicar erro de confirmação e conservar o temporário enquanto a saída do grupo for
incerta. Um limite de tentativas que autorize a limpeza repetiria o defeito da r4.

## Incrementos de conserto (R<n>)

| Proposta | Achado | Critério de aceite |
|---|---|---|
| R6 | 1 MEDIUM | A consulta preserva a personalidade Linux mesmo com o modo antigo herdado. A espera só libera a limpeza após confirmar a saída e continua se recuperando de um erro de consulta transitório. |

## O que virou incremento

R5 da r4 foi fechado em `5410bae` nos dois cenários do Check registrado. O achado 1 motiva o R6
proposto nesta rodada.

## O que foi refutado

A hipótese de que um erro de `ps` ainda libera a limpeza imediatamente foi descartada pelo `&&` e
pelos dois controles de R5 do EXEC. A consequência que restou sob falha permanente é a espera indefinida.

## Achados fora de escopo

Nenhum.

## Pendências / Decisions for a Human

Nenhuma.

### Ações recomendadas

- Críticos a consertar — nenhum.
- Altos a consertar — nenhum.
- Médios ou baixos a considerar — corrigir o ambiente da consulta e a afirmação correspondente na campanha.

### Custo da revisão

_Skill v2.27.38, dois agentes (`gpt-6.1-terra`), sete leituras integrais e 2–11 chamadas reportadas por agente. Conferência de código morto feita no delta. `installPath` do registro de plugins não conferido._
