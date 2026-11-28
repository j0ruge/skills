---
missao: 20261128-retrofit-watch-temporario-codex
data: 2026-11-28
---

# Plano — Suíte ampla da retrofit-watch no sandbox Codex

## Contexto verificado (não re-descobrir)

- `git branch --show-current` → `plan/loja-l4-temporario-codex`. `git rev-parse --short HEAD` → `6a29d7b`. Essa é a base do PLAN enquanto L3 executa.
- `cat .sdd/config.sh` → `DEFAULT_BRANCH="main"`, `OUTPUT_LANG="pt-BR"`, `JIRA_ENABLED=false`. `rg -n 'test_retrofit_watch.py' .sdd/config.sh` → linha 11, com descoberta do plugin limitada a `test_retrofit_watch.py` no `TEST_CMD`.
- `rg -n 'A suíte ampla da retrofit-watch|A fixture de duas skills full' TODO.md` → `229` para o temporário de L4 e `214` para a fixture de L3. `rg -n 'RESOLVED by' TODO.md` → linha 5, que exige o hash da correção e prevê retirada após o merge.
- `rg -n 'def _inside_repo|def _harvest_dir' plugins/retrofit-watch/skills/retrofit-watch/scripts/rw_store.py` → `316` e `328`. `sed -n '315,333p' plugins/retrofit-watch/skills/retrofit-watch/scripts/rw_store.py` → teste de `.git` no próprio caminho e nos pais, aplicado após `realpath`. Ele detecta inclusive um marcador que `git rev-parse` não reconheça como repositório válido.
- `rg -n 'class HarvestTest|def test_write_harvest_is_private_and_outside_repos' plugins/retrofit-watch/skills/retrofit-watch/tests/test_auto_store.py` → linhas `142` e `470`. `sed -n '470,489p'` no mesmo arquivo mostra a escrita privada bem-sucedida, a recusa dentro de um repo criado pela fixture e a asserção de ausência do arquivo recusado.
- `rg -n 'Desarme .*GIT_DIR|env -u GIT_DIR -u GIT_WORK_TREE TMPDIR=.*unittest discover' docs/handoffs/20261127-retrofit-watch-050/20-handoff-exec.md` → linhas `202` e `245`, com a descoberta `test_*.py` e a remoção das duas variáveis de localização do Git. `rg -n 'Para a suíte completa' docs/campaigns/20261125-loja-skills/campaign.md` → linha `34`, que hoje deixa a preparação de `TMPDIR` a cargo do operador.
- `ls -ld /tmp/.git` → diretório presente no PLAN. `env -u GIT_DIR -u GIT_WORK_TREE PYTHONPATH=plugins/retrofit-watch/skills/retrofit-watch/scripts TMPDIR=/tmp python3 -B -c 'import os, types, rw_store; print(rw_store._harvest_dir(types.SimpleNamespace(data_dir=os.environ["TMPDIR"])))'` → `StoreError: a pasta de dados esta dentro de um repo git: /tmp. A colheita fica fora de repo.` O Check de I1, executado literalmente com Bash, imprimiu `probe_rc=1`.

- O worker repetiu a descoberta ampla no sandbox real com um filho de `/dev/shm`, com `/tmp/.git` presente. Na base `6a29d7b`, rodaram 658 testes e a única falha foi `test_second_skill_of_the_same_plugin_is_recorded`, o caso de L3. O tempo medido foi de 270 segundos.

## Arquitetura da mudança

Adicionar `scripts/test-retrofit-watch.sh` na loja. A interface pública de manutenção é `bash scripts/test-retrofit-watch.sh`, executada da raiz. Usar Bash, `mktemp` e o Python já usados pela loja. A entrada não recebe opções. O runner SDD e o plugin distribuído não precisam conhecer o lançador.

