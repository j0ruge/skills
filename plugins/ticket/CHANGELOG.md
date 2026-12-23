# Changelog — ticket

## [1.15.6] — 2026-12-22

No fechamento, o MCP oferecia a ferramenta de transição sem expor a consulta das
transições disponíveis. A condição anterior escondia o fallback REST nesse caso.
O passo de fechamento e a referência de workflow indicam a consulta REST quando
faltar a ferramenta de descoberta, mesmo com o conector disponível. O fluxo REST
continua selecionando o destino pela categoria `done`, aplicando a transição por
id e relendo o status.

O teste de regressão falha ao restaurar o texto anterior em qualquer uma das três
instruções de transição. O filtro da consulta REST foi conferido com resultados
simulados com destino `done` e com a lista vazia.

A auditoria repetiu o aviso A4 e o erro G2 de `argument-hint`, dívida preexistente.
Para reverter, reverta o commit desta versão.

## [1.15.5] — 2026-12-22

### Projeto sem board, cuja criação não oferece sprint, pontos nem fixVersion

O bootstrap pedia o board ID, o B1 mandava perguntar os pontos sempre, e a falta de sprint só
tinha como causa board errado, sprint não aberta ou kanban. Num projeto sem board nenhum, cuja
criação não listava os três campos, isso leva a perguntar ao dev por valores que a criação não
oferece e a procurar um board que não existe.

`campos.md` §Campos que a criação oferece traz as duas leituras (`createmeta` do tipo e boards do
projeto) e o que fazer com o campo ausente. O bootstrap, o B1 (`SKILL.md` e `start.md`) e §Quando não
aparece sprint ativa apontam para ela. No B1 do `SKILL.md`, o texto das perguntas de pontos e de
sprint ficou mais curto para caber no orçamento; por extenso, ele continua no B1 do `start.md`.
`tests/test_campos_criacao.py` cobre as remissões, as duas leituras e o filtro.

A auditoria repetiu o aviso A4 e o erro G2 do `argument-hint` no frontmatter, dívida preexistente.

## [1.15.4] — 2026-12-21

### A descrição na releitura da criação, e o uso do `md2adf.py`

Um `POST /rest/api/3/issue` com `description` nula criou o cartão sem erro. A releitura do B4 não
pedia o campo, então o cartão sem descrição passaria por completo. O `GET` do B4 (`start.md`) e o de
`campos.md` §Conferir que gravou agora pedem `description`, que tem de voltar como objeto. O texto
traz o `PUT` que conserta o `null`.

`campos.md` §Criar a issue numa chamada só mandava montar o ADF com um script próprio e não citava o
`md2adf.py --doc`, que a skill já trazia. Agora o conversor vem primeiro, e o script próprio fica
para o que ele não converte.

`md2adf.py --help`, ou a chamada com argumento faltando, imprimia a descrição do script no lugar do
uso, porque o índice do parágrafo da docstring era fixo. O script agora procura o parágrafo `Uso:`. O
rc continua 2. `tests/test_md2adf.py` cobre a mensagem, a saída do `--doc` e os campos da releitura.

A auditoria repetiu o aviso A4 e o erro G2 do `argument-hint` no frontmatter, dívida preexistente.

## [1.15.3] — 2026-12-21

### A carga das credenciais REST sob `set -u`

O arquivo compartilhado guarda variáveis de outros serviços. Quando uma delas cita uma variável
indefinida e o shell está com `set -u`, a carga para nessa linha: o bash aborta com `unbound
variable`, e o zsh segue com rc 0 e as variáveis do Jira vazias. `references/campos.md` traz o
comando que suspende o `set -u` só durante a carga, e o `SKILL.md` aponta para ele.

Os comandos de carga dos fluxos ficam como estavam, por extenso. Um ramo de 2026-12-02 os trocava por
um comentário que remetia ao `SKILL.md`, e o bloco copiado deixaria de carregar as credenciais num
harness em que cada comando abre um shell novo. `tests/test_rest_env.py` roda o comando documentado e
a testemunha sem o `set +u`.

A auditoria repetiu o aviso A4 e o erro G2 do `argument-hint` no frontmatter, dívida preexistente.

## [1.15.2] — 2026-12-18

### Releitura de `fixVersions` no conector Atlassian do Codex

Em 2026-12-17, uma consulta com `view: "evidence"` e `fixVersions` entre os
campos pedidos omitiu o campo. A releitura da mesma issue com `view: "full"` e
`fields: ["fixVersions", "status"]` trouxe o ID e o nome. A skill registra a
consulta completa e mantém o GET REST para confirmar o campo quando ele não
aparece na releitura. Os campos pedidos também variaram entre as consultas.

A auditoria repetiu o aviso A4 e o erro G2 do `argument-hint` no frontmatter,
dívida preexistente.

## [1.15.1] — 2026-12-17

### Limpeza do upstream herdado ao renomear uma branch

O `start` agora confere o upstream após renomear a branch existente e remove o
vínculo quando ele aponta para a base. A renomeação preserva a configuração de
acompanhamento, então um `git pull` sem argumentos ainda seguiria a base. O A8
reconfere o upstream e o SHA antes do fast-forward. O teste executa a receita em
repositórios descartáveis, com a base local, a remota, o upstream do ticket e
uma branch sem upstream, e confirma a preservação dos commits locais.

A auditoria repetiu o aviso A4 e o erro G2 do `argument-hint` no frontmatter,
dívida preexistente.

## [1.15.0] — 2026-11-24

### Projeto novo também por clone, com filtro e board pela API

A `references/workflow.md §Projeto novo` só ensinava o `POST /project` com o template team-managed. Num repo cujos
projetos irmãos são company-managed, o caminho é clonar um deles: `acli jira project create --from-project <ORIGEM>`,
que só aceita origem company-managed (`acli jira project create --help`) e dá ao projeto novo o fluxo e os ids de tipo
da origem. Medido em 2026-11-24: o clone saiu `style classic`, sem filtro e sem board. O filtro
(`POST /rest/api/3/filter`, compartilhado com o projeto) e o board scrum (`POST /rest/agile/1.0/board`) foram criados
pela API e relidos, e o board nasceu com `total 0` sprints, sem a `future` que o template cria. A seção também passa a
mandar listar os projetos antes de criar, porque key livre não prova que o produto não tem projeto (um projeto antigo de
nome quase igual tratava de outro assunto). E diz que, num repo com o kit `sdd`, ligar o Jira também põe a pasta da
skill no `READ_EXTRA`, com o `sdd preflight` como sensor: o aviso `READ_EXTRA does not declare it` sumiu depois da
correção. O `workflow.md` passou de 300 linhas e ganhou um sumário no topo. O `SKILL.md` não mudou de tamanho
(19.988 chars). Dívida anterior, fora deste retrofit: o `argument-hint` no topo do `SKILL.md` (A4 e G2 da auditoria).

## [1.14.6] — 2026-11-10

### Issue existente: sprint, score e fixVersion também pelo `PUT` REST

A skill dizia, em quatro lugares, que o MCP `editJiraIssue` era o único caminho automatizado para gravar sprint e
story points numa issue já criada, e mandava avisar o dev quando o MCP faltasse. Medido em 2026-11-10: um
`PUT /rest/api/3/issue/<KEY>` com `customfield_10020` (id da sprint em número puro), `customfield_10016` e
`fixVersions` respondeu `204`, e o `GET` de releitura leu a sprint ativa, os pontos e a versão. Agora o `campos.md`
traz o `curl` desse `PUT` como caminho sem MCP, com o MCP como equivalente; o `start.md`, o `workflow.md` e duas
frases do `SKILL.md` deixam de dizer "só pelo MCP". A releitura segue obrigatória: o `204` diz que a requisição foi
aceita, não o que ficou gravado. O `SKILL.md` não cresceu (19.993 → 19.988 chars). Dívida anterior, fora deste
retrofit: o `argument-hint` no topo do `SKILL.md` (A4 e G2 da auditoria).

## [1.14.5] — 2026-11-06

### O site do Jira também vem de `JIRA_URL`

A skill manda carregar `~/.hermes/.env` e usar `JIRA_BASE_URL`, mas esse cofre guarda o endereço em `JIRA_URL`. Com a variável vazia, o `curl` não devolve JSON, e o erro aparece como `JSONDecodeError`, sem citar a variável; ao pé da letra, a skill ainda mandaria parar e pedir um endereço que já está no cofre. Agora, sem `JIRA_BASE_URL`, ela usa `JIRA_BASE_URL=${JIRA_BASE_URL:-$JIRA_URL}`, e só para e pede o site sem nenhuma das duas. Medido em 2026-11-06: com o fallback, `GET /myself` deu `200`; sem nenhuma, `curl` saiu com rc 3. Dívida anterior, fora deste retrofit: o `argument-hint` no topo do `SKILL.md` (A4 e G2 da auditoria).

## [1.14.4] — 2026-11-05

### Apelidos de projeto saem do texto

Os apelidos de projeto da limpeza anterior saem do texto, também nas entradas antigas deste arquivo.
Onde a frase dependia do nome, ficou um termo genérico. As medições continuam valendo. O comportamento não muda.

## [1.14.3] — 2026-11-05

### Nomes de repositórios privados saem do texto

Nomes de repositórios privados saem do texto, também nas entradas antigas deste arquivo.
Onde a frase dependia do nome, ficou um termo genérico. As medições continuam valendo, sem identificar a origem. O comportamento não muda.

## [1.14.2] — 2026-11-04

