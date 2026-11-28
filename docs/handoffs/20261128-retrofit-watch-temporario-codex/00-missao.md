---
missao: 20261128-retrofit-watch-temporario-codex
titulo: Rodar a suíte ampla da retrofit-watch no sandbox Codex com um temporário privado
data: 2026-11-28
versao:
branch: plan/loja-l4-temporario-codex
aprovacao: humano-2026-11-28
adr: none
ddd: n/a
qa:
kaizen_log:
campaign: 20261125-loja-skills
lot: L4
---

# Missão — Rodar a suíte ampla da retrofit-watch no sandbox Codex

## Problema (Gemba)

O `unittest` cria fixtures sob o diretório temporário do processo. No sandbox Codex, `/tmp/.git` é ancestral dessas fixtures. A guarda `_harvest_dir` resolve o caminho físico e recusa gravar a colheita dentro de Git. No HEAD de planejamento, `6a29d7b`, a sonda de L4 chamou essa guarda com `/tmp` e recebeu `StoreError`. O achado está em `TODO.md:229`.

O operador já mediu, em `sdd-codex --sandbox-check`, que `/tmp` aceita escrita, `/var/tmp` não aceita e `/dev/shm` oferece 15 GiB graváveis fora de Git. O mesmo teste de colheita que falhou sob `/tmp` passou com `TMPDIR=/dev/shm`. Essa medição cobre o teste dirigido. A prova da descoberta completa pertence ao EXEC de L4, depois da integração de L3.

## Métrica

Da raiz da loja, `bash scripts/test-retrofit-watch.sh` termina a descoberta completa no sandbox real com `Ran N tests`, `N > 0`, `OK` e código 0 na base integrada com L3. A saída identifica a execução bem-sucedida do teste de escrita e recusa da colheita. Cada chamada usa um filho privado de `/dev/shm` e o remove ao sair. Uma prova curta de falha confirma que stdout, stderr e um código sentinela 37 chegam intactos ao chamador.

## Resultado esperado

Quem mantém a loja encontra um único comando para repetir a suíte ampla. Pode invocá-lo mesmo que o processo tenha herdado `TMPDIR=/tmp` e as variáveis do Git privado do runner. Se o pai escolhido estiver indisponível ou sob Git, a entrada termina antes da suíte e explica o motivo em stderr. O comando continua sob demanda.

## Fora de escopo

Ficam fora de L4 mudanças em `_inside_repo`, `_harvest_dir`, nas fixtures, na seleção de testes do plugin, em `/tmp/.git`, no kit SDD, em configurações globais e em `.sdd/config.sh`. A correção da fixture de duas skills e a limpeza de seu achado pertencem a L3. Distribuição do plugin, publicação e suporte a outros pais temporários também ficam fora do lote.

## Gate PLAN-AUTO

| # | Critério | Status | Evidência |
|---|---|---|---|
| a | Grill sem perguntas abertas não endereçadas | ✅ | O relay registrou a opção recomendada de pai fixo sob delegação full. |
| b | Checklist kaizen completo e DDD aplicado ou justificado | ✅ | K1–K8 abaixo. DDD n/a para um comando de manutenção. |
| c | Plano passa no teste de autocontenção | ✅ | Os três arquivos identificam a base, a condição de início, o comando de descoberta, a sonda, a prova no sandbox e o ciclo do TODO. |
| d | Todo incremento tem Check executável vermelho no HEAD pelo `--red` do kit | ✅ | `--red` mediu I1 em `6a29d7b` e em `7ea8e8a`, com `probe_rc=1` contra `isolated`. A segunda base contém o merge e o pós-merge de L3. |
| e | Versão confirmada ou Jira desabilitado | ✅ | `JIRA_ENABLED=false`. |
| f | ADR decidido | ✅ | `adr: none`. Um lançador local e reversível não muda a arquitetura nem o contrato de produção. |

## Checklist kaizen (`kaizen-software`)

| # | Item | Status | Nota |
|---|---|---|---|
| K1 | Gemba | ✅ | Guarda, teste existente, receita histórica e recusa real de `/tmp` conferidos. |
| K2 | Problema com métrica | ✅ | Descoberta ampla verde, isolamento privado, limpeza e propagação do resultado. |
| K3 | Desperdícios cortados | ✅ | Um pai comprovado, uma entrada, nenhuma busca automática de locais. |
| K4 | Fatiamento verificável | ✅ | I1 entrega e verifica a jornada completa. |
| K5 | Check por artefato | ✅ | A sonda lê o temporário que o processo da suíte recebeu e verifica sua remoção. |
| K6 | Jidoka | ✅ | Falha de preparação, descoberta incompleta ou divergência de saída ou código impede encerrar I1. |
| K7 | SDCA | ✅ | Comando versionado e documentado junto à instrução operacional da campanha. |
| K8 | Registro no KAIZEN_LOG | ✅ | DOCS registrará o antes, o depois medido e o comando, citando esta missão. |

## Checklist DDD (`ddd`) — condicional

n/a — sem toque de domínio. A mudança prepara o ambiente do processo de testes. A política de colheita e os contratos entre módulos continuam sob os testes existentes.

## Decisões do grill (não re-litigar)

1. Question 106fbdd255c043518228ec357d7250e6
   - question: Como a entrada da suíte ampla deve escolher o diretório temporário?&#10;&#10;A) Usar \`/dev/shm\` no sandbox Codex (recomendada). O comando cria ali um diretório privado por execução, remove-o ao terminar e falha com uma mensagem clara se o local estiver indisponível ou dentro de Git. É a menor opção para reproduzir a prova já feita.&#10;&#10;B) Permitir também que o operador indique outro diretório pai. O comando usa \`/dev/shm\` por padrão e aplica as mesmas verificações ao caminho informado. Isso permite repetir a suíte em hosts sem \`/dev/shm\`, mas acrescenta uma opção a documentar e testar.
   - answer: (other: A) Usar \`/dev/shm\` no sandbox Codex (recomendada). O comando cria ali um diretório privado por execução, remove-o ao terminar e falha com uma mensagem clara se o local estiver indisponível ou dentro de Git. É a menor opção para reproduzir a prova já feita.)

## Pendências para o humano

O relay materializou o plano e o worker mediu o vermelho no worktree. O aceite usa a delegação full e a base integrada de L3.
