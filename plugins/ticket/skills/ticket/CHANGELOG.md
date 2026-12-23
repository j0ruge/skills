# Changelog — skill `ticket`

Registro por sessão da skill; o changelog **versionado** é `plugins/ticket/CHANGELOG.md`
(a entrada 1.4.0 de 2026-09-03 resume o que está aqui). Cada entrada registra **o que
mudou e por quê** — a lição que a motivou, não só o diff.

## 2026-12-22 — descoberta de transições sem a consulta do MCP (1.15.6)

- O fechamento usa a consulta REST quando faltar a ferramenta de descoberta,
  mesmo se o conector puder aplicar a transição.

## 2026-12-22 — projeto sem board e campos que a criação não oferece (1.15.5)

- `references/campos.md` manda ler os campos da criação e os boards antes de perguntar por sprint,
  pontos e `fixVersion`. Um projeto não tinha board nem oferecia esses campos.

## 2026-12-21 — descrição na releitura e uso do `md2adf.py` (1.15.4)

- A releitura da issue nova pede `description`: o Jira aceita o campo nulo sem erro.
- O fluxo de criação cita o `md2adf.py --doc` antes do script próprio.
- O `md2adf.py --help` mostra o uso, e não a descrição do script.

## 2026-12-21 — a carga das credenciais sob `set -u` (1.15.3)

- `references/campos.md` traz o comando de carga para um shell com `set -u`. Uma atribuição de
  outro serviço no arquivo compartilhado citava uma variável indefinida e parava a carga antes
  das variáveis do Jira.

## 2026-12-18 — releitura de fixVersion no Codex (1.15.2)

- A referência de campos ensina a reler a versão da issue pelo conector
  Atlassian do Codex, com GET REST se o campo não aparecer. A consulta que
  omitiu o campo também tinha uma lista de campos diferente.

## 2026-12-17 — upstream da branch renomeada (1.15.1)

- O A8 de `references/start.md` remove o upstream quando a branch renomeada
  herda o acompanhamento da base. A releitura do upstream e do SHA confirma o
  ajuste e a preservação dos commits antes do fast-forward.

## 2026-11-10 — a sprint e os pontos de uma issue existente pelo REST (1.14.6)

- Ao abrir um cartão que já existia, a sprint, os pontos e a fixVersion foram gravados num só
  `PUT /rest/api/3/issue/<KEY>`, sem o MCP, e o `GET` confirmou os três. A skill dizia que
  issue existente só tinha o caminho do MCP.
- Lição: o `acli` não escreve custom fields no `edit`, mas o REST escreve; o MCP passa a ser
  uma das duas saídas, e não a única. A releitura continua sendo o sensor.

## 2026-10-30 — cartão retroativo, testes do Jest e o `Concluido` do DEF (1.14.0)

- O PR #13 foi mergeado e foi para produção sem cartão. O DEF-176 nasceu
  pela criação do B, sem branch nem "Em andamento", e fechou pelos steps 3 a 7 do `close`. A
  releitura confirmou cada passo (`201`, `201`, `201`, `204`). Isso vira seção do `start.md`, e o
  `SKILL.md` aponta para ela.
- `close` do DEF-175 num repo com Jest: a contagem dos `it(` e `test(` no diff do merge deu 27 e 0,
  igual à contagem por arquivo. Ela entra no step 3 ao lado da receita do pytest.
- O status final do DEF é `Concluido`, sem acento (id `21`). Ele entra no step 6 e na tabela do
  `workflow.md`, com a escolha pela categoria `done`.

## 2026-10-16 — responsável e épico no POST, trabalho em dois repos (1.13.0)

- `start` do REP-929: o `POST /issue` do B levou `assignee:{accountId}` (de `GET /myself`, já que o
  REST não tem `@me`) e `parent` com o épico REP-699. A releitura confirmou os dois. O B1 passa a
  perguntar pelos dois, e o `campos.md` os lista no corpo do `POST`.
- A entrega morava num monorepo de vários projetos, sem `.jira-project`. A issue foi aberta do repo
  do projeto, e a branch foi espelhada no outro (`0 0` nos dois). Isso vira seção do `start.md`, e o
  bootstrap do `SKILL.md` aponta para ela.

## 2026-10-07 — md2adf recusa lista aninhada e crase no negrito (1.11.1)

- `close` do ABC-6 sem MCP: o resumo com subitens por versão saiu como uma lista de 16 itens num
  nível só, e `**`--para`:**` levaria as crases ao Jira, as duas com rc 0. O conversor passa a
  recusar as duas (rc 1, nada gravado) e ganha `tests/test_md2adf.py`; o `close.md` diz como agrupar.

## 2026-10-05 — conversor markdown → ADF e close sem branch (1.10.0)

- `close` do ABC-4 sem MCP atlassian: a sessão teve de escrever o conversor para o ADF. Ele vira
  `scripts/md2adf.py`, com a varredura de marks e estrutura embutida; a saída para o ABC-4 é igual
  ao corpo que o Jira aceitou (`201`, `dict 8`).