### Nenhum site Jira fixo, e os dados da empresa saem do texto

- **`SKILL.md` e `references/`: o site vem de `JIRA_BASE_URL`.**
  - **O quê:** as chamadas REST usam `$JIRA_BASE_URL/rest/...`, e sem a variável a skill para e pede o
    endereço. A URL de um cartão casa com qualquer `*.atlassian.net`.
  - **Por quê:** o endereço de um site estava fixo em 18 lugares: a skill só servia a ele, num plugin
    público, e expunha o nome da empresa.
  - **O que muda para quem usa:** é preciso definir `JIRA_BASE_URL` no ambiente. `acli` e o MCP não usam
    essa variável.
- **Textos:** nome da empresa, repositórios privados, hosts, e-mails, chaves de ticket, IDs de instância e marca da
  instalação de origem viram substitutos fixos (`Acme`, `acme.example`, `QUO-…`), também nas
  entradas antigas deste arquivo. As medições continuam valendo, sem identificar a origem.

## [1.14.1] — 2026-11-03

### Por quê

No POR-11 (03/11/2026) a issue saiu de um repositório, e a branch espelhada nasceu em outro, que
estava na `REP-929_apresentacao_manutencao_proativa`, de outra missão e ainda sem merge. O `git status --short` saía
limpo antes da troca. Depois de `git checkout main` e `git checkout -b POR-11_apresentacao-diretoria`, ele mostrou
119 arquivos `??` (13 MB de `docs/qa/evidence/`).

A causa é o `.gitignore` da pasta daquele deck, que só existe na branch REP-929 (`git show
REP-929_apresentacao_manutencao_proativa:manutencao-proativa-2026/.gitignore`). No `checkout` ele sai do disco,
e os arquivos que ignorava ficam, porque o git não toca em arquivo ignorado. Reproduzido do zero num repo
descartável com git 2.43.0: `[]` na branch de origem, `?? deck/docs/qa/evidence/a.png` na nova.

A skill mandava conferir o status antes de trocar de branch, e não depois. Um `git add -A` na branch nova levaria
o resíduo da outra missão para o PR do ticket. No POR-11 o commit levou só o `HANDOFF.md`, pelo nome.

### O quê

- `references/start.md`, A8: depois de criar a branch, `git status --short` de novo, com o mecanismo, a ação (avisar
  o dev e adicionar pelo nome, nunca `git add -A`) e o caso medido.
- `references/start.md`, §Trabalho em dois repos, passo 2: rodar o status do A8 também no outro repo, que costuma
  estar na branch de outra missão.
- `SKILL.md`: só o `metadata.version`. Com 19.911 chars, ele está colado no teto de ~20 mil da spec, e o
  `start.md` já é leitura obrigatória antes do primeiro `start`.

### Dívida pré-existente (não mexida aqui)

O `audit_skill_quality.py` já acusava antes desta versão:

- o AVISO A4 e o ERRO G2, do `argument-hint` mantido no topo de propósito desde a 1.8.2;
- os INFO B4 (menções a `~/.hermes`), F1 (reference sem "quando ler" no texto que o check casa) e D1 (afirmações
  factuais a datar).

## [1.14.0] — 2026-10-30

### Por quê

Em 30/10/2026, o PR #13 foi mergeado e foi para produção sem cartão, e o
dev pediu o cartão depois. A skill tinha dois caminhos, e nenhum servia: o sub-fluxo B cria branch e
põe em "Em andamento" o que já acabou, e o "registrar sem começar" deixa em "Tarefas pendentes" o que
já foi entregue. O que funcionou no DEF-176 foi o seguinte:

- só a criação do B, numa chamada (`POST /issue` `201`, com sprint, pontos e responsável na releitura);
- o vínculo `Relates` ao DEF-162 (`201`);
- os steps 3 a 7 do `close`: comentário `201` (`dict 8`) e transição `204` para `Concluido`.