1. Resolver o caminho físico de `/dev/shm` e verificar `.git` nele e em todos os ancestrais até `/`. Um arquivo ou diretório com esse nome basta para a recusa. Se o pai não puder ser acessado ou `mktemp -d` não conseguir criar o filho diretamente nele, explicar a falha em stderr e sair com código diferente de zero. Não recorrer à seleção automática de temporários do Python.
2. Criar um filho exclusivo, por exemplo com `mktemp -d /dev/shm/retrofit-watch.XXXXXXXX`. Usar o caminho devolvido, com permissão `0700`, e instalar a limpeza assim que a criação tiver êxito. A limpeza só pode alcançar esse filho. Cobrir saída normal, falha da suíte e interrupções capturáveis. Preservar o código de saída da suíte ao limpar.
3. No processo do lançador, desarmar `GIT_DIR` e `GIT_WORK_TREE`, exportar o filho como `TMPDIR` e executar diretamente `python3 -B -m unittest discover -s plugins/retrofit-watch/skills/retrofit-watch/tests -p 'test_*.py' -v`. Manter os dois descritores herdados e o status do processo. Não usar filtro, contagem fixa, `tee`, resumo próprio ou tolerância a testes vermelhos. A limpeza precisa voltar a executar depois do Python.
4. Em `docs/campaigns/20261125-loja-skills/campaign.md`, seção `Como operar`, substituir a receita genérica pelo comando da raiz e dizer quando usá-lo no sandbox. No `README.md`, acrescentar uma referência curta na seção da retrofit-watch. A documentação operacional fica na campanha. Não editar a tabela de plugins, os handoffs históricos ou os metadados de release.

## Incrementos

### I1 — Isolar o temporário da suíte ampla

**Condição de início.** O PLAN pode fechar enquanto L3 executa. Antes de iniciar o EXEC, integrar na branch de L4 a `main` que contém L3 e a limpeza do TODO do lote anterior. Registrar os SHAs de L3 e da `main` integrada. Confirmar `git merge-base --is-ancestor <sha-da-main-integrada> HEAD`, a ausência do item aberto da fixture de duas skills e a presença do achado do temporário. Se faltar uma condição, aguardar a integração. Se a base ainda reproduzir o defeito de L3, registrar e parar. Não corrigir nem marcar esse achado em L4.

**Red.** Usar a célula de I1 do `checkpoint.md`. Ela substitui apenas o processo Python da descoberta por uma sonda curta. Na ausência do lançador, chama a receita direta com `TMPDIR=/tmp`. Quando o lançador existir, passa pela entrada documentada com o mesmo ambiente inicial. Nos dois caminhos a sonda chama a guarda real, lê o pai e o modo do caminho recebido e devolve o caminho ao chamador, que verifica a limpeza após a saída. Em `6a29d7b`, o resultado foi `probe_rc=1` e o traceback apontou para a guarda de `/tmp`. O vermelho independe da fixture de L3, da ausência de um executável e do resultado agregado da suíte.

**Validação do checkpoint no PLAN.** O `--check` do kit aceitou a tabela em memória, rc 0. O `--red` exige que o arquivo esteja em um worktree e recusou o descritor em memória com rc 95. Depois da materialização, o worker rodou estes dois comandos no HEAD de planejamento e na `main` com L3 integrado. Ambos retornaram 0 e o Check continuou vermelho nas duas bases.

```bash
kit="$HOME/.wt/sdd-kit-8a56249"
cp_l4=docs/handoffs/20261128-retrofit-watch-temporario-codex/checkpoint.md
bash "$kit/tests/check-checkpoint.sh" --check "$cp_l4"
bash "$kit/tests/check-checkpoint.sh" --red "$cp_l4"
```

O segundo deve reconhecer um único `pending` e imprimir `I1 is red at HEAD (prints 'probe_rc=1', wants 'isolated')`. Reconfirmar o vermelho após integrar L3. Investigar qualquer divergência antes de aceitar o Check.

**Green.** Implementar o lançador, repetir a célula e exigir stdout completo `isolated`. Como prova curta da saída e do código de erro, executar o trecho abaixo em Bash, na raiz. A função exportada faz o papel do processo da suíte apenas nesta prova. O lançador usa a chamada direta a `python3` prevista acima. O diretório do observador pertence à prova e é distinto do criado pelo lançador.

```bash
(
  set -eu
  obs=$(mktemp -d /dev/shm/l4-prova.XXXXXXXX)
  trap 'rm -rf -- "$obs"' EXIT
  export obs TMPDIR=/tmp GIT_DIR=/git-privado-sentinela GIT_WORK_TREE=/worktree-sentinela
  python3() {
    [[ $# -eq 9 && $1 == -B && $2 == -m && $3 == unittest && $4 == discover && $5 == -s && $6 == plugins/retrofit-watch/skills/retrofit-watch/tests && $7 == -p && $8 == 'test_*.py' && $9 == -v ]] || return 81
    [[ ! -v GIT_DIR && ! -v GIT_WORK_TREE ]] || return 82
    [[ ${TMPDIR%/*} == /dev/shm && -d $TMPDIR && $(stat -c %a "$TMPDIR") == 700 ]] || return 83
    printf '%s\n' "$TMPDIR" > "$obs/filho"
    printf 'saida\n'
    printf 'diagnostico\n' >&2
    return 37
  }
  export -f python3
  rc=0
  bash scripts/test-retrofit-watch.sh > "$obs/out" 2> "$obs/err" || rc=$?
  test "$rc" -eq 37
  cmp "$obs/out" <(printf 'saida\n')
  cmp "$obs/err" <(printf 'diagnostico\n')
  test ! -e "$(cat "$obs/filho")"
)
```

