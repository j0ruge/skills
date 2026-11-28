---
missao: 20261128-retrofit-watch-fixture-duas-skills
data: 2026-11-28
---

# Plano — Provar o modo manual quando o plugin carrega duas skills full

## Contexto verificado (não re-descobrir)

Executar na raiz de `j0ruge/skills`. Nos comandos de inspeção abaixo, definir `T=plugins/retrofit-watch/skills/retrofit-watch/tests`.

- `git branch --show-current` → `plan/loja-l3-duas-skills`. `git rev-parse HEAD origin/main` → `6a29d7b8613866940fb1fbf846c45f221ec888f3` nas duas linhas. `git diff --exit-code origin/main -- "$T/test_auto_mode.py"` → saída vazia, rc 0.
- `rg -n '^(DEFAULT_BRANCH|OUTPUT_LANG|JIRA_ENABLED)=' .sdd/config.sh` → `3:DEFAULT_BRANCH="main"`, `4:OUTPUT_LANG="pt-BR"`, `7:JIRA_ENABLED=false`.
- `rg -n 'class AutoStopTest|def test_second_skill_of_the_same_plugin_is_recorded' "$T/test_auto_mode.py"` → classe na linha 38, método na 203. `sed -n '203,213p' "$T/test_auto_mode.py"` → duas chamadas a `skill_via_tool`, `cli` na primeira, seis eventos `tool()`, Stop com `BYPASS` e quatro asserções nas linhas 210–213.
- `sed -n '143,160p' "$T/test_retrofit_watch.py"` → `skill_via_tool` usa `toolu_s` na chamada, no resultado e nos metadados. `identified_load(name, path, message_id, call_id)` preenche `message.id` e propaga `call_id` aos três registros. `sed -n '1,23p' "$T/test_auto_mode.py"` → o bloco de imports de `test_retrofit_watch` já traz `skill_via_tool` e `with_entrypoint`.
- `rg -n 'A fixture de duas skills full|RECURRED 6:.*R17' TODO.md` → título na linha 214 e recorrências I2, I3, I4, R15, R16 e R17 na linha 220. `sed -n '214,220p' TODO.md` → o item aponta para o método na linha 203 e cita a base histórica `6d72029`.
- O Check de I1 passou pela validação estrutural do kit sobre a tabela em memória. `tests/check-checkpoint.sh --check` → `1 row(s), 0 under the anchor rule, none blind`, rc 0. `findmnt -T /tmp -no TARGET,VFS-OPTIONS` → `/` com `ro`. `sed -n '70,76p' "$T/test_retrofit_watch.py"` → `World` cria a fixture com `tempfile.mkdtemp`. O controle verde foi confirmado pelo worker. Antes de aprovar, ele executou o método e o `--red` no worktree. O sensor imprimiu `1` contra `0`, e o método falhou pela ausência de `pr-review`.

## Arquitetura da mudança