- ABC-4 e ABC-5 integrados por rebase + ff, branches apagados: `main..HEAD` vazio e key só no
  corpo. O step 3 ganha a busca ancorada no início da linha (a sem âncora puxou um commit do
  ABC-5) e a contagem commit a commit (o `diff` primeira..última somaria o backup intercalado).

## 2026-10-05 — passada da `skill-refactoring` (1.9.1)

- 19.950 → 19.255 chars no `SKILL.md`: saem os três blocos de código que o `start.md` já tem por
  inteiro (A6, A8, B3) e duas repetições internas. O critério é o mesmo de 01/10: só sai o que se
  prova repetido. Ponteiro morto do `templates.md` (desde a 1.6.3) corrigido.
- A medida da 1.9.0 era em bytes (`wc -c`): o `SKILL.md` estava em 19.950 chars, abaixo do
  orçamento. O auditor conta `len()`, e é essa a régua.
- Um agente sem contexto respondeu, só pela skill, às cinco perguntas que dependem do conteúdo
  movido.

## 2026-10-05 — worktree quando a base é árvore de serviço no ar (1.9.0)

- O A8 fazia `checkout` e `pull` na base. No PRC-65 o checkout da `main` era de onde o MCP
  rodava, e o JorUge precisou pedir a worktree no argumento do ticket. O `start.md` A8 ganha a
  worktree com `--no-track` (sem ele a branch rastreia `origin/main`, medido num repo
  descartável) e o `close.md` step 10, a remoção dela sem `pull` na árvore viva. O `SKILL.md` só
  roteia (cerca de 100 chars): ele já estava em 20.306 bytes (19.784 chars; corrigido na 1.9.1),
  dívida para a `skill-refactoring`.
- `campos.md`: anotar os ids do `POST /issue` no `.jira-project`, como o do PRC faz.

## 2026-10-01 — refatoração: folga abaixo do orçamento de 20k chars

- Pedida pelo JorUge depois da 1.6.2, que fechou com 19.999 chars. Pela `skill-refactoring`, só sai
  do `SKILL.md` o que as references já tinham por extenso (provado por grep): o curl do close step 5
  (`close.md:84`), a migração do endpoint MCP (`campos.md`, §Issue existente) e o pseudo-código da
  detecção pela branch. A narrativa dos workflows e a tabela de armadilhas ficaram intactas.

## 2026-10-01 — `open` do ABC-1: o projeto que ainda não existia

- **Projeto novo.** `GET /project/ABC` respondeu "Nenhum projeto poderia ser encontrado". O dev
  autorizou criar; `POST /rest/api/3/project` com `gh-simplified-agility-scrum` criou o projeto
  10183 (team-managed), o board 117 (`simple`, achado por `GET /rest/agile/1.0/board?projectKeyOrId=ABC`)
  e a sprint 573 `future`. Os tipos vieram com ids próprios (Tarefa 10306, `Subtask` em vez de
  `Subtarefa`). Receita em `workflow.md §Projeto novo`.
- **Sprint `future`.** Sem sprint ativa, o `POST /issue` com `customfield_10020: 573` gravou; a
  releitura REST mostrou `(573, 'ABC Sprint 1', 'future')`. Registrado em `campos.md`.

## 2026-10-01 — `start` do QUO-153: a versão que ainda não existia

Publicado como **v1.6.1**. A fixVersion 0.10.0 não existia no QUO; o B1 não roteava para a linha
"Criar versão" de `campos.md §fixVersion`, e o comando foi remontado à mão (`POST /version` →
id 10110, releitura `['0.10.0']`). A lição inicial ("falta a receita") era falsa — a receita
existia; faltava o ponteiro. Corrigido antes de editar.

## 2026-09-11 — `close` da REP-877: três sensores que mentem

Publicado como **v1.5.0** (detalhe em `plugins/ticket/CHANGELOG.md`).

- `acli jira workitem comment` é **grupo**, não comando: `--key` nele devolve
  `unknown flag`, que soa como flag errada. É `comment create`.
- 🔴 `acli comment list --json` **achata o ADF para texto puro**. Quase reportei
  "o ADF não foi interpretado" com o corpo armazenado perfeito (17 nós). Sensor
  correto: `GET /rest/api/3/issue/<KEY>/comment` — `body` vem **objeto**.
- A tabela de transições do REP descrevia **convenção como restrição**: existe
  `id=31 → Finished` direto de `Em andamento`. E o conjunto de transições muda
  com o status atual (`id=6 DONE` só aparece a partir de `Aprovação`).
- O `close` não perguntava `fixVersion` — a REP-877 fechou com o trabalho em
  produção e o campo vazio. Novo step 7.

## 2026-09-10

