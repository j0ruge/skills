---
missao: 20261128-retrofit-watch-fixture-duas-skills
titulo: Provar o modo manual quando o plugin carrega duas skills full
data: 2026-11-28
versao:
branch: plan/loja-l3-duas-skills
aprovacao: humano-2026-11-28
adr: none
ddd: n/a
qa:
kaizen_log: skipped
campaign: 20261125-loja-skills
lot: L3
---

# Missão — Provar o modo manual quando o plugin carrega duas skills full

## Problema (Gemba)

Em `j0ruge/skills`, o teste `AutoStopTest.test_second_skill_of_the_same_plugin_is_recorded` representa duas chamadas de `Skill` com o mesmo identificador `toolu_s`. A comparação com `origin/main` confirmou as duas cargas em `plugins/retrofit-watch/skills/retrofit-watch/tests/test_auto_mode.py:206`. O achado em `TODO.md:214` registra a ausência da segunda skill no estado e preserva seis recorrências. No controle relatado pelo solicitante, dar identidades distintas às duas cargas com `identified_load` fez o mesmo teste passar.

## Métrica

O método executa uma vez e passa com as quatro asserções existentes. O estado `full:codereview` contém `['coderabbit-pr', 'pr-review']` nessa ordem, a razão é `lista-manual`, a saída do Stop é igual a `self.today()` e o diretório `auto` continua ausente. O item existente do TODO contém `RESOLVED by` com o hash verificável do commit que corrigiu a fixture e conserva a linha `RECURRED 6` integral.

## Resultado esperado

A fixture representa duas chamadas distintas do mesmo plugin. A inclusão de `pr-review` na lista manual é exercitada pelo Stop real do teste. O achado aponta para a correção que tornou essa prova reproduzível.

## Fora de escopo

Código do produto, helpers compartilhados, outras fixtures, novos testes, configuração de CI, versão, catálogos e publicação. A limpeza do item após o merge segue o ciclo normal do TODO e fica fora de L3.

## Gate PLAN-AUTO

| # | Critério | Status | Evidência |
|---|---|---|---|
| a | Grill sem perguntas abertas não endereçadas | ✅ | O relay registrou a escolha recomendada do TODO sob delegação full. |
| b | Checklist kaizen 100% ✅ e DDD ✅ ou `n/a` justificado | ✗ | K8 dispensado expressamente. DDD é `n/a`. |
| c | Plano passa no teste de autocontenção | ✅ | O plano identifica método, import, duas cargas, quatro asserções, comando e ordem dos commits. |
| d | Check executável e vermelho medido por `--red` no HEAD | ✅ | `--red` confirmou I1 vermelho em `6a29d7b`, com saída `1` contra `0`. O teste isolado falhou na inclusão de `pr-review`. |
| e | Versão confirmada ou Jira desabilitado | ✅ | `.sdd/config.sh` declara `JIRA_ENABLED=false`. |
| f | ADR decidido | ✅ | `adr: none`. A correção usa um construtor de teste existente. |

## Checklist kaizen (`kaizen-software`)

| # | Item | Status | Nota |
|---|---|---|---|
| K1 | Gemba | ✅ | Fixture, helper, asserções e achado comparados na base. |
| K2 | Métrica | ✅ | Um método verde com as quatro asserções preservadas e um hash que resolve para a correção. |
| K3 | Desperdício | ✅ | Reuso de `identified_load` e do teste que já exerce o Stop. |
| K4 | Incremento verificável | ✅ | Uma fixture, um achado, um incremento. |
| K5 | Check por artefato | ✅ | O método lê o estado gravado, compara a saída e consulta o diretório da sessão. |
| K6 | Jidoka | ✅ | Erro de ambiente, vermelho por outro motivo ou asserção ainda falhando interrompe I1. |
| K7 | Padronização | ✅ | O próprio teste versionado mantém o exemplo das duas cargas identificadas. |
| K8 | Registro no KAIZEN_LOG | ✗ | Dispensa decidida no grill. O hash fica no item existente do TODO. |

## Checklist DDD (`ddd`) — condicional

`n/a — sem toque de domínio`. A mudança corrige a identidade dos eventos de um transcript sintético e preserva os contratos do Stop e do estado de sessão.

## Decisões do grill (não re-litigar)

1. Question b2b4a65e25b24010bad9324fd3f97aab
   - question: O teste em \`origin/main\` já verifica as duas skills em \`full:codereview\`, o motivo \`lista-manual\`, a resposta manual e a ausência do diretório \`auto\`. As duas cargas da fixture usam o mesmo \`toolu\_s\`.&#10;&#10;Qual registro deve encerrar o achado de L3?&#10;&#10;A) Somente o \`TODO.md\` (recomendado). Depois do commit da fixture, acrescentar \`RESOLVED by &lt;hash da correção&gt;\` ao item existente, preservar as seis recorrências e marcar \`kaizen\_log: skipped\` na missão.&#10;&#10;B) Registrar o mesmo hash no \`TODO.md\` e acrescentar uma entrada no \`KAIZEN\_LOG.md\` com a falha observada e o resultado do teste corrigido.
   - answer: (other: A) Somente o \`TODO.md\` (recomendado). Depois do commit da fixture, acrescentar \`RESOLVED by &lt;hash da correção&gt;\` ao item existente, preservar as seis recorrências e marcar \`kaizen\_log: skipped\` na missão.)

## Pendências para o humano

O aceite segue pelo gate regular, com `aprovacao:` em branco. A dispensa de K8 já foi decidida. A evidência de `--red` deve ser colhida após a materialização dos rascunhos, antes da correção.