Aplicar a regra da Ponytail de reutilizar o que o projeto já oferece. `identified_load` já constrói uma carga coerente. O Stop pode receber o transcript pelo mesmo `HookHarness` e as quatro asserções existentes continuam sendo a prova. Os únicos arquivos funcionais ou de registro tocados são `plugins/retrofit-watch/skills/retrofit-watch/tests/test_auto_mode.py` e `TODO.md`. [Contrato original da Ponytail](https://github.com/DietrichGebert/ponytail/blob/main/skills/ponytail/SKILL.md)

## Incrementos

### I1 — Corrigir as duas cargas e registrar a resolução

1. **Vermelho.** Após materializar os rascunhos e antes de editar a fixture, definir `C=docs/handoffs/20261128-retrofit-watch-fixture-duas-skills/checkpoint.md` e `K=/home/joruge/.wt/sdd-kit-8a56249/tests`. Executar `bash "$K/check-checkpoint.sh" --check "$C"` e `bash "$K/check-checkpoint.sh" --red "$C"`. Executar também o método diretamente para ler o diagnóstico que o kit suprime: `PYTHONDONTWRITEBYTECODE=1 python3 "$T/test_auto_mode.py" AutoStopTest.test_second_skill_of_the_same_plugin_is_recorded`. Esperar um teste executado, rc 1, com `pr-review` ausente na comparação de `entry['skills']`. Erro de import, Git ou temporário não serve como vermelho. Se a base já passar, parar e registrar a divergência.
2. **Correção.** Acrescentar `identified_load` ao import existente de `test_retrofit_watch`. Só no método alvo, substituir as duas chamadas a `skill_via_tool` por `identified_load`, mantendo os nomes e caminhos. Usar, por exemplo, `msg_1` e `toolu_1` na carga de `coderabbit-pr`, `msg_2` e `toolu_2` na de `pr-review`. Manter `with_entrypoint(..., 'cli')` na primeira carga, `manual=['pr-review']`, os seis eventos, `mode=BYPASS` e as quatro asserções intactas. Os demais testes continuam usando o helper que já importavam.
3. **Verde.** Repetir o mesmo método. Exigir `Ran 1 test`, `OK` e rc 0. Conferir com `git diff -- "$T/test_auto_mode.py"` que o diff se limita ao import e às duas cargas. Se o Check continuar vermelho, registrar o diagnóstico e parar antes de alterar o produto ou fechar o achado.
4. **Registrar o hash.** Fazer o commit só da fixture, com mensagem em português explicando a colisão. Capturar imediatamente `fix=$(git rev-parse --short HEAD)` e conferir `git show "$fix" -- "$T/test_auto_mode.py"`. No item **A fixture de duas skills full do mesmo plugin já falha na base**, inserir `RESOLVED by ` seguido do valor literal de `$fix` na última linha do corpo anterior a `Fonte:`. Encurtar a antiga orientação investigativa nessa linha se necessário. Conservar título, fonte, caixa aberta e linha `RECURRED 6` integral. Conferir com `rg -n 'def test_second_skill_of_the_same_plugin_is_recorded' "$T/test_auto_mode.py"` e ajustar a âncora do próprio item se o import tiver deslocado o método.
5. **Encerrar I1.** Conferir `git diff -- TODO.md` e `bash "$K/check-todo.sh" --check TODO.md`. Fazer o commit de registro sem emendar o da fixture. Conferir que o hash literal registrado resolve para o commit da fixture com `git show --oneline <hash-do-TODO> -- "$T/test_auto_mode.py"`. Por último, preencher `Commit` com o hash curto do commit da fixture e marcar I1 `done`. O fechamento documental pertence ao mesmo incremento.

**Check:** `PYTHONDONTWRITEBYTECODE=1 python3 plugins/retrofit-watch/skills/retrofit-watch/tests/test_auto_mode.py AutoStopTest.test_second_skill_of_the_same_plugin_is_recorded; echo $?` → `0`. O unittest envia o diagnóstico a stderr e o Check imprime o código de saída em stdout.

**Sensor durável:** o método versionado executa o hook e observa o estado, a razão manual, a saída e o efeito no disco. Chamá-lo pelo nome garante que esse caso específico rodou.

**Reversível por:** reverter primeiro o commit de registro e depois o da fixture para restaurar o achado aberto e o transcript anterior.

## Riscos e não-feitos

| Risco | Probabilidade | Mitigação |
|---|---|---|
| Um erro de ambiente produzir rc 1 e parecer a falha esperada | Presente neste sandbox | No aceite, ler o traceback do método isolado e exigir a comparação de skills antes de editar. |
| O TODO citar o commit de registro ou perder o histórico | Baixa | Capturar o hash logo após o commit da fixture e revisar o diff de um único item antes do commit seguinte. |

## Verificação end-to-end

Com os dois commits presentes, o método dirigido deve executar uma vez e passar. Ler o trecho com `sed -n '/^\- \[ \] \*\*A fixture de duas skills full do mesmo plugin/,/^$/p' TODO.md`. Confirmar `RESOLVED by` com o hash da fixture, as seis entradas originais e a âncora do método. Abrir o commit citado e verificar as duas cargas e a preservação das asserções. Esse conjunto demonstra a métrica de L3.