**Sensor durável.** O checkpoint versiona a sonda operacional, o plano conserva a prova do código 37 e a descoberta ampla continua a executar o `HarvestTest` existente sempre que o comando for chamado. A prova real abaixo é obrigatória para encerrar I1. O custo da suíte ampla permanece restrito à execução sob demanda.

**Fechamento e reversão.** Commitar o lançador e a documentação com mensagem em português explicando a causa. Usar o SHA real desse commit para acrescentar `RESOLVED by <sha>` somente ao corpo de **A suíte ampla da retrofit-watch precisa de um temporário fora de Git**, antes da linha `Fonte:` ou dentro dela antes do campo de descoberta, conforme o formato do TODO. Manter o item até o ciclo pós-merge. Registrar a marca em commit posterior para que o hash citado continue válido. Conferir `git diff <sha-da-main-integrada> -- TODO.md` e `bash "$kit/tests/check-todo.sh" --check TODO.md`. Um incremento pode ter esse segundo commit de registro. Só então atualizar o checkpoint para `done` com o hash nu. Em DOCS, acrescentar ao `KAIZEN_LOG.md` a missão e os resultados efetivamente obtidos. Para reverter, retirar a marca de resolução e reverter os commits de L4 em ordem inversa.

## Riscos e não-feitos

| Risco | Probabilidade | Mitigação |
|---|---|---|
| Confundir a falha da fixture de L3 com a recusa ambiental | Alta na base do PLAN | O Check já devolveu `probe_rc=1` na chamada a `_harvest_dir`, antes da descoberta de testes. Aplicar a condição de início para a suíte completa. |
| A montagem de `/dev/shm` permitir a colheita dirigida e impedir outra operação da suíte | Em aberto até o EXEC | Guardar o diagnóstico original e interromper I1 se a descoberta completa falhar. Os 15 GiB e o teste dirigido informados pelo operador não demonstram que todos os testes passam. |
| Um comando de limpeza ou de log mascarar a falha do Python | Em aberto até o EXEC | A prova de código 37 compara stdout e stderr byte a byte e verifica a remoção do filho. Registrar o resultado no handoff. |

## Verificação end-to-end

Usar o `bin/sdd-codex` do kit indicado no boot. Executar da raiz da loja, no host que consegue abrir o sandbox real, após a integração de L3. O controle inicial também confirma que o marcador do cenário continua presente. A segunda chamada executa a descoberta real, sem a função de sonda e sem filtrar a saída:

```bash
kit="$HOME/.wt/sdd-kit-8a56249"
"$kit/bin/sdd-codex" --sandbox-check 'test -e /tmp/.git && df -h /dev/shm'
"$kit/bin/sdd-codex" --sandbox-check 'test -e /tmp/.git && TMPDIR=/tmp bash scripts/test-retrofit-watch.sh'
```

Dentro do EXEC do Codex, rode os comandos entre aspas diretamente no sandbox já aberto. A chamada a `sdd-codex --sandbox-check` é a receita de dentro do host, para o worker repetir essa prova.

Registrar no `20-handoff-exec.md` o SHA testado, os comandos, o rc de cada chamada, a quantidade realmente executada, os pulos reportados pelo próprio `unittest`, a linha `test_write_harvest_is_private_and_outside_repos ... ok` e o resumo final. Exigir descoberta não vazia, `OK`, código 0 e conclusão da suíte inteira. Confirmar também a execução bem-sucedida de `test_second_skill_of_the_same_plugin_is_recorded` na saída posterior a L3. Um timeout ou um teste que nem chegou a executar deixa a prova pendente. Conferir a preservação da guarda e do gate com `git diff <sha-da-main-integrada> HEAD -- plugins/retrofit-watch .sdd/config.sh` → vazio. Só a prova da suíte real, em conjunto com a sonda de isolamento e a prova de propagação, satisfaz a métrica.
