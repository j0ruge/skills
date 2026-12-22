# Comando `start` — os passos por extenso

> O SKILL.md traz o esqueleto do `start` e as regras; aqui está cada passo com o
> comando completo e a ressalva que o motivou. Placeholders (`${PROJECT}`,
> `$BOARD`, `${BRANCH_PREFIX}`, `${BASE_BRANCH}`) vêm do `.jira-project` (`SKILL.md`
> §Detecção de Projeto). Sprint, pontos e `fixVersion` em detalhe: `campos.md`;
> transições, branch base e vínculos: `workflow.md`; templates: `templates.md` —
> as três o SKILL.md roteia.

## Sumário

- [Sub-fluxo A: Issue existente](#sub-fluxo-a-issue-existente)
- [Sub-fluxo B: Nova issue](#sub-fluxo-b-nova-issue)
- [Trabalho em dois repos (um sem `.jira-project`)](#trabalho-em-dois-repos-um-sem-jira-project)
- [Registrar cartão SEM começar o trabalho](#registrar-cartão-sem-começar-o-trabalho)
- [Cartão retroativo: trabalho já mergeado](#cartão-retroativo-trabalho-já-mergeado)
- [Missão `sdd`: abrir à mão sem duplicar a fase TICKET](#missão-sdd-abrir-à-mão-sem-duplicar-a-fase-ticket)

## Sub-fluxo A: Issue existente

1. **Buscar dados da issue:**

   ```bash
   # Dados básicos (summary, status, assignee)
   acli jira workitem view ${PROJECT}-XXX

   # Sprint e story points (custom fields, não aparecem no view padrão)
   acli jira workitem view ${PROJECT}-XXX --fields "customfield_10016,customfield_10020" --json
   ```

   - `customfield_10016` = story points (número ou null)
   - `customfield_10020` = array de sprints (pegar a com `"state": "active"`)
   - Se o comando falhar (issue não encontrada), informar o dev e abortar
   - ⚠️ Esses IDs são **do site de origem**, não uma constante do Jira. Se vierem
     vazios num projeto novo, **descubra**: `acli jira workitem view <KEY> --fields "*all" --json`
     lista os ~100 campos (o `--json` sem `--fields` traz só 5 e **nenhum**
     custom field). A sprint é o array com `boardId`/`state`; story points é o
     número solto. Ver `campos.md` §Descobrir os IDs.

2. **Mostrar resumo ao dev:**

   ```text
   📋 ${PROJECT}-XXX — {summary}
   📊 Status: {status}
   👤 Responsável: {assignee ou "Nenhum"}
   🏃 Sprint: {sprint ou "Nenhuma"}
   🎯 Score: {story points ou "Nenhum"}
   ```

3. **Verificar responsável:**
   - Se assignee está vazio/nulo:
     - Perguntar ao dev: "Essa issue não tem responsável. Quer se atribuir como responsável?"
     - Se sim: `acli jira workitem edit --key "${PROJECT}-XXX" --assignee "@me"`
       ⚠️ **Use `@me`, não o e-mail.** O e-mail da sessão (`userEmail`) não é
       necessariamente a identidade da conta Jira — e quando não é, o `acli`
       responde `✗ Failure: ... can't be edited: unexpected error, trace id: …`,
       que não nomeia o campo nem a causa.
       Para atribuir a **outra pessoa**, o caminho é o accountId via REST —
       comando pronto em `workflow.md` §Gotchas do `acli` (o SKILL.md roteia).
     - Se não: continuar sem responsável
   - Se já tem assignee: mostrar e continuar

4. **Verificar sprint:**
   - Se a issue **não está em nenhuma sprint** (campo sprint vazio/nulo):
     - Perguntar ao dev: "Essa issue não está em nenhuma sprint. Quer adicionar à sprint atual ou informar outra?"
     - Se sim:
       1. Descobrir a sprint ativa: `acli jira board list-sprints --id $BOARD --state active --json`
          — a ativa é a de `"state": "active"`. **Não descarte uma sprint pelo
          `endDate` no passado**: times deixam a sprint correr meses além da data
          planejada e ela continua `active`. Se a lista vier vazia, ver
          `campos.md` §Quando não aparece sprint ativa.
       2. Extrair o `id` (pedir ao dev para escolher se houver mais de uma)
       3. Atribuir via MCP: `mcp__atlassian__editJiraIssue(issueIdOrKey: "${PROJECT}-XXX", fields: { "customfield_10020": SPRINT_ID })`
          — o valor é o **número puro** (`405`), não `{ "id": 405 }`.
          Sem MCP, o `PUT /rest/api/3/issue/${PROJECT}-XXX` grava o mesmo campo
          (`campos.md` §Issue existente). O `acli` **não escreve custom fields no
          `edit`** (ver `SKILL.md` §Armadilhas).
     - Se não: continuar sem sprint (registrar que o dev optou por pular)
   - Se já tem sprint: mostrar qual é e continuar

5. **Verificar score (story points):**
   - Se story points está vazio/nulo/zero:
     - Perguntar ao dev: "Essa issue não tem score. Quer atribuir story points? (ex: 1, 2, 3, 5, 8, 13)"
     - **Não devolva a pergunta em branco.** Você acabou de ler o summary e a
       descrição da issue — proponha um número com uma justificativa de uma
       linha (escopo, arquivos/serviços afetados, se há migração ou teste
       novo) e deixe o dev confirmar ou corrigir. Ancorar a conversa numa
       estimativa é o que destrava a pontuação; pedir um número do nada é o
       que faz o campo ficar vazio.
     - Se sim: atribuir via MCP: `mcp__atlassian__editJiraIssue(issueIdOrKey: "${PROJECT}-XXX", fields: { "customfield_10016": N })`
       ou pelo `PUT` REST do passo 4 (o `acli edit` não grava este campo)
     - Se não: continuar sem score
   - Se já tem story points: mostrar e continuar

6. **Confirmar que gravou (releitura obrigatória):**

   Uma escrita de custom field pode retornar "ok" e não aplicar — e o sintoma é
   silencioso: o cartão fica no backlog, fora da sprint, e ninguém percebe até a
   daily. Depois de mexer em sprint/score, **releia e compare**:

   ```bash
   set -a; . ~/.hermes/.env; set +a
   curl -s -u "$JIRA_EMAIL:$JIRA_API_TOKEN" \
     "$JIRA_BASE_URL/rest/api/3/issue/${PROJECT}-XXX?fields=status,assignee,fixVersions,customfield_10016,customfield_10020"
   ```

   Um `GET` só traz os cinco campos, e responde **na hora** — inclusive numa
   issue criada há um segundo. O `acli view --fields` também lê sprint e pontos,
   mas não lê `fixVersions`, então o REST evita alternar ferramenta por campo.

   ⚠️ **Não confira por JQL logo depois de criar.** `key = X AND sprint in
   openSprints()` tem **lag de indexação** e devolve vazio por alguns segundos
   com o campo já gravado (medido). Anunciar "ficou no backlog" com base nisso é
   o alarme falso que este passo existe para evitar. Mesma coisa, por outra
   causa, com `sprint list-workitems`, que pagina (~30 itens) e perde o cartão
   novo. Detalhe e desempate em `campos.md` §Conferir que gravou.

   ⚠️ **O exit code do `acli` não é sensor de nada.** Ele imprime `✗ Failure: …`
   e **sai 0** — cadeia `&&` e checagem de `$?` são decorativas aqui. E um
   `workitem search` que não casa nada não imprime **nada**: nem linha, nem
   "0 results", nem erro. O que diz a verdade é a releitura do campo.

   Se o valor não bateu com o que foi pedido, **avise o dev explicitamente**
   ("a sprint não foi aplicada — o cartão continua no backlog") em vez de
   reportar sucesso no resumo final.

7. **Verificar status e transicionar:**
   - Se não está "Em andamento": `acli jira workitem transition --key "${PROJECT}-XXX" --status "Em andamento"`
   - Se já está "Em andamento": pular

8. **Criar branch Git:**

   - Gerar nome: `${BRANCH_PREFIX}-XXX_descricao_curta` (snake_case, sem acentos, max ~50 chars, baseado no summary da issue)
   - Verificar que está em `${BASE_BRANCH}` e atualizado:

     ```bash
     git checkout ${BASE_BRANCH}
     git pull origin ${BASE_BRANCH}
     git checkout -b ${BRANCH_PREFIX}-XXX_descricao_curta
     # poka-yoke: a branch nasceu MESMO da base atual?
     git fetch origin -q
     git rev-list --left-right --count HEAD...origin/${BASE_BRANCH}   # direita `0` = não está atrás (leia abaixo)
     ```

   **Leia os dois números, não o par.** O da direita conta os commits da origin
   que a branch não tem: `0` é o que prova base atual. O da esquerda conta os
   commits locais que a origin não tem, e pode ser maior que zero de propósito,
   quando a base local carrega commits que ainda não subiram. É o caso da fase
   PLAN de uma missão `sdd`, que comita na base antes de a branch nascer: deu
   `2	0` na QUO-155 (05/10/2026). Confira que são exatamente os
   esperados com `git log --oneline origin/${BASE_BRANCH}..HEAD`, e nunca
   "conserte" o lado esquerdo com `reset`, que apaga esses commits.

   ⚠️ **Não canalize o `pull` para `tail` dentro de uma cadeia `&&`**: o exit
   status de um pipeline é o do **último** comando, então um pull que falhou
   (mudança não commitada + rebase configurado é o caso comum) deixa a cadeia
   seguir e a branch nasce de base não verificada, sem nada avisar. Por isso a
   verificação acima mede a base em vez de confiar no pull.

   **Depois de criar, rode `git status --short` de novo.** Árvore limpa antes da troca
   não garante árvore limpa depois. Um `.gitignore` que só a branch anterior tinha (a
   de outra missão, ainda sem merge) sai do disco no `checkout`, e os arquivos que ele
   ignorava ficam, porque o git não toca em arquivo ignorado. Na branch nova eles
   aparecem como `??`, e não são do ticket: nada de `git add -A`. Diga ao dev, e
   adicione só os seus arquivos, pelo nome. Medido no POR-11
   (03/11/2026): o status saía limpo na `REP-929_apresentacao_manutencao_proativa`, e
   depois do `checkout main` e do `checkout -b` vieram 119 arquivos `??` (13 MB de
   `docs/qa/evidence/`), que o `.gitignore` da pasta do deck, existente só naquela
   branch, ignorava. Reproduzido do zero num repo descartável (git 2.43.0).

   **Branch que já existe com outro nome** (o trabalho, o planejamento por exemplo,
   começou antes do ticket): na branch existente, renomeie para o nome do ticket.
   O `git branch -m` preserva o upstream. Remova o vínculo se ele for com a base
   local ou com `origin/${BASE_BRANCH}`, pois um `git pull` sem argumentos
   continuaria seguindo a base.

   ```bash
   TICKET_BRANCH="${BRANCH_PREFIX}-XXX_descricao_curta"
   git rev-parse HEAD
   git branch -m "$TICKET_BRANCH" &&
     TICKET_UPSTREAM=$(git for-each-ref --format='%(upstream)' "refs/heads/$TICKET_BRANCH") &&
     case "$TICKET_UPSTREAM" in
       "refs/heads/${BASE_BRANCH}"|"refs/remotes/origin/${BASE_BRANCH}")
         git branch --unset-upstream "$TICKET_BRANCH" ;;
     esac &&
     git for-each-ref --format='%(upstream)' "refs/heads/$TICKET_BRANCH" &&
     git rev-parse HEAD
   ```

   Confira que os dois SHAs são iguais, o que confirma a preservação dos commits
   locais. A leitura do upstream deve sair vazia se o vínculo foi removido ou se
   já estava ausente. Um upstream da branch do ticket deve continuar aparecendo.
   Só então traga a base por fast-forward, medindo antes e depois.

   ```bash
   git fetch origin -q
   git rev-list --left-right --count HEAD...origin/${BASE_BRANCH}   # ex.: `0	7`
   git merge --ff-only origin/${BASE_BRANCH}
   git rev-list --left-right --count HEAD...origin/${BASE_BRANCH}   # espera `0	0`
   ```

   Esquerda maior que zero (a branch já tem commits próprios): o `--ff-only` recusa
   sem mexer em nada; pare e pergunte ao dev (rebase, se a branch não foi publicada).
   Medido em 14/10/2026 no REP-925, pelo reflog:
   `feature/staging-refresh`, criada de uma base velha, foi renomeada e avançou 7
   commits por fast-forward (`0	7` → `0	0`); o primeiro commit do ticket veio depois.

   **Árvore viva: worktree, não checkout.** Quando um serviço roda do checkout da
   base (uma unit com `WorkingDirectory` nele, um servidor de dev apontado para
   ele), o `checkout` acima troca o código que o próximo restart carrega, e o
   `pull` na base já é deploy. Confira (`systemctl --user show <unit> -p
   WorkingDirectory`; serviço de sistema, sem `--user`) ou pergunte ao dev, que também
   pode pedir a worktree. A
   branch nasce ao lado, e a árvore viva não se mexe:

   ```bash
   WT="../$(basename "$PWD")-${PROJECT}-XXX"
   git fetch origin
   git worktree add --no-track -b ${BRANCH_PREFIX}-XXX_descricao_curta "$WT" origin/${BASE_BRANCH}
   git -C "$WT" rev-list --left-right --count HEAD...origin/${BASE_BRANCH}   # espera `0	0`
   ```

   O `--no-track` é o que impede a branch de rastrear a base: criada de
   `origin/${BASE_BRANCH}` sem ele, `git -C "$WT" rev-parse --abbrev-ref '@{u}'`
   responde `origin/main` (medido em 05/10/2026 num repo descartável), e um
   `git push` ou `git pull` sem argumentos ali aponta para a base. O close faz
   `push -u` para a própria branch. Caso real: no PRC-65 (05/10/2026) o
   o repositório servia o MCP da `main`; o trabalho foi em
   `../<repo>-PRC-65`, e a `main` só andou no merge autorizado. O close
   remove a worktree (`close.md` step 10).

9. **Output:** Mostrar resumo final:

   ```text
   ✅ Issue: ${PROJECT}-XXX — {summary}
   🌿 Branch: ${BRANCH_PREFIX}-XXX_descricao_curta
   📋 Status: Em andamento
   👤 Responsável: {assignee}
   🔗 Sprint: {sprint ou "Nenhuma"}
   🎯 Score: {story points ou "Nenhum"}
   ```

## Sub-fluxo B: Nova issue

1. **Perguntar ao dev:**
   - Nome/summary da issue
   - Descrição (pode ser breve — será formatada no template)
   - Tipo: Tarefa, História, Bug (default: Tarefa)
   - Antes dos três campos seguintes, siga `campos.md` §Campos que a criação oferece:
     não pergunte pelo que falta na lista, e avise o dev.
   - **Story points** — perguntar sempre que a criação os oferecer, não tratar como
     detalhe opcional que some no meio do fluxo: "Quantos pontos? (1, 2, 3, 5, 8, 13)". Se o dev não
     souber, ofereça uma estimativa sua com a justificativa (escopo/arquivos
     afetados) para ele confirmar ou corrigir — é mais fácil ajustar um número
     proposto do que produzir um do zero. Só siga sem score se ele disser que
     não quer pontuar.
   - Sprint: mostrar sprints ativas para escolha, ou usar sprint corrente. **Se o dev não informar sprint, perguntar explicitamente:** "Quer adicionar à sprint atual?" — não pular silenciosamente.
   - **fixVersion** (rótulo de release, ex.: `0.8.0`): perguntar sempre que o
     projeto versione releases. Liste as versões do projeto pelo REST
     (`campos.md` §fixVersion) e proponha a próxima versão. A flag
     `released` no Jira **não é sensor de release** (é metadado marcado à mão,
     que atrasa em relação ao mundo). Quem sabe se lançou é o repo:
     `origin/main` + a versão no `package.json`.
   - **Épico pai** (opcional): a Tarefa nasce dentro dele com `parent` no próprio
     `POST`, sem vínculo (`campos.md` §Criar a issue numa chamada só).
   - **Responsável** (default: quem abre). O B transiciona para "Em andamento", e
     um cartão em andamento sem dono é o que o `close` encontra depois. Vai no
     mesmo `POST` como `assignee:{accountId}`: o REST não tem `@me`, então até o
     próprio dev entra por `accountId` (comando de `/myself` em `workflow.md`
     §Gotchas do `acli`).

2. **Descobrir a sprint ativa (antes de criar):**

   ```bash
   acli jira board list-sprints --id $BOARD --state active --json
   ```

   Pegar o `id` da sprint com `"state": "active"` — **ignorando o `endDate`**,
   que frequentemente já passou sem a sprint ter sido fechada. Se houver mais de
   uma, perguntar ao dev; se vier vazio, ver `campos.md` §Quando não aparece sprint ativa.

3. **Criar issue no Jira — já com sprint e story points:**

   O caminho confiável é `--from-json` com `additionalAttributes`, que aceita
   custom fields **na criação**. Isso é o que impede o cartão de nascer no
   backlog: criar primeiro e editar depois é uma escrita a mais, e se ela falhar
   calada o cartão fica órfão (por isso a releitura do passo 6 do Sub-fluxo A).

   ```bash
   cat > /tmp/${PROJECT}-new.json <<'JSON'
   {
     "projectKey": "QUO",
     "type": "Tarefa",
     "summary": "{nome}",
     "description": { "version": 1, "type": "doc", "content": [
       { "type": "paragraph", "content": [ { "type": "text", "text": "{descrição}" } ] }
     ] },
     "additionalAttributes": {
       "customfield_10016": 3,
       "customfield_10020": 405
     }
   }
   JSON
   acli jira workitem create --from-json /tmp/${PROJECT}-new.json
   ```

   - `customfield_10016` = story points (número); `customfield_10020` = **id da
     sprint como número puro** (`405`, não `{"id": 405}`)
   - Omitir uma chave de `additionalAttributes` quando o dev não informou o valor
   - `description` aqui é **ADF**, não markdown (o `--from-json` não converte;
     `scripts/md2adf.py --doc` converte, `campos.md` §Criar a issue numa chamada só)
   - Capturar a key retornada (ex.: `REP-605` ou `QUO-32`)
   - Se a versão do `acli` não tiver `--from-json`, criar sem custom fields
     (`create` simples) e gravá-los pelo `PUT /rest/api/3/issue/<KEY>` ou pelo
     `mcp__atlassian__editJiraIssue` (`campos.md` §Issue existente), e reler

   **Quando houver fixVersion, prefira o REST — ele faz tudo numa chamada.** O
   `--from-json` do `acli` não escreve `fixVersions`. O comando, os dois ids
   (`project`/`issuetype`) que o corpo exige, a conversão da descrição para ADF
   com `scripts/md2adf.py --doc` e a varredura de marks antes do POST estão em
   `campos.md` §Criar a issue numa chamada só (o SKILL.md roteia).

4. **Confirmar que a issue nasceu completa** com a releitura do A6 mais
   `description`, que volta como objeto; `null` é cartão sem descrição, que o Jira
   cria sem erro (conserto em `campos.md` §Conferir que gravou). Para conferir
   `fixVersions` pelo conector, siga `campos.md` §fixVersion.

   ```bash
   # Releitura conjunta pelo REST.
   curl -s -u "$JIRA_EMAIL:$JIRA_API_TOKEN" \
     "$JIRA_BASE_URL/rest/api/3/issue/${PROJECT}-XXX?fields=status,assignee,description,fixVersions,customfield_10016,customfield_10020"
   ```

   ⚠️ **Não troque essa leitura por uma JQL aqui**: recém-criada, a issue ainda
   não está indexada, e `sprint in openSprints()` volta vazia com a sprint já
   gravada (`campos.md` §Conferir que gravou).

   Avise o dev se a releitura mostrar um valor diferente ou deixar um campo
   sem confirmação. Só reporte sucesso depois de confirmar os campos pedidos.

5. **Criar branch Git:**

   - Gerar nome: `${BRANCH_PREFIX}-XXX_descricao_curta` (snake_case, sem acentos, max ~50 chars)
   - Verificar que está em `${BASE_BRANCH}` e atualizado:

     ```bash
     git checkout ${BASE_BRANCH}
     git pull origin ${BASE_BRANCH}
     git checkout -b ${BRANCH_PREFIX}-XXX_descricao_curta
     git fetch origin -q
     git rev-list --left-right --count HEAD...origin/${BASE_BRANCH}   # direita `0` = não está atrás
     ```

   - Leia o resultado como no A8 (os dois números, não o par) e, se a base for
     árvore de serviço no ar, crie a branch na worktree do A8. Se o trabalho já
     tem branch com outro nome, renomeie-a como no A8, em vez de abrir outra.

6. **Transicionar issue:**

   ```bash
   acli jira workitem transition --key "${PROJECT}-XXX" --status "Em andamento"
   ```

7. **Output:** Mostrar resumo:

   ```text
   ✅ Issue criada: ${PROJECT}-XXX — {nome}
   🌿 Branch: ${BRANCH_PREFIX}-XXX_descricao_curta
   📋 Status: Em andamento
   🔗 Sprint: {sprint}
   🎯 Score: {story points ou "Nenhum"}
   ```

## Trabalho em dois repos (um sem `.jira-project`)

Às vezes a entrega mora num repo que não é do projeto Jira. Um exemplo é o monorepo
de apresentações, que guarda decks de vários projetos. Ali, o bootstrap de
`SKILL.md` §Detecção de Projeto prenderia o repo inteiro a um `PROJECT=` só, e
o próximo deck de outro projeto abriria ticket no lugar errado. Faça assim:

1. Rode o `start` **do repo que tem o `.jira-project`**, que cria a issue e a branch dele.
2. No outro repo, crie a branch de **mesmo nome** a partir da base desse repo, que pode
   não ser a mesma (por exemplo, `develop` num e `main` no outro). Meça como no A8:
   `git fetch origin -q` e depois `git rev-list --left-right --count HEAD...origin/<base>`.
   Rode também o `git status --short` do A8: o outro repo costuma estar na branch de
   outra missão, e é dela que sobram os arquivos não rastreados.
3. Registre as duas branches onde o trabalho começa (handoff, descrição da issue).
   O `close` roda no repo do `.jira-project`, e o PR do outro repo é aberto à mão.

Medido no REP-929 (16/10/2026): a issue e a branch foram abertas num
repositório, a partir de `develop`. A branch espelhada nasceu em
`~/repos/<outro-repo>`, a partir de `main`, e as duas mediram `0 0`.

## Registrar cartão SEM começar o trabalho

O fluxo acima assume que criar a issue é o primeiro passo de programar: ele cria
branch e transiciona para "Em andamento". Existe um caso comum em que isso está
errado — **registrar trabalho que será agendado depois**: defeitos achados numa
rodada de QA ou de code review, dívida técnica levantada de passagem, itens que
saem de uma reunião.

Nesse caso, **pule os passos de branch e de transição**. O cartão nasce em
"Tarefas pendentes", que é onde quem planeja a sprint espera encontrá-lo. Criar
uma branch por defeito registrado enche o repositório de branches vazias, e
transicionar para "Em andamento" mente sobre o estado: ninguém está trabalhando
nele ainda.

O resto continua valendo — sprint, story points e `fixVersion` se aplicam
igualmente, e a releitura de confirmação também. Se forem vários cartões de uma
vez, o REST em lote é mais direto que o `acli` um a um (ver
`campos.md` §fixVersion), e vale ligá-los ao cartão que eles
bloqueiam (ver `workflow.md` §Vínculos entre issues).

Pergunte ao dev qual dos dois é o caso quando não estiver claro pelo pedido:
"abrir para já começar" e "registrar para o time priorizar" produzem cartões
diferentes.

## Cartão retroativo: trabalho já mergeado

O terceiro caso: o trabalho terminou sem cartão (um PR já mergeado, às vezes já
em produção), e o dev pede o cartão depois. Nenhum dos dois caminhos acima serve
como está. O B cria branch e põe em "Em andamento" o que já acabou, e o registro
deixa em "Tarefas pendentes" o que já foi entregue.

1. **Do B, só o que descreve o cartão:** as perguntas do B1 (summary, tipo,
   pontos, sprint, responsável) e a criação numa chamada só (`campos.md` §Criar
   a issue numa chamada só), com o link do PR no "Contexto" da descrição. A
   releitura do B4 vale igual.
2. **Sem branch e sem "Em andamento".**
3. **Vínculo** ao cartão de que o trabalho é continuação (`workflow.md`
   §Vínculos entre issues). No `Relates`, o `inward` e o `outward` dizem os dois
   "relates to", então a direção não tem como sair trocada.
4. **Do `close`, os steps 3 a 7:** o resumo sai dos pais do merge (`close.md`
   step 3), depois vêm o comentário com a releitura e a transição direta para o
   status de categoria `done`. Os steps 8 a 10 não se aplicam, porque o PR já foi
   mergeado.

Medido em 30/10/2026 no DEF-176, o PR #13, já em
produção. O `POST /issue` deu `201`, com sprint, pontos e responsável na
releitura. O vínculo `Relates` ao DEF-162 deu `201`, o comentário `201` (releitura
`dict 8`) e a transição `204`, e a releitura do status deu `Concluido`.

## Missão `sdd`: abrir à mão sem duplicar a fase TICKET

Num repo com o kit `sdd` (`.sdd/config.sh` com `JIRA_ENABLED=true`) e uma missão
aberta em `$HANDOFF_DIR/<missao>/`, quem abre a issue é a fase TICKET do
`sdd run`: a sessão `sdd-ticket` segue este mesmo sub-fluxo B e grava o registro
que o gate lê. **Rota padrão: deixe para ela.**

O `start` à mão só vale quando o dev quer ver o ticket antes de executar. Nesse
caso, saiba que o gate da fase (`gate_TICKET`, em `bin/sdd` do kit) **não pergunta
ao Jira**: ele lê `<missao>/10-ticket.md`. Sem esse arquivo, o `sdd run` abre um
**segundo** ticket na mesma sprint. Depois do B4 (releitura) e do B5 (branch, com
a base local à frente pelos commits da fase PLAN, como explica o A8):

1. Escreva `<missao>/10-ticket.md` com o frontmatter `fase: TICKET`,
   `status: done`, `issue:`, `sprint:` (não vazio: o gate recusa sem sprint),
   `versao:`, `branch:`, `data:` e `gate:` (o `GET` do B4 em uma linha). O corpo
   é o handoff da fase: copie a forma de um `10-ticket.md` anterior do repo.
2. Troque o placeholder `branch: <…>` do `00-missao.md` pelo nome real. O gate
   recusa quando o `10-ticket.md` declara uma branch e o `00-missao.md` segue com
   placeholder, ou quando os dois divergem.
3. Comite os dois na branch nova.
4. Rode `sdd note-manual <missao> TICKET`, que registra a fase como feita à mão:
   nota no checkpoint, com commit próprio, e linha `manual` no ledger.
5. Confira com `sdd why <missao> TICKET`, que deve responder
   `issue <KEY> in the sprint`.

Medido na QUO-155 (05/10/2026): os cinco passos, e o `sdd why`
respondeu `issue QUO-155 in the sprint`.