No `close` do DEF-175 (PR #11, merge `743cfc1`), o resumo precisava da contagem de testes, e a
única receita do step 3 era a do pytest (`def test_`), num repo com Jest. A contagem dos `it(` e
`test(` no diff do merge deu 27 adicionados e 0 removidos, o mesmo total da contagem por arquivo
(18 + 6 + 2 + 1).

As transições do DEF listaram `21 Concluido -> Concluido done`, sem acento. O exemplo do QUO
(`acli --status "Concluído"`) traz o nome com acento, e quem copia o nome de outro projeto erra o
alvo. A escolha pela categoria `done`, que o step 6 já fazia no REST, acertou nos dois cartões.

### O quê

- `references/start.md`: seção nova **Cartão retroativo: trabalho já mergeado**, no sumário.
- `references/close.md`, step 3: a contagem de testes do Jest no recorte do merge. Step 6: o item DEF.
- `references/workflow.md`: a linha do DEF na tabela de exemplos conhecidos.
- `SKILL.md`: uma frase em *Registrar cartão sem começar o trabalho* roteia para a seção nova
  (19.836 → 19.911 chars). O `metadata.version` estava em 1.13.0 desde a 1.13.1 e volta a bater com
  o `plugin.json`.

### Dívida que fica

- Passou de novo sem `skill-refactoring` o `SKILL.md`, a 89 chars do aviso C1 (20 mil). A nota da
  1.13.0 continua valendo.
- `A4 AVISO` e `G2 ERRO` pelo `argument-hint`, mantido no topo de propósito desde a 1.8.2.
- O smoke do Codex em `docs/codex/smokes.json` é o da 1.13.0. Esta versão só acrescenta texto a
  arquivos existentes, e o smoke não foi refeito.

## [1.13.1] — 2026-10-22

Distribuição individual no catálogo Codex após instalação isolada, descoberta e smoke seguro de entrada dos workflows. Conteúdo canônico compartilhado com Claude Code/Cursor. argument-hint permanece no topo para Claude; Codex o ignora e o auditor local mantém `A4 AVISO`; com validação externa estrita há `G2 ERRO` e retorno 1. O workflow usa entrada textual. Requisitos e limites em `docs/codex/compatibility.md` na raiz do marketplace.

## [1.13.0] — 2026-10-16

### Por quê

No `start` do REP-929 (16/10/2026) a issue nasceu pelo `POST /issue` do
sub-fluxo B com dois campos que a skill não pedia. O primeiro foi `assignee:{accountId}`: o B
transiciona para "Em andamento", mas nunca perguntava o responsável, e o REST não aceita `@me`. O
`accountId` veio de `GET /myself`, o comando que o `workflow.md` só mostrava para atribuir outra
pessoa depois da criação. O segundo foi `parent:{"key":"REP-699"}`, que pôs a Tarefa dentro do épico.
A seção de vínculos sugeria *vínculo* para "cartão que se relaciona a um épico". A releitura pelo
`GET` trouxe os dois: responsável gravado e pai REP-699.

O trabalho da mesma missão mora em outro repo, um monorepo de apresentações com decks de vários
projetos. O bootstrap do `.jira-project` prenderia esse repo a um projeto só. O que funcionou foi
abrir a issue do repo do projeto e espelhar a branch de mesmo nome no outro, cada uma da sua base
(`develop` e `main`), as duas medidas `0 0` no `rev-list --left-right`.

### O quê

- `references/start.md`, B1: perguntas de **épico pai** e **responsável** (default: quem abre).
- `references/start.md`: seção nova **Trabalho em dois repos (um sem `.jira-project`)**, no sumário.
- `references/campos.md`, §Criar a issue numa chamada só: `parent` e `assignee` no mesmo `POST`.
- `references/workflow.md`, §Vínculos: pertencer a um épico é `parent` (hierarquia), não vínculo.
- `SKILL.md`: uma frase no bootstrap roteia para a seção nova (19.723 → 19.836 chars, abaixo do
  teto de 20 mil; o próximo retrofit deve passar antes pela `skill-refactoring`).

## [1.12.0] — 2026-10-14

### Por quê

No `close` do REP-925 (14/10/2026) a mesma branch entrou em `develop`
por **dois** merge commits: o PR #92 (`d4466af`) e o PR #93 (`6a43598`), com o fix da revisão final.
A receita da 1.11.3 recorta pelos pais de **um** merge: aplicada ao último, `6a43598^1..6a43598^2`
deu 5 commits e 14 arquivos, só o #93. O resumo postado precisou de `d4466af^1..6a43598^2`: 33
commits (28 + 5) e 34 arquivos, medidos com `git rev-list --count --no-merges` e `git diff --stat`.

No mesmo `close`, sem MCP atlassian, o rascunho aprovado pelo dev tinha lista aninhada e crase
dentro de negrito, as duas construções que o `md2adf.py` recusa desde a 1.11.1. Foram 8 trechos
achatados **depois** da aprovação (rc 0, POST 201, releitura `dict 12`): o dev aprovou um texto e o
Jira recebeu outro, com o mesmo conteúdo e outra forma.

No `start` da mesma missão, o planejamento tinha começado numa branch `feature/staging-refresh`,
criada de uma base velha antes de o ticket existir. O A8 só sabia abrir branch nova da base. O que
funcionou, pelo reflog: renomear a branch, medir `0	7` no `rev-list --left-right`, `merge --ff-only
origin/develop` (Fast-forward de 7 commits) e medir `0	0`.

### O quê

- `references/close.md`, step 3: **mais de um PR da mesma branch** — listar os merges pela branch
  (`git log --merges --grep`) e recortar `M1^1..MN^2`; o sumário do arquivo cita o caso.
- `references/close.md`, step 4: sem MCP, o rascunho nasce no subconjunto que o `md2adf.py` aceita.
- `references/start.md`, A8: **branch que já existe com outro nome** — `branch -m`, medir, `merge
  --ff-only`, medir; com commits próprios na branch, o `--ff-only` recusa e a skill manda perguntar.
  O B5 aponta para o A8.
- `SKILL.md`: só o `metadata.version`; o texto ficou como estava (19.723 chars, perto do teto de 20 mil).

## [1.11.3] — 2026-10-14

### Por quê

No `close` da POR-5 (14/10/2026) o PR #22 entrou em `develop` por **merge
commit** (`--no-ff`, merge `00dd775`), e o step 3 do `close.md` só cobria squash e rebase +
fast-forward. Os dois pais do merge delimitaram a branch sem busca pela key:
`git log --no-merges 00dd775^1..00dd775^2` deu 62 commits e `git diff --stat 00dd775^1 00dd775`
deu 92 arquivos, os números do resumo postado. A busca pela key, que já trouxe commit de outro
cartão (1.10.0), nem foi necessária.

No mesmo `close`, o step 2 mandava listar as sub-issues pelo `acli jira workitem search`, que sem
resultado não imprime nada: o silêncio de "nenhuma" é o mesmo de uma busca que falhou. O
`GET /rest/api/3/search/jql` com `jql=parent = POR-5` devolveu uma contagem explícita, `0`.

### O quê

- `references/close.md`, step 2: a contagem de sub-issues pelo REST, com chave e status; medida só
  no caso vazio, e o texto diz isso.
- `references/close.md`, step 3: o caso do merge commit (`$M^1..$M^2`), antes do rebase + ff.
- `references/close.md`, step 10: integrado por merge commit, a key vem no nome da branch dentro
  do subject do merge.
- `references/close.md` passou de 300 linhas: ganhou `## Sumário` no topo, no formato que o C3
  da auditoria reconhece (um parágrafo em negrito não conta), e `## Passos` antes da lista.
- `SKILL.md`: só o `metadata.version`; o texto ficou como estava, a ~280 chars do teto de 20 mil.

## [1.11.2] — 2026-10-13

### Por quê

No planejamento da POR-5 (13/10/2026), a existência da versão `0.3.0` no
projeto POR foi deduzida de uma JQL: `project = POR AND fixVersion = "0.3.0"` voltou vazia e sem
erro, enquanto `0.4.0` respondia `o valor '0.4.0' não existe para o campo 'fixversion'`. O agente
disse ao dev que a versão "existe e está vazia", e o dev escolheu o rótulo sob essa premissa. No
`start`, o `GET /project/POR/versions` listou só `0.1.0` e `0.2.0`: o JQL valida o nome contra as
versões de **todos** os projetos do site, e quem tinha `0.3.0` era o ABC (ABC-6). A versão teve de
ser criada (id 10116), com o dev confirmando.

A tabela do `campos.md` já dizia que o REST é a fonte para listar versões, mas nada avisava que a
JQL calada parece uma confirmação.

### O quê

- `references/campos.md` §fixVersion: linha nova na tabela ("Saber se a versão existe no
  projeto": só o `GET …/project/<KEY>/versions`) e um aviso com o caso medido.
- `SKILL.md`, start B1: "liste as existentes **pelo REST**, que JQL sem erro não prova que existem
  no projeto".

## [1.11.1] — 2026-10-07

### Por quê

O `close` do ABC-6 (07/10/2026, no `~/.hermes`, sem MCP atlassian) passou o resumo pelo
`scripts/md2adf.py`, que saiu com rc 0 em duas construções que chegariam erradas ao Jira:

1. **Lista aninhada:** os subitens recuados sob cada versão viraram uma `bulletList` de 16 itens
   num nível só, sem hierarquia. O docstring do script dizia "aninhamento vira um nível só", mas o
   `close.md`, que é o que o agente lê, não dizia.
2. **Crase dentro de negrito:** `**`--para`:**` virou o texto "`--para`:" com a marca `strong`, e
   as crases ficariam à vista no comentário.

O contorno funcionou (um parágrafo em negrito por grupo, cada um com a sua lista; sem crase no
negrito), mas dependia de alguém notar olhando o JSON.

### O quê

- **`scripts/md2adf.py`:** `recusas()` recusa as duas construções com rc 1 e nada gravado,
  dizendo a linha (lista aninhada) ou o trecho (negrito com crase) e o que fazer. Fora de bloco de
  código; continuação recuada de item segue valendo.
- **`tests/test_md2adf.py` (novo):** 7 testes, só stdlib. Os 3 das recusas ficaram vermelhos antes
  da correção; os 4 que travam o que já funcionava passaram antes e depois. O resumo real do ABC-6,
  na forma reestruturada, continua convertendo (15 blocos).
- **`references/close.md` passo 5:** as duas recusas e a forma de agrupar.

## [1.11.0] — 2026-10-05

### Por quê

Duas lições do `start` da QUO-155 (05/10/2026), aberta à mão dentro de uma missão
do kit `sdd`:

1. O repo roda o kit `sdd`, cuja fase TICKET do `sdd run` abre a issue sozinha. O dev pediu o
   `/ticket open` à mão para ver o ticket antes de executar, e a skill não dizia que o gate daquela
   fase (`gate_TICKET`, em `bin/sdd` do kit) **não pergunta ao Jira**: ele lê
   `<missao>/10-ticket.md`. Sem esse arquivo, o `sdd run` seguinte abriria um segundo ticket na
   mesma sprint. A sessão precisou ler o gate e um `10-ticket.md` anterior para saber o que gravar.
2. O A8 do `start.md` dizia que `git rev-list --left-right --count HEAD...origin/<base>` "espera
   `0	0`". Na QUO-155 deu `2	0`, e estava certo: a base local carregava os dois commits da fase
   PLAN, ainda sem push. Um agente literal leria isso como divergência e pararia, ou "consertaria"
   com `reset`, apagando os commits da aprovação. O B5, que o `SKILL.md` manda seguir "como no A8",
   nem trazia a medição.

### O quê

- `start.md`: seção nova **"Missão `sdd`: abrir à mão sem duplicar a fase TICKET"** (com entrada no
  sumário). A rota padrão é deixar a fase TICKET abrir; à mão, são cinco passos: `10-ticket.md`
  com os campos que o gate lê, `branch:` real no `00-missao.md`, commit, `sdd note-manual <missao>
  TICKET` e a conferência `sdd why <missao> TICKET` → `issue <KEY> in the sprint`.
- `start.md` A8: o comentário do `rev-list` passa a dizer que o `0` da direita é o que prova base
  atual, e um parágrafo explica o número da esquerda (commits locais esperados, conferidos com
  `git log --oneline origin/<base>..HEAD`, nunca resolvidos com `reset`). O `0 0` da worktree,
  criada a partir de `origin/<base>`, continua certo e não mudou.
- `start.md` B5: o bloco ganha o `fetch` e o `rev-list`, e uma linha remete à leitura do A8 e à
  worktree para árvore viva.
- `SKILL.md`: o A8 diz `0` à direita em vez de `0	0`, e as Regras do `start` ganham um bullet que
  roteia para a seção nova. `SKILL.md` 19.412 → 19.654 chars (289 → 291 linhas).

## [1.10.0] — 2026-10-05

### Por quê

Duas lições do `close` do ABC-4 (05/10/2026, no `~/.hermes`), feito sem o MCP atlassian e com o
trabalho já no `main`:

1. O fallback sem MCP mandava montar o ADF à mão e rodar a varredura de marks, mas não trazia o
   conversor. A sessão teve de escrever um para postar o resumo, e cada fechamento sem MCP
   repetiria isso, com o risco do 400 mudo que o `templates.md` descreve.
2. O ABC-4 e o ABC-5 entraram no `main` por rebase + fast-forward, sem PR e sem squash, e os
   branches já tinham sido apagados. O step 3 só sabia coletar `${BASE_BRANCH}..HEAD`, que sai
   vazio, e a nota do step 10 procura a key no subject do squash, que não existe nesse caso: a key
   está no corpo de cada commit.

### O quê

- `scripts/md2adf.py` (novo, só stdlib): converte o mesmo markdown do resumo em
  `{"body": <doc ADF>}` (ou só o doc, com `--doc`). Cobre os nós da tabela ADF do `templates.md`,
  menos itálico e tabela, e roda a varredura de marks e estrutura antes de gravar: rc 1 sem gravar
  quando ela reprova, rc 2 em uso inválido.
- `close.md` step 5: o fallback ganha o comando do script. `templates.md`: a linha do fallback
  aponta para ele. `SKILL.md` step 5: o script entra na frase "Sem MCP".
- `close.md` step 3: receita para o trabalho já integrado sem squash — busca pela key **ancorada
  no início da linha** (`-E --grep "^KEY([^0-9]|$)"`) e contagem de arquivos e testes **commit a
  commit** (`git log --no-walk`, com array por causa do zsh). Step 10 e `SKILL.md` step 3 remetem a
  ela.
- `SKILL.md` 19.255 → 19.412 chars (287 → 289 linhas).

### Verificação

- A saída do script para o resumo do ABC-4 é igual (JSON comparado) ao corpo que o Jira aceitou
  (`201`, releitura `dict 8`). O resumo do ABC-5 e o template de fechamento da skill convertem
  sem erro; um markdown sintético cobre títulos, parágrafo em várias linhas, as duas listas com
  linha de continuação, link, bloco de código, `---` e CRLF. A varredura reprova mark em string e
  conteúdo sem nó, com o caminho do nó.
- Busca medida no `~/.hermes`: o `--grep 'ABC-4'` sem âncora trouxe `1973859`, do ABC-5, cujo corpo
  cita "ABC-4 #2"; a ancorada na base inteira trouxe ainda 5 commits de HANDOFF posteriores; e um
  `diff <primeira>^ <última>` sobre essa lista somaria o backup intercalado (151 arquivos). A
  contagem por commit dá 21 arquivos e 31 testes (ABC-4) e 20 e 14 (ABC-5), os números postados.

## [1.9.1] — 2026-10-05

### Por quê

Passada da `skill-refactoring`, pedida pelo JorUge depois da 1.9.0. A medida certa mostrou que o
`SKILL.md` não estava acima do orçamento: 19.950 chars (o auditor conta `len()`), e não os 20.478
que a 1.9.0 registrou, porque `wc -c` conta bytes e o acento em UTF-8 ocupa dois. A passada
seguiu mesmo assim, para abrir folga: só sai do `SKILL.md` o que já está repetido, provado por
comparação com as references.

### O quê

- `SKILL.md` 19.950 → 19.255 chars (315 → 287 linhas). Viram ponteiro de uma linha os três
  blocos de código que o `start.md` já traz por inteiro: o `curl` de releitura (A6), os comandos
  de branch (A8) e o JSON do `create --from-json` (B3). A worktree fica no A8, onde se age, e sai
  da Regra. Saem duas repetições internas: a frase do `commentBody` no close step 5 (está na
  assinatura e nas Armadilhas) e o erro "branch fora da base" (é a Regra do `git status` sujo); o
  bootstrap do `.jira-project` fica mais curto, com os mesmos comandos.
- `templates.md`: o ponteiro "Comando pronto no `SKILL.md §Comando: close` step 5" estava morto
  desde a 1.6.3, que moveu o comando para o `close.md`; agora aponta para lá.
- `start.md` A8: serviço de sistema se confere com `systemctl show`, sem `--user`.
- A 1.9.0 registrou bytes como chars; as duas entradas dela foram corrigidas.

### Verificação

Auditoria limpa antes e depois, e o gate de regressão sem `NOVO`, `SUMIU` nem `CLAIM`. Um agente
sem contexto leu só a skill e respondeu às cinco perguntas que dependem do que saiu do `SKILL.md`
(criar issue com sprint e pontos, conferir a gravação, branch numa árvore viva, o `commentBody` e
o bootstrap), indo às references pelo roteamento.

## [1.9.0] — 2026-10-05

### Por quê

O `start` A8 fazia `git checkout <base>` e `git pull` antes de criar a branch. Num checkout de
onde um serviço roda, isso troca o código que o próximo restart carrega, e o `pull` na base já é
deploy. No PRC-65 (05/10/2026) o repositório servia o MCP da `main`, e o JorUge teve de
pedir a worktree no argumento do `/ticket`. Partir de `origin/<base>` sem `--no-track` deixa a
branch rastreando a base (medido num repo descartável: `@{u}` = `origin/main`), e um `push` ou
`pull` sem argumentos aponta para ela.

### O quê

- `references/start.md` A8: a árvore viva vai para worktree (`git worktree add --no-track -b …
  origin/<base>`), com a medição `0 0` da base, como detectar (`WorkingDirectory` da unit) e o
  porquê do `--no-track`.
- `references/close.md` step 10: em worktree, nada de `checkout` nem de `pull` na árvore viva
  (atualizá-la é deploy, decisão à parte); `git worktree remove` depois do merge, e a recusa dele
  é o sensor de que nada ficou para trás.
- `references/campos.md`: anotar os ids do `POST /issue` como comentário datado no
  `.jira-project`.
- `SKILL.md`: só o roteamento, na regra da branch e no close step 10.

### Dívida (não consertada aqui)

O `SKILL.md` já estava em 20.306 bytes antes deste retrofit (19.784 chars: a medida desta
entrada era `wc -c`, corrigida na 1.9.1); a lição entrou nas references, e a folga pede uma
passada da `skill-refactoring`.

## [1.8.2] — 2026-10-05

### Por quê

Reparo autorizado das duas dívidas que as entradas 1.8.0 e 1.8.1 carregavam: o `argument-hint` no
topo do frontmatter (A4/G2) e a falta de eval de gatilho (F4).

O `argument-hint` **fica no topo, e deixa de ser dívida.** O Claude Code só lê esse campo ali (é o
hint do `/ticket` no autocomplete). Movido para `metadata`, o validador fica verde e a dica some. O
auditor da `skill-quality-audit` (desde a 0.5.0) já o classifica como INFO, custo aceito, porque o
`plugin.json` declara `platforms: ["claude-code"]`. O teste frio mostra o limite: copiada sozinha,
fora do plugin, a skill volta a dar AVISO A4. Por isso a decisão agora fica escrita na própria
skill, no campo `compatibility` da spec, e não só no manifesto.

### O quê

- `SKILL.md` frontmatter: `compatibility` declara Claude Code, explica o `argument-hint` e lista o
  que a skill exige (acli, credenciais Jira). O `argument-hint` não muda.
- `assets/trigger-evals.json` (novo): 20 consultas, 10 que devem disparar e 10 quase-acertos de
  outras skills do marketplace (TODO.md → issues do GitHub, release notes, GitHub Release, review
  de PR, deploy, sprint planning na agenda, mensagem de commit, card no Trello, issue em repo
  público, auditoria da própria skill), no formato do otimizador do `skill-creator`.
- `SKILL.md` §Referências: cita o eval set e quando usá-lo (antes de mudar a `description`). Sem
  isso o `assets/` ficava órfão (AVISO B1).
- Auditoria: antes 0 erro, 0 aviso, 6 INFO; depois 0 erro, 0 aviso, 5 INFO (F4 resolvido; A4 e G2
  seguem INFO por decisão). `SKILL.md` 19.474 → 19.784 chars, abaixo dos 20 mil. O eval set ainda
  não foi rodado com LLM: existe e é válido, mas a taxa de acerto não está medida.

## [1.8.1] — 2026-10-05

### Por quê

Abrindo dois cartões com subtarefas no PRC (PRC-53 e PRC-60), as subtarefas criadas com `parent`
herdaram a sprint da mãe, mas voltaram com `fixVersions: []` no `GET` REST, embora a mãe tivesse
a versão. A skill não avisava, e o `split` nem menciona o campo: o cartão sairia sem rótulo de
release sem ninguém notar. O conserto, um `PUT` por subtarefa (`204`) com releitura, funcionou.
Criar a subtarefa já com o campo, num `POST /issue` com `parent`, funcionou numa chamada só (10
subtarefas, todas `201`), sem a janela entre o `create` e o `edit --parent` do `acli`.

### O quê

- `references/workflow.md` §Sub-issues: o caminho REST numa chamada (`parent` + id do tipo
  Subtarefa + `fixVersions`), apontando para `campos.md` §Os dois ids, e o aviso de que a
  subtarefa herda a sprint mas não a `fixVersion`, com o conserto e a releitura.
- `SKILL.md`: só a versão. O arquivo está no teto de ~20 mil chars, e a roteadora do
  `workflow.md` já cita "ao criar sub-issues".
- Dívida pré-existente, não tratada aqui: `argument-hint` no topo do frontmatter (INFO A4/G2).

## [1.8.0] — 2026-10-04

### Por quê

Fechando o ABC-3 numa sessão sem o MCP atlassian, o fallback da skill era o `acli` — que sai 0
mesmo quando falha, então nem o comentário nem a transição tinham sensor no próprio comando. O
REST do Jira devolve código HTTP de verdade (`201` no comentário, `204` na transição) e foi o
caminho usado, com releitura batendo. E o cartão chegou ao `close` ainda em "Tarefas pendentes" e
sem responsável — o `close` não olhava isso, e fechar assim deixa o cartão sem dono na sprint.

### O quê

- `references/close.md` step 1: `GET ?fields=status,assignee`; `assignee` nulo → oferecer
  `--assignee "@me"`; status na categoria `new` → avisar que o cartão nunca foi iniciado.
- `references/close.md` step 5: fallback sem MCP pelo REST (`POST /issue/<KEY>/comment` com
  `{"body": <ADF>}`, espera `201`); o `acli comment create` fica como segunda opção.
- `references/close.md` step 6: transição por REST (`GET /transitions`, escolher o destino com
  categoria `done`, `POST` por id, espera `204`, releitura); ABC documentado (id `41`, direto de
  "Tarefas pendentes").
- `SKILL.md`: só trocas de texto nos steps 1, 5 e 6 do `close` (o arquivo está no teto de ~20 mil chars).
- Dívida pré-existente, não tratada aqui: `argument-hint` no topo do frontmatter (ERRO G2 / AVISO A4).

## [1.7.0] — 2026-10-02

### Por quê

Pedido "enriquece a descrição atual do ABC-2 com o que evoluímos aqui": a skill só tinha template
para a descrição de issue **nova**. O caminho óbvio, um `PUT` com `description` montada do zero,
substitui o campo inteiro e apaga o texto do autor — no ABC-2, dois relatórios colados.

### O quê

- `references/templates.md` §Enriquecer a descrição de uma issue existente: backup pelo `GET`,
  ADF novo = `original.content + rule + seção datada`, varredura de marks e estrutura no documento
  inteiro, `assert` do prefixo antes do `PUT`, `204` e releitura comparando o prefixo com o backup.
  Validado no ABC-2 em 02/10/2026 (6 → 22 nós, `original preservado: True`).
- `SKILL.md`: a roteadora do `templates.md` passa a citar esse caso.
- Dívida pré-existente, não tratada aqui: `argument-hint` no topo do frontmatter (ERRO G2 /
  AVISO A4 da auditoria; warning do `validate-versions`).

## [1.6.3] — 2026-10-01

### Por quê

O `SKILL.md` fechou a 1.6.2 com 19.999 chars, no limite de ~20 mil, e a próxima lição não caberia
sem estourar o orçamento. Aplicada a `skill-refactoring` (progressive disclosure), sem extrair
narrativa de workflow (o caso real da skill mostra que isso quebra o encadeamento) e sem tocar na
tabela de armadilhas.

### O quê

Três blocos que as references já traziam por extenso viraram ponteiro no `SKILL.md` (19.999 →
19.387 chars, 326 → 311 linhas):

- close step 5: o `curl` que relê o comentário fica em `references/close.md` step 5 (idêntico);
  no `SKILL.md` restam o endpoint e o critério (`body` objeto; `str` = ADF recusado).
- Erros → MCP atlassian: a migração do endpoint (`/v1/sse` → `/v1/mcp`, `authv2`) fica em
  `references/campos.md §Issue existente`, que já tinha a versão completa.
- Detecção de issue pela branch: o pseudo-código JavaScript vira uma frase com o mesmo regex.

Como reverter: `git revert` do commit desta versão.

## [1.6.2] — 2026-10-01

### Por quê

Na abertura do ABC-1 o projeto Jira ABC ainda não existia. O bootstrap da skill só sabia perguntar
key e board de um projeto existente, e o executor teve de descobrir sozinho o `POST /project`, o
template team-managed, o board criado junto e os ids de tipo por projeto. O board novo também só
tinha uma sprint `future`, e o item 3 de "Quando não aparece sprint ativa" oferecia apenas criar
sprint ou deixar no backlog.

### O quê

- `references/workflow.md` ganha `## Projeto novo`: confirmação com o dev, `POST /project` (Scrum
  ou Kanban, team-managed), board pela API agile, releitura do projeto para `id` e `issueTypes`
  (no ABC a subtarefa é `Subtask`, não `Subtarefa`).
- `SKILL.md` roteia o bootstrap para essa seção quando o projeto não existe no Jira.
- `references/campos.md`: sprint `future` existente vira terceira opção (id em número puro grava;
  releitura mostra `state: future`, medido no ABC-1).

## [1.6.1] — 2026-10-01

### Por quê

Na abertura do QUO-153 a fixVersion proposta (0.10.0) não existia no Jira. O B1 do `start` dizia só
"liste as existentes e proponha a próxima" e não tratava o caso de a próxima faltar — ao contrário do
close step 7, que manda parar e perguntar. O executor leu a subseção de criação da issue, não a tabela
de operações da §fixVersion, e remontou o `POST /version` por conta própria. Funcionou, mas por sorte:
a receita estava a uma seção de distância e nada apontava para ela.

### O que mudou

- `SKILL.md` B1: versão proposta inexistente → confirmar com o dev, criar por REST
  (`campos.md §fixVersion`), usar o `id` devolvido no `fixVersions` do POST.
- `references/campos.md §fixVersion`: parágrafo com o caso medido (0.10.0 → id 10110, releitura
  `['0.10.0']`).

## [1.6.0] — 2026-09-28

Progressive disclosure da skill `ticket` pela spec do agentskills.io, a partir da auditoria
`skill-quality-audit` v0.2.0. Nenhum fato, comando ou armadilha saiu: o que deixou o `SKILL.md`
foi para `references/`, e o que já existia lá virou apontador em vez de cópia.

### Por quê

- **C1 (ERRO):** o `SKILL.md` tinha 769 linhas e 34.461 chars — acima do teto de 500 linhas e
  do orçamento de ~5.000 tokens (20.000 chars) que a spec recomenda para o corpo.
- **A4:** `argument_description` e `user_invocable` eram campos de topo fora da spec. O Claude
  Code também não os lia: a doc de skills diz que o nome do campo tem de bater com a tabela, hífen
  incluído, e que campo desconhecido é ignorado sem erro. Os dois eram letra morta.
- **C3:** `references/workflow.md` tinha 468 linhas e nenhum sumário.
- **F1/F2 (info):** references citadas sem dizer quando ler, e nenhuma seção de armadilhas.

### O que mudou

- **Frontmatter:** `argument_description` virou `argument-hint: "start (open) | split | close | status"`,
  o campo real do Claude Code (dica no autocomplete do `/ticket:ticket`), que passa a funcionar
  agora. Ele segue fora da spec aberta, então o auditor ainda o aponta (A4) e um upload para o
  claude.ai o recusaria; fica porque o plugin é só `claude-code` (`platforms`), onde plugin skills
  aceitam todos os campos da tabela do Claude Code. `user_invocable: true` saiu: o
  `user-invocable` do Claude Code já vale `true` por padrão, então o comportamento é o mesmo. `metadata.version` estava em 1.5.0
  (defasado desde a 1.5.1) e foi alinhado em 1.6.0.
- **`SKILL.md` (769 → 323 linhas, 34.461 → 19.685 chars):** fica com a detecção de projeto, o
  roteamento, o esqueleto executável de cada comando (comando principal + regra de cada passo), as
  regras e uma seção nova **Armadilhas e tratamento de erros**, que junta numa tabela os sensores
  que mentem (exit 0 do `acli`, lag da JQL, `@me`, `commentBody`, `comment create`, `comment list`
  achatando ADF, flag `released`). As credenciais REST são carregadas uma vez, no topo, em vez de
  em cada bloco. Cada reference agora é citada com a condição de leitura.
- **`references/start.md` (novo, 297 linhas):** os sub-fluxos A e B e o "registrar sem começar"
  por extenso, como estavam no `SKILL.md`.
- **`references/close.md` (novo, 196 linhas):** os 11 passos do `close` por extenso.
- **`references/campos.md` (novo, 294 linhas, com sumário):** a metade de `workflow.md` sobre
  sprint, story points, `fixVersion` e a releitura, mais a criação por REST com `fixVersion` numa
  chamada e o conselho de montar o ADF num script gravado em arquivo (vindos do sub-fluxo B), e os
  arquivos de config do MCP (`~/.claude.json`/`.mcp.json`) que só estavam no tratamento de erros.
- **`references/workflow.md` (468 → 243 linhas):** fica com transições, branch base, tipos, gotchas
  do `acli`, sub-issues e vínculos; ganhou o comando pronto de atribuir por accountId, que estava
  no sub-fluxo A. Abaixo de 300 linhas, dispensa sumário.
- Citação entre references só pelo nome do arquivo, sem o prefixo `references/`, dizendo que o
  `SKILL.md` roteia o alvo.
- `description` não foi tocada.

**Auditor** (`audit_skill_quality.py --external off --no-changelog-required --desc-budget 0`):
antes 1 ERRO (C1) + 3 AVISOS (A4, C1 chars, C3); depois 0 ERRO + 1 AVISO (A4 do `argument-hint`,
mantido de propósito, ver acima).

**Como reverter:** `git revert` do commit que traz esta entrada.

## [1.5.1] — 2026-09-18

Duas correções de precisão vindas de um `close` real (QUO-133, projeto QUO), as
duas sobre o mesmo ponto cego: o fluxo descrevia o caminho certo com um detalhe
errado, e o detalhe só cobra no fim.

### O campo do MCP é `commentBody`, não `body`

O step 5 do `close` documentava a chamada com `body:`. O servidor recusa com
`MCP error -32602: Invalid arguments for tool addCommentToJiraIssue: Required at
commentBody` — e a validação roda **depois** de o corpo ter sido transmitido, de
modo que o engano custa reenviar o resumo de fechamento inteiro, que é a parte
cara da chamada. Corrigido no exemplo, com o porquê ao lado: o valor da linha não
é saber o nome, é saber que descobri-lo tarde tem preço.

### `close` depois de o PR já estar mergeado

Os steps 8-10 (commitar pendências, abrir PR, voltar à base) assumem que o
`close` é quem publica. Havia ressalva para o commit direto na base, mas não para
a forma mais comum — mergear e **depois** fechar —, em que não há pendência a
commitar, PR a abrir nem base para voltar, e o step 9 abriria um PR vazio de uma
branch já integrada.

Junto vem o efeito colateral que só aparece nessa ordem: com a base em checkout,
o **step 1 não detecta a issue** (o regex casa o nome da branch, e a branch é a
base). A key está no subject do commit de squash — `git log -1 --format='%s'` a
devolve —, e a nova ressalva manda conferir isso com o dev antes de pedir a key,
com a cautela de que o último commit pode ser de outro cartão.

- `description` não foi tocada.

## [1.5.0] — 2026-09-11

Quatro lições de um `close` real (REP-877, projeto REP). Três são sensores que
mentem de formas diferentes; a quarta é um passo que faltava no fluxo.

### `acli jira workitem comment` é um GRUPO, não um comando

`acli jira workitem comment --key ... --body-file ...` devolve
`✗ Error: unknown flag: --key`, que soa como flag errada e manda a investigação
para o lugar errado. O comando é **`comment create`**. A skill dizia "postar via
`acli --body-file`" sem nomear o subcomando; agora nomeia, com exemplo.

### 🔴 `acli comment list --json` achata o ADF para texto puro

O sensor óbvio para "o comentário ficou formatado?" é reler pelo `acli`. Ele
devolve o `body` como **string crua** mesmo quando o ADF foi armazenado
perfeitamente — e a conclusão natural ("o ADF não foi interpretado") é falsa.
Quase virou um defeito reportado que não existia: o REST mostrou o `body` como
objeto, com os 17 nós certos.

A skill já avisava que o **exit code** do `acli` não é sensor. Esta é a mesma
família por outra porta: a **leitura de volta** também não é. O veredito é o
`GET /rest/api/3/issue/<KEY>/comment`, e o comando pronto está no step 5 do
`close`.

### A tabela de transições descrevia convenção como se fosse restrição

A linha do REP dizia "duas transições (`Aprovação`, depois `Finished`)". Medido: a
partir de `Em andamento` existe `id=31 Itens concluídos → Finished`, que **pula a
Aprovação**. O caminho de duas etapas é o **processo do time**, não um limite do
board — e vale segui-lo mesmo assim, porque é o rastro que o time espera; o
atalho economiza uma chamada e apaga a etapa do histórico.

Junto, um detalhe que a Regra 1 implicava sem dizer: **o conjunto de transições
muda conforme o status atual**. De `Aprovação` aparece `id=6 DONE → Finished`,
que não existe a partir de `Em andamento`. Reaproveitar ids de uma leitura
anterior quebra.

### O `close` não perguntava `fixVersion`

O `start` pergunta sempre; o `close` fechava um ticket que foi a produção sem
rótulo de release — foi o que aconteceu na REP-877. Novo step 7 (os seguintes
renumerados): lê o campo, compara com as tags do repo, e trata o caso difícil
com cuidado — quando a versão **não existe** no Jira, para e pergunta, porque
criar `fixVersion` é ato de nível de projeto, não detalhe de fechamento.

## [1.5.0] — 2026-09-11

Quatro lições de um `close` real (REP-877, projeto REP). Três são sensores que
mentem de formas diferentes; a quarta é um passo que faltava no fluxo.

### `acli jira workitem comment` é um GRUPO, não um comando

`acli jira workitem comment --key ... --body-file ...` devolve
`✗ Error: unknown flag: --key`, que soa como flag errada e manda a investigação
para o lugar errado. O comando é **`comment create`**. A skill dizia "postar via
`acli --body-file`" sem nomear o subcomando; agora nomeia, com exemplo.

### 🔴 `acli comment list --json` achata o ADF para texto puro

O sensor óbvio para "o comentário ficou formatado?" é reler pelo `acli`. Ele
devolve o `body` como **string crua** mesmo quando o ADF foi armazenado
perfeitamente — e a conclusão natural ("o ADF não foi interpretado") é falsa.
Quase virou um defeito reportado que não existia: o REST mostrou o `body` como
objeto, com os 17 nós certos.

A skill já avisava que o **exit code** do `acli` não é sensor. Esta é a mesma
família por outra porta: a **leitura de volta** também não é. O veredito é o
`GET /rest/api/3/issue/<KEY>/comment`.

### A tabela de transições descrevia convenção como se fosse restrição

A linha do REP dizia "duas transições (`Aprovação`, depois `Finished`)". Medido: a
partir de `Em andamento` existe `id=31 Itens concluídos → Finished`, que **pula a
Aprovação**. O caminho de duas etapas é o **processo do time**, não um limite do
board — e vale segui-lo mesmo assim, porque é o rastro que o time espera; o
atalho economiza uma chamada e apaga a etapa do histórico.

Junto, um detalhe que a Regra 1 implicava sem dizer: **o conjunto de transições
muda conforme o status atual**. De `Aprovação` aparece `id=6 DONE → Finished`,
que não existe a partir de `Em andamento`. Reaproveitar ids de uma leitura
anterior quebra.

### O `close` não perguntava `fixVersion`

O `start` pergunta sempre; o `close` fechava um ticket que foi a produção sem
rótulo de release — foi o que aconteceu na REP-877. Novo step 7 (os seguintes
renumerados): lê o campo, compara com as tags do repo, e trata o caso difícil
com cuidado — quando a versão **não existe** no Jira, para e pergunta, porque
criar `fixVersion` é ato de nível de projeto, não detalhe de fechamento.

## [1.4.1] — 2026-09-10

Uma sessão real (abertura do **QUO-122** no projeto QUO) cobrou a conferência que a
1.4.0 tinha acabado de alinhar. Todas as lições abaixo foram **medidas**.

### Fixed

- **A JQL de conferência tem lag de indexação — e a 1.4.0 a tinha promovido a
  sensor** (`SKILL.md` sub-fluxos A/B, `references/workflow.md §Conferir que
  gravou`). Segundos após um `POST /issue` que nasceu com `customfield_10020: 405`,
  `key = QUO-122 AND sprint in openSprints()` devolveu `{"issues":[]}` enquanto
  `GET /issue/QUO-122?fields=customfield_10020` já mostrava `(405, "Formulário",
  active)`; a mesma JQL achou a issue segundos depois. Quem seguisse a regra
  *"se não bater, reportar a falha"* anunciaria ao dev um cartão no backlog que
  **estava** na sprint — o alarme falso que a seção existe para evitar, e pelo
  qual o `sprint list-workitems` já tinha sido descartado (por paginação). O
  veredito pós-criação passa a ser a **leitura do campo**; a JQL fica para
  conferência tardia, com o desempate `key = X` sozinha, que separa "não está na
  sprint" de "ainda não indexou". Três sensores desta skill já falharam de três
  jeitos diferentes — paginação, lag e silêncio —, e o texto agora diz isso.
- **`acli workitem search` que não casa nada imprime NADA** — sem linha, sem
  "0 results", sem erro, e ainda sai 0. Saída vazia é indistinguível de comando
  quebrado, então não vale como veredito. Registrado ao lado do `✗ Failure` que
  sai 0.

### Changed

- **Um `GET` do REST substitui o par de ferramentas na releitura.** A 1.2.0 tinha
  tornado a conferência *por campo* ("o sensor difere por campo") e o resultado
  prático era rodar `acli view` para dois campos e `curl` para o `fixVersion`. Um
  `GET /issue/<KEY>?fields=status,assignee,fixVersions,customfield_10016,customfield_10020`
  lê os cinco de uma vez e responde na hora — a assimetria continua verdadeira
  (o `acli` **não** lê `fixVersions`), só deixa de custar duas chamadas.

### Added

- **Os dois ids que o `POST /rest/api/3/issue` exige** (`references/workflow.md`).
  O corpo pede `project` e `issuetype` por **id**, e o `.jira-project` guarda a
  *key* — a receita de criação em uma chamada estava incompleta sem isso.
  `GET /project/<KEY>` e `GET /issue/createmeta/<KEY>/issuetypes` resolvem, com os
  valores medidos em QUO como exemplo (e o lembrete de confirmar: tipo de issue é
  configuração de projeto).
- **O envelope de `board list-sprints --json` é `{"sprints":[…]}`** — não lista
  nua, não `values`. Um parser escrito por analogia com outras APIs do Jira quebra
  com `'str' object has no attribute 'get'`, mensagem que não sugere o formato
  certo.
- **O construtor de ADF vai num arquivo, não num heredoc canalizado**
  (`references/templates.md`). Um typo (`])` onde cabia `]}`) faz o Python apontar
  para "linha N de stdin" e obriga a repassar o script inteiro; em arquivo, o
  conserto é uma linha. E heredoc **quotado** entrega UTF-8 intacto — tirar acento
  "por segurança" só custa a rodada de devolvê-los.

## [1.4.0] — 2026-09-03

Duas frentes: três lições **medidas** numa sessão real de 2026-09-02 (abriu 4 cartões
REP-850…REP-853, criou vínculos de bloqueio e comentou num quinto — o detalhe está em
`skills/ticket/CHANGELOG.md`) e o prompt audit da skill contra o modelo atual
(`/claude-api prompt-audit`, alvo Claude Fable 5.1), a última da rodada de 16 skills do
marketplace. Relatório e diff do audit ficaram fora do repo; aqui vai o quê e o porquê.

### Added

- **Vínculos entre issues (`references/workflow.md §Vínculos entre issues`).** Não havia nada
  sobre `issueLink`, e o campo só existe via REST. O detalhe que morde: em
  `POST /rest/api/3/issueLink` **quem executa o verbo `outward` é o `inwardIssue`** — ler o
  payload da esquerda para a direita monta o oposto do que se queria, e o Jira aceita os
  dois sentidos sem erro. Entram os tipos de link do site, o exemplo na direção certa, a
  releitura de conferência **pela issue-alvo** (mesma disciplina de sprint/story points) e
  a remoção de link errado, um id por chamada (a lista inteira numa URL devolve `HTTP 000`,
  que parece falha de rede).
- **Checagem de estrutura do ADF junto com a de marks (`references/templates.md §Antes de
  postar`).** A varredura da 1.3.0 só olhava `marks`; um helper de lista que repassa strings
  direto para `content` gera `{"type":"paragraph","content":["texto"]}`, sem mark nenhuma, e
  a varredura passava **limpa** — o Jira devolvia o mesmo 400 mudo. Agora todo item de
  `content` tem de ser nó com `type`, o relatório traz o caminho (`root.paragraph.content[1]`)
  e a receita é normalizar string→nó na entrada do helper.
- **Registrar cartão sem começar o trabalho (`SKILL.md §Registrar cartão SEM começar`).** O
  sub-fluxo B assumia que criar issue é o primeiro passo de programar (branch + "Em
  andamento"). Defeito de QA/code review registrado para o time priorizar não é isso: a
  branch nasce vazia e o status mente. A seção diz quando pular branch e transição
  (sprint, pontos, `fixVersion` e releitura continuam), e as Regras distinguem "abrir para
  já começar" de "registrar para priorizar".

### Changed — prompt audit

- **PII fora do corpo.** O e-mail pessoal e o nome de uma pessoa serviam de "prova" da
  regra `--assignee "@me"` em `SKILL.md` e `workflow.md`; a regra e o sintoma
  (`✗ Failure … trace id`) ficam, a identidade sai.
- **Changelog fora do workflow.** O blockquote "Correção de 2026-08-07: esta skill
  afirmava…" era um diff contra uma versão do prompt que o modelo nunca viu; fica só a
  instrução viva ("entre com a saída do comando").
- **Tabela de sensores alinhada.** `workflow.md §Sprint e Story Points` ainda listava
  `sprint list-workitems` como forma de conferir — o comando que a 1.2.0 tirou do papel de
  sensor por paginar. A célula aponta para o JQL `sprint in openSprints()`.
- **Arqueologia vira regra.** Treze trechos "medido no QUO-74 (2026-08-07) e de novo no
  QUO-107…" perderam ticket, projeto e história; ficou a regra com o mecanismo da falha e,
  onde havia, um único carimbo de verificação. As falhas são das ferramentas (`acli` sai 0,
  paginação, 400 mudo, `fixVersion` cego), não do modelo — por isso nenhuma regra saiu.
- **Tom normal nas Regras**: `SEMPRE`/`NUNCA`/`DEVE` em cinco linhas viram frase plana com a
  razão ao lado (o modelo atual sobre-aplica ênfase em caps).
- **`yarn lint` deixa de ser regra** numa skill multi-projeto ("rodar o lint do projeto, o
  mesmo que o CI roda"); `/usr/bin/acli` vira `acli`; fraseado migratório ("elimina o
  ritual", "segundo plano agora", "caminho antigo") reescrito como estado presente; nota do
  template de descrição corrigida (no sub-fluxo B a descrição vai em ADF, não texto puro);
  typo que invertia uma instrução ("não cheque" → "não chute").
- **Description 498 → 456 chars, 10 → 8 gatilhos** (saem `/ticket`, que é invocação por
  slash, e `open`, genérico demais). Estava a 2 chars do cap de 500 que derruba o gatilho em
  silêncio, e crescia a cada retrofit.

Registrados sem mudança: `~/.hermes/.env` ×4 como fonte das credenciais REST (convenção da
equipe; falha alto se faltar), "(Passo 04.1)"/"(Passo 05)", o trecho JS de detecção da
branch, e a leitura das duas references em todo comando.

## [1.3.0] — 2026-08-26

A skill já mandava montar ADF por script e já avisava que malformado é recusado
"sem dizer qual nó". O que faltava era o passo seguinte: **como descobrir qual
nó**. Sem isso, o aviso só antecipa a frustração — não a resolve.

Motivador concreto (REP-822): um helper de comentário recebeu `"strong"` como
**string** onde esperava lista. O loop iterou caractere a caractere e gerou
`{"type":"s"}`, `{"type":"t"}`, `{"type":"r"}`… O JSON ficou sintaticamente
válido, `json.tool` passou, e o Jira devolveu **400 sem nomear nada**. Montar por
script não impediu o erro — o script também erra.

### Added

- **`references/templates.md` ganha §"Antes de postar: valide o ADF"**: a lista
  dos 6 `marks` aceitos (`strong`, `em`, `code`, `link`, `strike`, `underline`)
  e uma varredura de ~10 linhas que percorre o documento e falha nomeando as
  marks inválidas. Troca um 400 cego por um diagnóstico exato.
- **Receita de conserto sem remontar**: quando a varredura acusa marks quebradas
  em caracteres soltos, juntar os caracteres de cada nó e substituir pela palavra
  resultante recupera o payload já montado.
- **Ponteiro para o suspeito seguinte**: se a varredura de marks vier limpa e o
  400 persistir, o problema costuma ser um `type` de nó fora da tabela (`bold` em
  vez de `strong`, `italic` em vez de `em`).

### Changed

- **`SKILL.md` deixa de tratar "monte por script" como suficiente.** O texto
  agora diz explicitamente que o script também erra e aponta para a varredura
  como passo obrigatório antes do POST.

## [1.2.0] — 2026-08-24

Rodada motivada por uma constatação desconfortável: das quatro armadilhas
medidas em 2026-08-07 (QUO-74) e registradas como pendência, **duas voltaram a
cobrar pedágio no QUO-107**, 17 dias depois, do mesmo jeito. Uma lição que não
entra na skill é uma lição que se paga de novo.

### Added

- **fixVersion ganha seção própria em `references/workflow.md`.** O campo não
  existia em lugar nenhum da skill, embora seja parte do que se decide ao abrir
  um cartão. É o campo com os piores sensores locais: `acli` não escreve **nem
  lê** (devolve `[]` sobre valor gravado), o MCP não confirma, e `updated` não
  bumpa. Tudo por REST, com tabela de operação → endpoint.
- **A flag `released` do Jira não é sensor de release.** No QUO-107 a `0.7.1`
  aparecia `unreleased` estando em produção desde 20/ago. Antes de repassar esse
  metadado ao dev, confira o artefato (`git branch -r --contains <sha>` e a
  versão no `package.json` de `origin/main`) e corrija o Jira.
- **`open`/`abrir` como alias de `start`** no roteamento. O comando não existia e
  é o que o dev digita — duas vezes na mesma sessão.
- **Criação por `POST /rest/api/3/issue` numa chamada** quando há fixVersion:
  `fixVersions` + sprint + pontos + `description` em ADF juntos. O
  `create --from-json` do `acli` não escreve `fixVersions`, então o caminho dele
  sempre exigiria um segundo passo que só existe via REST.

### Fixed

- **`--assignee` com e-mail falha; o certo é `@me`.** O `SKILL.md` mandava
  `--assignee "{username}"` e o `workflow.md` exemplificava com e-mail. O
  `userEmail` da sessão não é necessariamente a conta Jira, e o erro
  (`✗ Failure: … unexpected error, trace id: …`) não nomeia campo nem causa.
  Medido em 2026-08-07 e de novo em 2026-08-24. Para outra pessoa: accountId via
  REST.
- **`sprint list-workitems` sai do papel de sensor — entra JQL.** O step 6 vendia
  aquele comando como "confirmação independente"; ele pagina em ~30 itens e o
  cartão recém-criado cai fora da primeira página. Seguir a skill produzia
  exatamente o alarme falso que o passo existe para evitar. Medido no QUO-74 e no
  QUO-107 — nas duas vezes o cartão **estava** na sprint.
- **`acli` imprime `✗ Failure` e sai 0** — agora dito no topo dos gotchas.
  Cadeia `&&` e `$?` são decorativas; o sensor é a releitura do campo.
- **A criação de branch passa a medir a base em vez de confiar no `pull`.**
  `git pull … | tail` dentro de um `&&` devolve o exit do `tail`, então um pull
  que falhou deixa a cadeia seguir e a branch nasce de base não verificada, sem
  aviso. Poka-yoke: `git rev-list --left-right --count HEAD...origin/$BASE_BRANCH`
  deve dar `0	0`.
- **Releitura pós-criação passa a ser por campo**, porque o sensor é literalmente
  diferente para cada um: `acli view --json` serve para sprint/score e mente
  sobre fixVersion, que só o REST GET lê.

### Note

Todas as correções desta versão têm a mesma assinatura: **o passo de verificação
da própria skill é que falhava**, e falhava para o lado que parece seguro (exit
0, cadeia que continua, listagem que "não achou", campo que volta `[]`). Sensor
cego é pior que sensor ausente — ele produz confiança.

## [1.1.1] — 2026-08-07

### Fixed

- **A skill afirmava a branch base errada para o projeto `QUO`.** O `SKILL.md`
  dizia, em dois pontos (exemplo do `.jira-project` e nota da tabela de
  variáveis), que o projeto usa `main`. Usa **`develop`** —
  `origin/HEAD → origin/develop` desde a feature 017, e o fluxo é
  `develop → staging → main`. **Consequência real:** branch nova nasceria da base
  errada e a PR iria para o alvo errado, e o sintoma só aparece no merge, quando
  já custa caro. Detectado na sessão de fechamento da QUO-73, quando a base teve
  de ser corrigida à mão.
- **A nota agora manda detectar, não trocar um chute por outro.** O texto antigo
  avisava "não assuma `develop`" e em seguida cravava `main` — o mesmo erro de
  forma. Passa a ser "não assuma **nem** `main` **nem** `develop`", com o comando
  de detecção como caminho único.

### Added

- **`references/workflow.md § Branch base`** — a seção não existia, e é por isso
  que a afirmação errada sobreviveu: não havia onde ela pudesse ser contradita.
  Traz o comando de detecção (`git symbolic-ref --short refs/remotes/origin/HEAD`),
  o fallback para quando o `origin/HEAD` não está resolvido localmente
  (`git remote set-head origin -a`), tabela de estado conhecido por repo, e a
  instrução de registrar a **saída do comando**, não o que parece razoável.
- **Recomendação de declarar `BASE_BRANCH` no `.jira-project`** em vez de
  redetectar a cada uso. É a única das três camadas que não depende de alguém
  ler a documentação.

## [1.1.0] — 2026-08-04

### Added

- **Issue nova nasce dentro da sprint, com score — sem depender do MCP.**
  `acli jira workitem create --from-json` aceita `additionalAttributes` com
  `customfield_*`, então sprint e story points podem ser gravados **na criação**.
  Validado em 2026-08-04 no projeto QUO (issue descartável criada com sprint
  `405` + 3 pontos, conferida e deletada). O `start` sub-fluxo B passa a usar
  esse caminho. **Por quê:** o fluxo antigo criava a issue "pelada" e tentava
  editar depois via MCP; quando o MCP não estava autenticado a edição falhava e
  **o cartão ficava no backlog sem sprint nem pontos** — o sintoma relatado.
- **Releitura obrigatória depois de escrever sprint/score** (novo step no
  sub-fluxo A e no B), com verificação independente por
  `acli jira sprint list-workitems --board $BOARD --sprint <ID>`. Uma escrita de
  custom field pode "dar ok" e não aplicar; sem reler, a skill reportava sucesso
  enquanto o cartão continuava no backlog.
- **Como descobrir os IDs dos custom fields**, em vez de confiar nos números:
  `acli jira workitem view <KEY> --fields "*all" --json` traz ~100 campos (o
  `--json` sem `--fields` traz só 5 e **nenhum** custom field — motivo pelo qual
  o `view` parecia "não ter" sprint/score). `10016`/`10020` são do site
  de origem, não constantes do Jira.
- **Fallbacks para "não acho a sprint ativa"** (`workflow.md §Quando não aparece
  sprint ativa`): `$BOARD` errado é a causa mais comum (`board search` /
  `board list-projects`); descoberta independente do board via JQL
  `sprint in openSprints()`; e o caso legítimo de board sem sprint aberta ou
  kanban — avisar o dev em vez de inventar uma sprint.
- **Story points viraram pergunta de primeira classe** no sub-fluxo B: se o dev
  não souber pontuar, a skill propõe uma estimativa justificada para ele
  confirmar. Antes era um "(opcional)" que se perdia no meio do fluxo.

### Changed

- **Endpoint do MCP atlassian: HTTP+SSE → Streamable HTTP.**
  `https://mcp.atlassian.com/v1/sse` foi descontinuado em **30/jun/2026**; a
  config correta é `claude mcp add --transport http atlassian
  https://mcp.atlassian.com/v1/mcp` (`{"type": "http", ...}` no JSON).
  Documentado em `SKILL.md §Tratamento de Erros` e no `workflow.md` como a
  **primeira** coisa a checar quando o servidor expõe só
  `authenticate`/`complete_authentication` — antes esse sintoma era tratado
  apenas como falta de login.
  Registrada também a diferença medida entre os endpoints (2026-08-04): só
  `https://mcp.atlassian.com/v1/mcp/authv2` responde com
  `WWW-Authenticate: Bearer resource_metadata="…"`, o discovery OAuth (RFC 9728)
  — é a variante a usar quando a autorização não completa no `/v1/mcp`.
- `acli` de referência: v1.3.14 → **v1.3.22** (versão em que `--from-json` /
  `--generate-json` foram validados).
- Caminhos das referências passaram de absolutos
  (`~/.claude/skills/ticket/references/…`) para **relativos** (`references/…`) —
  o absoluto só resolvia na máquina que tem o symlink local, quebrando para quem
  instala pelo marketplace.
- `description` reduzida de ~1.400 para 465 chars (teto do repo é 500). A
  descrição é a superfície de triggering; descrições longas são cortadas
  silenciosamente da lista `/skills` e a skill perde o gatilho. O histórico
  detalhado vive aqui no CHANGELOG, não na descrição.

### Fixed

- **Formato do valor de sprint estava errado na doc**: o exemplo mandava
  `{"customfield_10020": {"id": 471}}`; o valor correto é o **id como número
  puro** (`405`). Um objeto ali é rejeitado/ignorado — mais uma rota para o
  cartão terminar no backlog.
- **Corrigida a afirmação "o `acli` não escreve custom fields"**, que era verdade
  só para o `edit`. A assimetria real, medida na v1.3.22: `create --from-json`
  **aceita** `additionalAttributes`; `edit --from-json` rejeita com
  `json: unknown field "additionalAttributes"`. Também não existe comando de
  sprint que mova work items (`acli jira sprint` só faz
  create/update/view/delete/list-workitems) — para issue **existente** não há
  caminho sem MCP, e a skill agora diz isso ao dev em vez de fingir sucesso.

### Origin

Retrofit pedido após sessões em que a skill "jogava os cartões no backlog e não
conseguia definir os pontos", somado ao aviso de depreciação emitido pelo próprio
servidor MCP da Atlassian. As afirmações novas foram verificadas nesta sessão
contra o Jira de produção (boards 51/QUO e 10/REP) e contra os endpoints MCP.

## [1.0.1] — 2026-05-29

### Fixed

- **Correção do "Corolário" da v1.0.0 — `acli --status` casa pelo NOME DO
  STATUS DE DESTINO, não da transição.** A v1.0.0 documentou o **inverso**
  (que `acli --status "Concluído"` falharia e que o flag casava por nome de
  transição). Em uso real (fechamento de **QUO-42** e **QUO-43**, ambos partindo
  de `Em andamento`) o comportamento observado foi o oposto:
  `acli --status "Concluído"` **funciona**, enquanto
  `acli --status "Itens concluídos"` (o *nome da transição*, id `31`) **falha**
  com `No allowed transitions found for given status`. Isso bate com o próprio
  help do `acli` (`--status` = "Status to transition the work item"). Provável
  causa do engano na v1.0.0: a falha original do QUO-41 era em `"Aprovação"`/
  `"Finished"` — status que **não existem** no board QUO —, não por casamento de
  nome; o `--status "Concluído"` nunca tinha sido testado isolado a partir de
  `Em andamento`.
- **Por quê importa:** a guidance anterior mandava evitar um comando que
  funciona e depender desnecessariamente do MCP. Corrigido em `SKILL.md`,
  `references/workflow.md`, `plugin.json`, `marketplace.json` e `README.md`.
  O MCP `transitionJiraIssue(transition:{id})` segue documentado como
  alternativa robusta. A **Regra 1** (descobrir transições / caminhar passo a
  passo) permanece — o mesmo erro também ocorre a partir de um status-fonte
  inválido.

### Added

- Nota em `workflow.md §Sprint e Story Points via MCP`: numa sessão nova o
  servidor atlassian MCP pode expor só `authenticate`/`complete_authentication`
  (as tools de escrita não aparecem no ToolSearch). Chamar
  `mcp__atlassian__authenticate`, repassar a URL ao dev e prosseguir após
  autorizar; **story points/sprint ficam bloqueados até autenticar** (o `acli`
  não escreve custom fields), mas transição e comentário (ADF) seguem via `acli`.

### Origin

Sessão de fechamento de **QUO-42 + QUO-43**: com o MCP atlassian
não-autenticado, a transição foi feita por `acli` — a tentativa pelo *nome da
transição* (`"Itens concluídos"`, conforme a doc v1.0.0) falhou, e o *nome do
status* (`"Concluído"`) funcionou, desmentindo o corolário da v1.0.0.

## v1.0.0 — 2026-05-29

### Added

- **Empacotamento inicial** da skill `ticket` (antes apenas local em
  `~/.claude/skills/ticket/`) no marketplace, com `plugin.json`, este CHANGELOG,
  entrada em `marketplace.json` e linha no `README`. Capacidades existentes:
  comandos `/ticket start | split | close | status`, detecção de projeto
  por-repo via `.jira-project` (`PROJECT`/`BOARD`/`BRANCH_PREFIX`), criação de
  issues/sub-issues, branches, e fechamento com resumo auto-gerado. Prefere
  `acli` + MCP atlassian (markdown em comentários; custom fields como story
  points/sprint que o `acli` não escreve).
- **Lição 1 — transições são por-projeto, não universais.** A documentação
  cravava a sequência do REP (`Em andamento → Aprovação → Finished`) como se
  valesse para todos os boards. O board **QUO não tem `Aprovação`**: vai
  `Em andamento → Concluído` direto, via transição **id `31`** ("Itens
  concluídos"). Agora o `close` e o `workflow.md` mandam **descobrir** as
  transições com `getTransitionsForJiraIssue` e transicionar por **id**.
- **Corolário — `acli --status` casa pelo NOME DA TRANSIÇÃO, não do status.**
  No QUO a transição p/ "Concluído" chama-se "Itens concluídos" — então
  `acli --status "Concluído"` falha, mas `transitionJiraIssue(transition:{id:"31"})`
  funciona. Documentado como o caminho confiável quando o nome diverge.
- **Lição 2 — base de branch é por-projeto.** Novo campo opcional `BASE_BRANCH`
  no `.jira-project`, com **fallback que detecta o branch default do repo**
  (`git symbolic-ref --short refs/remotes/origin/HEAD`). Substituídas todas as
  referências cravadas a `develop` em `start`/`close` por `${BASE_BRANCH}`.
  ⚠️ Não assumir `develop` — o projeto `QUO` usa `main`.

### Why / Origin

Sessão de fechamento do ticket **QUO-41**: o `/ticket close`
tentou `acli --status "Aprovação"` e `"Finished"` e falhou 2× com
`"No allowed transitions found for given status"`, porque o board QUO não tem
essa etapa. A correção (descobrir transições por id + base de branch por-projeto)
foi aplicada à skill local; este empacotamento traz a skill para o marketplace
para ganhar versionamento e o fluxo do `retrofit-skill`.