Retrofit a partir da abertura do **QUO-122** (projeto QUO): História, 13 pontos,
sprint Formulário, `fixVersion` 0.8.0, criada em uma chamada REST com ADF. O
caminho de criação funcionou como documentado — o que falhou foi a **conferência**.

### `SKILL.md` + `references/workflow.md` — o sensor de conferência tinha um ponto cego próprio

A 1.4.0 alinhou a tabela de sprint à checagem por JQL. Medido agora: logo após o
`POST /issue`, `key = QUO-122 AND sprint in openSprints()` devolve `{"issues":[]}`
com o campo **já gravado** (`GET …?fields=customfield_10020` → `(405,
"Formulário", active)`), e passa a encontrar a issue segundos depois. É lag de
indexação, e a instrução vigente (*"se o valor não bater, reportar a falha
explicitamente"*) transformaria isso num aviso de que o cartão ficou no backlog.

Vale reparar no padrão: a 1.2.0 tinha trocado `sprint list-workitems` por JQL
porque o primeiro dava falso-negativo por **paginação**; a JQL dá o mesmo
falso-negativo por **lag**; e o `acli search` que não casa nada não imprime nada,
o que é um terceiro modo de enganar. O que sobra de confiável é a leitura do
campo — e ela ficou mais barata, porque um `GET` só traz os cinco campos que
interessam.

### `references/workflow.md` — o que faltava para a criação em uma chamada

`POST /rest/api/3/issue` pede `project` e `issuetype` por **id**, e o
`.jira-project` guarda a key. Duas chamadas descobrem (`GET /project/<KEY>`,
`GET /issue/createmeta/<KEY>/issuetypes`); os ids do QUO ficam como exemplo, com o
aviso de confirmar. No mesmo caminho, `board list-sprints --json` devolve
`{"sprints":[…]}` — a chave não é `values` nem uma lista nua, e o parser óbvio
quebra com uma mensagem que não ajuda.

### `references/templates.md` — o construtor de ADF em arquivo

O heredoc canalizado (`python3 - <<'EOF'`) morre inteiro num typo e aponta para
"linha N de stdin". Gravado em `/tmp/build-adf.py`, o conserto é uma linha. Nota
irmã: heredoc quotado preserva UTF-8, então não há motivo para tirar acentos
"por segurança" — devolvê-los depois custou uma rodada nesta sessão.

## 2026-09-02

Retrofit a partir de uma sessão real que abriu 4 cartões (REP-850…REP-853), criou
vínculos de bloqueio e comentou num quinto. As três lições abaixo foram
**medidas**, não deduzidas.

### `references/templates.md` — a varredura de ADF passou limpa num ADF inválido

A varredura documentada só olhava as `marks`. Um helper de lista recebeu
`["texto"]` e repassou as strings direto para `content`, gerando
`{"type":"paragraph","content":["texto"]}`. Sem mark nenhuma envolvida, a
varredura passou **limpa** — e o Jira recusou as 4 issues com o mesmo `400` que
não nomeia nó, campo nem índice.

**O que mudou:** o validador passou a checar **estrutura** junto com marks (todo
item de `content` tem de ser objeto com `type`) e a reportar o **caminho**
(`root.paragraph.content[1]`), que é o que transforma o 400 mudo em ponto exato.
Junto, a receita para não recair: normalizar string→nó na entrada do helper, em
vez de confiar em quem chama.

### `references/workflow.md` — a skill não cobria vínculos entre issues, e a direção é invertida

Não havia nenhuma seção sobre `issueLink`. Pior que a ausência: em
`POST /rest/api/3/issueLink`, **quem executa o verbo `outward` é o
`inwardIssue`** — ler o payload da esquerda para a direita monta o oposto do que
se queria. Com `inwardIssue=REP-844` / `outwardIssue=REP-850` o Jira gravou
"REP-844 blocks REP-850", o contrário do pretendido, e **nada avisou**: os dois
sentidos são válidos.

**O que mudou:** seção nova com os tipos de link do site, o exemplo na direção
certa, a releitura de conferência **pelo lado da issue-alvo** (mesma disciplina
que a skill já exigia para sprint e story points) e como remover um link errado —
inclusive o detalhe de que os ids precisam ser iterados um por chamada, porque
passar a lista inteira devolve `HTTP 000`, que parece falha de rede.

### `SKILL.md` — criar issue nem sempre é começar a trabalhar

O Sub-fluxo B assumia que criar um cartão é o primeiro passo de programar: criava
branch e transicionava para "Em andamento". Registrar defeito de QA/code review
para o time priorizar depois não é isso — a branch nasce vazia e o "Em andamento"
mente sobre o estado.

**O que mudou:** seção explicando quando pular branch e transição (o cartão fica
em "Tarefas pendentes", onde quem planeja a sprint o encontra), mantendo sprint,
story points, `fixVersion` e a releitura de confirmação. Mais uma linha nas
Regras para distinguir "abrir para já começar" de "registrar para priorizar", e
perguntar ao dev quando o pedido não deixar claro.
