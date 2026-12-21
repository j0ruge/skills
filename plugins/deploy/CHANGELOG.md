# Changelog — deploy

Formato: [Semantic Versioning](https://semver.org/)

## [3.4.3] — 2026-12-18

### A reference cita o caso do caminho da imagem logo no topo

**Por quê:** na 3.4.2, o caso entrou na tabela do Step 4 e num parágrafo de
`references/promotion-sensors.md`, mas a linha *Read this when…* do topo dessa reference não o
listava. Quem abre a reference pelo topo não via o caso. A observação veio do revisor independente da
retro que publicou a 3.4.2.

**O quê:** a linha *Read this when…* de `references/promotion-sensors.md` passa a incluir a promoção
que muda o caminho da imagem (repo transferido ou renomeado, novo owner ou registry). Nenhuma regra
nova.

## [3.4.2] — 2026-12-18

### O caminho novo da imagem deixa o rollback sem alvo

**Por quê:** numa promoção real, o caminho da imagem mudou junto com o dono do repositório (transferência,
com o CD derivando o dono de `github.repository_owner`) e com o compose. O rollback do CD captura o
`sha-*` da imagem em serviço e o sobe com o compose **novo**, onde aquele sha nunca foi publicado. O
rollback ficaria sem alvo justamente no primeiro deploy do caminho novo. Os sensores do Step 4 não
pegam isso, porque nenhum arquivo de workflow muda. A skill só cobria o alvo de rollback da tag móvel.

- **`SKILL.md`, Step 4.** Uma linha nova na tabela de leituras: caminho da imagem mudou → antes do
  merge, no host do deploy, `docker tag <caminho antigo>:sha-<em serviço> <caminho novo>:sha-<em serviço>`
  por serviço, conferido pelo mesmo ID no `docker image ls`.
- **`references/promotion-sensors.md`.** O parágrafo do alvo de rollback ganha o caso do caminho que
  muda: de onde a mudança vem, como comparar o `Config.Image` em serviço com o caminho do compose
  promovido e os dois comandos. Conferido numa fixture com os passos de captura e rollback do próprio
  pipeline: `No such image` (rc 1) antes da tag, rollback no ar (rc 0) depois. Na promoção real o
  deploy saiu verde, então o rollback em si não foi exercitado lá.

## [3.4.1] — 2026-11-16

### O merge que voltou com erro se confere pela base, e a prova pelo bundle segue os chunks carregados sob demanda

**Por quê:** duas leituras erradas que a skill deixava acontecer, as duas medidas numa promoção real.

- **Gotchas, `gh pr merge`.** O Gotcha mandava confirmar um merge que "falhou" com
  `gh pr view <n> --json state,mergeCommit`. Numa resposta `502` da API, o merge já estava na base
  (o merge commit com a base e o head do PR como pais), e o `gh pr view` dizia `OPEN`, sem
  `mergeCommit`. A REST dizia `merged=false`, e o PR ficou assim 37 min, até ser fechado à mão.
  Quem seguisse a skill mergearia de novo. O sensor passa a ser a base no servidor
  (`git merge-base --is-ancestor <head> origin/<base>` e os pais da cabeça nova), que serve também
  para o caso que já estava lá, o merge que falha ao atualizar o checkout local. Esse caso fica, porque
  não há prova de que esteja obsoleto. Com o head na base, a saída é fechar o PR com um comentário que
  cite o merge commit, e não mergear de novo.
- **`references/red-runs-and-proof.md`, uma seção nova.** Numa SPA com rotas `React.lazy` ou
  `import()` dinâmico, a página fica num chunk que só outro chunk cita. Procurar o marcador da mudança
  nos chunks do `index.html` dá vazio num deploy certo: foram 5 chunks sem o marcador, e 21 depois de
  seguir os imports, com o marcador no chunk da página, no staging e na produção. A seção traz o laço que segue os nomes até
  não aparecer chunk novo, testado no bash e no zsh (rc 0 com o marcador e rc 1 sem ele). Traz também a
  escolha do marcador: um literal ou uma chave de propriedade, porque o minificador troca os nomes
  locais, e a função e o componente do conserto não apareciam em chunk nenhum.

A `description` não muda. O smoke do Codex (`docs/codex/smokes.json`) segue na 3.3.1, atrás da 3.4.0
desde antes deste retrofit: é dívida, e não regressão.

## [3.4.0] — 2026-11-09

### O salto à produção atrás de um gate de ancestralidade é fast-forward, e o agente velho se julga pelo que deixa de dar

**Por quê:** a skill dizia "Same procedure" para a produção e mandava promover por PR com merge
commit. Num repo sem proteção de branch, o agente de produção pode aceitar só sha que já está na
história da branch de staging (`compare/<staging>...<sha>` em `identical` ou `behind`, `cicd` lição
126). Nenhum método de merge de PR deixa a cabeça da produção num sha assim, então quem seguisse a
skill teria o PR recusado pelo agente, e a branch de produção ficaria `ahead` da staging (e
`diverged` assim que a staging andasse), sem fast-forward possível até alguém reescrevê-la.

- **Promoting to production** ganha a quarta diferença: procurar o gate antes de escolher o
  mecanismo e, havendo gate, conferir o `compare` e empurrar o sha da staging. O dump passa a vir
  "antes do merge ou do push".
- **Step 5** aponta a exceção, para quem para nele não promover a produção por PR.
- **Step 4 e `references/no-actions-agent.md`:** com a pasta do agente no diff, a pergunta deixa
  de ser "o host roda essa versão?" e vira "o que o agente velho deixa de dar à árvore promovida?".
  Uma mudança que só liga um comportamento de outro ambiente não pede rebuild. A mesma pergunta
  vale ao contrário: um script de deploy que passa a exigir uma entrada nova reprova num agente que
  não a fornece, mesmo sem a pasta do agente no diff. O caso medido está na reference.

Medido em 2026-11-09: a doc *About merge methods on GitHub* (o merge usa `--no-ff`, o squash faz
"a single commit", o rebase "creates new commit SHAs"); o `man git-push` do git 2.43 (`rejected`
quando "not a fast-forward and you did not force the update"); a recusa do agente, provada por
sabotagem nos testes dele. **Não medido:** o push do fast-forward contra uma produção no ar.

## [3.3.7] — 2026-11-05

### Apelidos de projeto saem do texto

Os apelidos de projeto da limpeza anterior saem do texto, também nas entradas antigas deste arquivo.
Onde a frase dependia do nome, ficou um termo genérico. As medições continuam valendo. O comportamento não muda.

## [3.3.6] — 2026-11-05

### Nomes de repositórios privados saem do texto

Nomes de repositórios privados saem do texto, também nas entradas antigas deste arquivo.
Onde a frase dependia do nome, ficou um termo genérico. As medições continuam valendo, sem identificar a origem. O comportamento não muda.

## [3.3.5] — 2026-11-04

### Dados da empresa saem do texto

Nome da empresa, repositórios privados, hosts, e-mails, chaves de ticket, IDs de instância e marca da
instalação de origem viram substitutos fixos (`Acme`, `acme.example`, `QUO-…`), também nas
entradas antigas deste arquivo. As medições continuam valendo, sem identificar a origem. O comportamento não muda.

## 2026-10-30 — A prova de um build estático copiado à mão — bump 3.3.3 → [3.3.4]

**Por quê:** na homologação de um projeto (sem CI: o deploy é copiar o `build/` para o
volume do container), os três testes do Step 7 não diziam nada. Não roda migration, o container é o
mesmo de antes (`Created` e `Image` não mudam), e o hostname já respondia 200 com o build anterior.
O que provou as duas cópias de 30/10 (17:42 e 17:51) foi o bundle: o `index.html` servido citava o
chunk do build local, e o chunk baixado por HTTPS, sem `-k`, batia byte a byte com o arquivo local
(`cmp`). No mesmo deploy, um glob em `build/static/js/main.*` pegou dois arquivos: um build antigo
versionado em `public/` vai junto em todo build.

**O quê:** `skills/staging/references/red-runs-and-proof.md` ganha a subseção "A static build copied
by hand: prove it by the bundle", com os três comandos, o nome do chunk tirado do `index.html`
(nunca de um glob) e o aviso de que o hash sozinho não diz o commit, porque o Node e o
`update-browserslist-db` mudam a saída do build. O Step 7 do `SKILL.md` ganha uma frase que aponta
para ela. O `metadata.version` do `SKILL.md`, que tinha ficado em 3.3.2 na 3.3.3 (que só mexeu na
distribuição Codex), fica alinhado em 3.3.4. O smoke Codex registrado continua o da 3.3.1.

## [3.3.3] — 2026-10-22

Distribuição individual no catálogo Codex após instalação isolada, descoberta e smoke seguro de entrada dos workflows. Conteúdo canônico compartilhado com Claude Code/Cursor. Requisitos e limites em `docs/codex/compatibility.md` na raiz do marketplace.

## 2026-10-22 — A poda que roda é a da árvore promovida; recusa por disco se repete no mesmo head — bump 3.3.1 → [3.3.2]

**Por quê:** a linha **4 — disk** afirmava, em geral, que a poda do deploy roda depois do build. Era
um fato do `deploy.sh` de um projeto, e deixou de ser no mesmo dia: o PR #125 (`5285865` na
`develop`) passou a podar também antes do build, a reter por nome a `sha-*` no ar e a de rollback, e
a recusar o build abaixo de um piso de disco (`git show 5285865:infra/staging/scripts/deploy.sh`,
`passo "disco antes do build"` antes de `passo "build das imagens"`). Para quem promove, isso muda
três coisas. Qual poda roda é a da árvore promovida, porque o agente roda o script do sha, então uma
promoção que leva o conserto se beneficia dele no mesmo deploy. A falta de disco passa a ser uma
recusa antes do build, que não mudou nada no ar e se resolve liberando disco e pedindo de novo o
mesmo head. E liberar disco com `builder prune --all` não adianta (`cicd` 2.39.0, lição 119).

**O quê:** `skills/staging/references/no-actions-agent.md`, linha **4 — disk** da tabela "What changes
in each step": ler a poda na árvore promovida, os dois ramos (só depois do build; antes também, com
a recusa e o caminho de volta pelo Step 7), e o aviso do `--all`. O `df -h /` antes do merge e a
lição 118 ficam.

**Dívida pré-existente, fora deste retrofit:** os INFO F1 (uma reference citada sem dizer quando ler)
e F4 (sem evals) da `skill-quality-audit`.

## 2026-10-22 — Com agente no host, ler o disco do host antes do merge — bump 3.3.0 → [3.3.1]

**Por quê:** na promoção da 0.4.3 de um projeto, o agente constrói as duas imagens no host
de staging, e o host estava em 97% de disco (7,1 GB livres), servindo também a produção de outro
sistema. A poda do `deploy.sh` roda no fim, depois do build, então não salva um build que não cabe.
E apagar as imagens antigas não liberou nada: as camadas seguiam no cache do BuildKit, e só o
`docker builder prune -f --filter until=168h` devolveu 3,96 GB. O Step 4 com agente olhava a pasta
do agente e as migrations, não o disco.

**O quê:** `references/no-actions-agent.md`, tabela "What changes in each step": a linha
**4 — disk** (`df -h /` e `docker system df` no host antes do merge; a poda do cache em vez do `rmi`),
com o detalhe na lição 118 da `cicd`.

## 2026-10-15 — Migration com constraint nova: sondar a base do ambiente com a expressão do próprio constraint — bump 3.2.0 → [3.3.0]

**Por quê:** a promoção da 0.4.0 de um projeto (PR #31, `develop → staging`) carregava uma
migration que troca dois `CHECK`s de uma tabela e o `CHECK` de ação da auditoria. Uma
linha da base de staging que violasse um deles abortaria o `migrate deploy`, que roda antes da
aplicação, e pararia o deploy inteiro. A skill não pedia sonda nenhuma: o Step 4 diffava os workflows
e a pasta do agente, não as migrations, e só tratava migration depois do merge (`prisma migrate
status`, Step 7) ou no dump antes de produção. O repo pedia a sonda, e o handoff a escreveu como duas
consultas à mão (estado fora de `DRAFT`/`PLANNED`; `DRAFT` com código), que **não** pegariam um
`PLANNED` sem código: o `CHECK` antigo era fail-open (dá NULL com código NULL, e `CHECK` que dá NULL
passa), e o novo o recusa. A sonda que valeu avaliou a expressão de cada `CHECK` novo, `count(*)
WHERE NOT (<expr>)`, em transação `READ ONLY`: 0 violações nos três (5 `DRAFT` sem código, 22
`PLANNED` com código), medido em 2026-10-15, antes do merge.

**O quê:**

- `SKILL.md` Step 4: um comando a mais no bloco de sensores (`git diff … -- <migrations-dir>/`) e uma
  linha na tabela de leitura: migration que acrescenta `CHECK`, `NOT NULL`, `UNIQUE` ou FK pede, antes
  do merge, a sonda da base do ambiente com a expressão do próprio constraint, toda contagem em 0.
- `references/promotion-sensors.md`: o "Read this when" ganha a migration com constraint, e uma seção
  nova traz o padrão SQL (`BEGIN READ ONLY … ROLLBACK`), por que copiar a expressão em vez de
  parafrasear, a semântica do NULL no `WHERE NOT (…)`, o equivalente para `NOT NULL`, `UNIQUE` e FK, e
  como mandar o SQL por script com heredoc de delimitador entre aspas (o `$$` de um SQL virou PID num
  `ansible -m shell` na sessão anterior desta promoção).

Dívida pré-existente que a auditoria aponta e este retrofit não toca: INFO F1 (`no-actions-agent.md`
citado sem dizer quando ler), INFO F4 (sem evals de gatilho) e INFO D1 (afirmações factuais sem
sensor/data).

## 2026-10-14 — O agente no host não muda com o merge, e o bump que já veio — bump 3.1.0 → [3.2.0]

**Por quê:** na promoção da 0.3.0 de um projeto (PR #23, `develop → staging`), o diff do
Step 4 sobre `infra/deployer/` listou o `Dockerfile` do agente de deploy: o conserto do `buildx`
(#20) ainda viajava para `staging`. Mesclar não muda nada no host — o agente não vem da árvore do
sha —, e a skill só tratava disso **depois** de um deploy vermelho, em `no-actions-agent.md`. A
conferência foi feita à mão antes do merge (`docker exec acme-staging-deployer docker buildx
version`), porque o repo documentava; a skill não pedia. No mesmo dia o repo passou a trocar a versão
quando o desenvolvimento da versão começa (`.claude/rules/devops.md` §3 de lá, commit `3362cd9`), e o
Step 2b só descrevia o bump na promoção.

**O quê:**

- `SKILL.md` Step 4: um comando a mais no bloco de sensores (`git diff … -- <agent-dir>/`) e uma
  linha na tabela de leitura: os arquivos do agente no diff não mudam o host com o merge; antes de
  mesclar, provar que o host já roda aquela versão, ou reconstruir o agente primeiro.
- `SKILL.md` Step 2b: quando o repo troca a versão no começo do desenvolvimento, `$SOURCE` já traz o
  número da release, e o passo é conferir esse número, não bumpar.
- `references/no-actions-agent.md`: linha "4 — sensors" na tabela de passos, e o caso medido de
  2026-10-14 ao lado do de 2026-10-13.

Dívida pré-existente que a auditoria aponta e este retrofit não toca: INFO F1 (`no-actions-agent.md`
citado sem dizer quando ler), INFO F4 (sem evals de gatilho) e INFO D1 (afirmações factuais sem
sensor/data).

## 2026-10-13 — Workflow desativado não é pipeline, e o deploy por agente no host — bump 3.0.0 → [3.1.0]

**Por quê:** num projeto os três workflows estão `disabled_manually` e o deploy de
staging é feito por um agente no host, que observa a branch, roda o gate no servidor e publica
status no commit. O Step 0 lia o `on:` de cada workflow sem conferir se estava ativo: montaria o
mapa "staging → cd-staging" e esperaria um run que nunca vem. E, sem workflow escutando push, a
skill mandava parar, sem o ramo que este repo usa. A pergunta do usuário que motivou o retrofit
foi "nem a /deploy:staging?": ela não cobria o caso. Medido em 2026-10-13: o 1º deploy pelo
agente reprovou no build, o conserto foi no executor e o mesmo head foi pedido de novo, sem nova
promoção; e um e2e vermelho foi o idioma da conta de teste no IdP, não a imagem.

**O quê:**

- `SKILL.md` Step 0: `gh workflow list --all` e descartar os desativados; sem workflow ativo
  escutando push, seguir o caminho de deploy que o repo documenta (e parar só se não houver
  nenhum, como antes). Step 6: com agente no host não há run, só status. Tabela de references +1.
- `references/no-actions-agent.md` nova: como reconhecer o agente, o que muda em cada passo
  (gate no merge commit, acompanhar por status, uma tentativa por pedido, só a cabeça), o
  conserto do executor que não viaja com o commit, e o caso medido.
- `references/red-runs-and-proof.md`: na triagem de e2e, ler as contas de teste no IdP antes da
  app — o idioma da conta reprova specs com a tela certa.

Dívida pré-existente que a auditoria aponta e este retrofit não toca: INFO F4 (sem evals de gatilho)
e INFO D1 (afirmações factuais sem sensor/data).

## 2026-10-06 — De comando a skill, com o detalhe medido em references — bump 2.5.1 → [3.0.0]

**O quê:** `commands/staging.md` sai e entra a skill `skills/staging/`. A invocação continua
`/deploy:staging`, e no Cursor o nome continua `deploy-staging`. O `SKILL.md` guarda o fluxo: a
introdução, os Passos 0, 1, 2, 2b, 5 e 6, a seção de produção inteira e as armadilhas, agora sob
`### Gotchas`, todos por extenso. Os Passos 0b, 3, 4 e 7 ficam resumidos, com o comando, a regra e o
momento de ler a reference. O texto completo desses quatro passos foi para `references/`, recortado
por intervalo de linhas: `runner-and-billing.md`, `local-gate.md`, `promotion-sensors.md` e
`red-runs-and-proof.md`. O Passo 4 ganhou uma tabela de leitura dos sensores (0 commits, conteúdo
só no alvo, mais de uma base de merge, backlog, workflow alterado). No `install.py`, a entrada
`deploy` passa a `source_type: "skill"`, que copia o `SKILL.md` e as references, e perde a
`cursor_description`. O teste frio da instalação mostrou que a pasta do Cursor (`deploy-staging`)
e o `name` da skill (`staging`) divergiriam, contra a spec, e a `deploy` era a única skill nessa
situação. Por isso o `_install_from_skill_dir` passa a gravar o `cursor_name` no `name` do
`SKILL.md` gerado. Nas outras skills isso não muda nada, como provado na `cicd` e nas quatro da
`skill-quality-audit`. No README, a linha da tabela de plataformas e o bloco `<details>` deixam de
descrever um comando.

**Por quê:** auditoria de 2026-10-06 pedida pelo usuário, que sugeriu a conversão. (1) A
`cursor_description` do `install.py` ainda dizia "Syncs main with develop, merges the current
feature branch into develop, and pushes", o fluxo anterior à 2.0.0, que deployava **produção**
reportando "staging". No Cursor essa frase é a superfície de gatilho, e ela contradizia o corpo.
Como skill, a description sai do próprio `SKILL.md`, e não há mais uma segunda cópia para
envelhecer. O bloco `<details>` do README repetia o mesmo texto. (2) O comando tinha 465 linhas e
24.950 chars (C1 AVISO do `audit_skill_quality.py`, medido numa cópia temporária, porque o auditor
não mede comando), e todo esse texto entrava no contexto a cada invocação.

**Prova de que nada se perdeu:** das 367 linhas não vazias do comando, 359 existem por extenso no
`SKILL.md` ou numa reference. As 8 restantes são as trocas deliberadas: a `description` (mesmo
texto, agora entre aspas), a `version`, cinco "this command" → "this skill" e `### Notes` →
`### Gotchas`. Os 8 parágrafos "Measured" continuam lá, e os blocos de código foram de 19 para 23.

**Como reverter:** `git revert` deste commit restaura o comando e a entrada `command` do
`install.py`.

## 2026-10-06 — Dupla base de merge e timeout de teste no runner que divide o host — bump 2.5.0 → [2.5.1]

**O quê:** o Step 4 ganha um parágrafo depois de "How to read the second one": `--no-merges` vazio
e `merge-tree` limpo não garantem que o GitHub aceite o merge. Um hotfix direto no branch de
produção, com merge de volta no source, pode deixar source e target com **duas** bases de merge; o
`merge-tree` resolve por base virtual e não acusa nada, e o PR de promoção sai `CONFLICTING / DIRTY`.
O sensor novo é `git merge-base --all … | wc -l`, e a saída é o mesmo merge de volta, mesmo sem nada
a reconciliar, conferindo que a árvore não mudou. O Step 7, em "Some red runs mean run it again",
ganha o timeout de teste num job de gate quando o runner self-hosted divide o host com o ambiente.

**Por quê:** promoção da 0.9.1 para produção, depois do hotfix #409 ter ido direto para `main` e
voltado à `develop` pelo #410. (1) O PR `develop → staging` saiu `CONFLICTING / DIRTY` com os dois
sensores do Step 4 limpos: a `staging` tinha a mesma árvore de um commit da `develop` e nenhum
commit próprio, e `git merge-tree` saiu com rc=0. `git merge-base --all` devolveu duas bases (o
bump da 0.9.1 e o merge da promoção anterior). Correção verificada: o merge de volta
`staging → develop` com merge commit deixou a árvore idêntica (`git diff` vazio) e a base única, e o
PR passou a `MERGEABLE`. (2) O `ci-gate-backend` do `cd-staging` caiu em duas varreduras do repo,
com 7,1 s e 6,2 s contra o timeout padrão de 5 s, num host de 4 núcleos com load ~4,5 e 43
containers; o gate local tinha passado as duas. O passo falho vinha antes do build, o ambiente
seguia na imagem anterior, e `gh run rerun --failed` passou. A mesma varredura já tinha derrubado a
1ª tentativa de um `cd-production` na véspera, o que faz dela orçamento de teste a corrigir no
projeto, e não sorte.

**Fica de fora (dívida anterior):** `commands/staging.md` segue acima de 20 mil chars (23,6 mil
antes desta versão), e a `cursor_description` do `install.py` continua descrevendo o fluxo anterior
à 2.0.0.

## 2026-10-06 — Bump antes do gate, e e2e vermelha depois do deploy não é veredito — bump 2.4.1 → [2.5.0]

**O quê:** entra o Step 2b: se o repositório exige bump de versão na promoção (script de release,
arquivo de regra, commits de release anteriores), o bump vem **antes** do gate do Step 3, porque é
ele que cria o commit promovido. O Step 7 ganha a subseção "A red e2e after the deploy is not yet a
verdict on the deploy", com três regras: falha dura é a que nenhuma tentativa passou; o conjunto
duro se compara com a última rodada na imagem anterior pelo **título** do teste, não por
`file:line`; e só o que é novo se reproduz, isolado, da máquina do operador e com `--retries=0`.

**Por quê:** promoção real da 0.9.1 (`develop → staging`). (1) A regra do repo exigia o bump antes
do PR, e a ordem do comando punha o gate antes dele, então o `local/ci` iria para um sha que não
seria promovido. Correção verificada: bump primeiro (`d4052df5`) e o status publicado nesse sha, que
o PR de promoção levou. (2) A e2e contra staging, disparada depois do deploy, saiu cancelada com 11
falhas duras. Comparadas com a rodada da imagem anterior, 8 já existiam (conta de teste com papel de
admin, rede instável do runner), e as 3 novas passaram isoladas em 4 a 6 s. A primeira comparação,
que contava todo ✘, mostrava 37 "só hoje", e a busca por `file:line` errou num spec que a própria
promoção deslocou em 24 linhas. Correção verificada: a triagem separou as três causas.

**Fica de fora (dívida anterior, para tarefa própria):** a `cursor_description` do deploy em
`install.py` ainda descreve o fluxo anterior à 2.0.0 ("Syncs main with develop … and pushes");
`commands/staging.md` já passava de 20 mil chars antes desta versão; e a linha do README parou de
registrar versões na 2.3.0.

## 2026-10-05 — Self-hosted e gate local como padrão, não como plano B — bump 2.4.0 → [2.4.1]

**O quê:** o Step 0b ganha o padrão "self-hosted, sem Actions hospedado". Um job em label hospedado
num `cd-*.yml`, ou num gate de que a promoção depende, passa a ser um achado: propor runner
self-hosted, ou deploy por script/Ansible/SSH. Nunca criar job hospedado novo. O Step 3 deixa de
apresentar o gate local como saída para "quando o CI hospedado não roda": ele é o gate oficial, e o CI
hospedado é informativo.

**Por quê:** pedido do usuário logo após a 2.4.0 ("damos preferência para self-host, sem usar
GitHub Actions"). A 2.4.0 enquadrava o gate local como plano B, o que contradizia a preferência e a
regra global do usuário sobre Actions em repositório privado.

## 2026-10-05 — Gate local sem CI hospedado e dump antes da produção — bump 2.3.0 → [2.4.0]

**O quê:** o Step 3 ganha o ramo "o CI hospedado não roda". O gate passa a ser local: espelha as
`run:` do próprio CI, registra um rc por passo, inclui a suíte de integração e publica o resultado pela
API de Statuses (`local/ci`), nunca `success` sem ter rodado. Em "Promoting to production" entra um
terceiro item: dump do banco de produção antes do merge, verificado com `pg_restore --list`, copiado
para fora do host com sha256 igual nas duas cópias e registrado no corpo do PR.

**Por quê:** numa promoção real `staging → main` (0.9.0, 132 commits, 11 migrations), os 4 jobs do
`ci.yml` do PR ficaram `queued`, sem runner, porque o repositório é privado e estava sob bloqueio de
cobrança. O Step 3 só dizia "espere o CI verde". Correção verificada: o gate local passou em 16/16 e a
integração em 279/279, os status `local/ci` e `local/integration` foram publicados no sha, e o merge veio
depois. O dump foi pedido pelo usuário no meio do fluxo. Correção verificada: `pg_dump -Fc` de 273 KB,
`pg_restore --list` com 15 tabelas, e o sha256 igual no host e na cópia externa.

## 2026-10-02 — Nada a promover não é deploy feito — bump 2.2.1 → [2.3.0]

**O quê:** o Step 4 ganha o ramo "zero commits": quando `origin/$TARGET..origin/$SOURCE` está
vazio, não se abre PR (o Step 5 não teria o que mergear); acha-se o run do `cd-*` no head atual do
alvo e vai-se direto à prova do Step 7.

**Por quê:** numa promoção real (`develop → staging`) a contagem deu `0`, porque o PR de promoção
anterior já tinha levado tudo minutos antes. O fluxo não dizia o que fazer com o zero, e o caminho
natural era um PR vazio — ou concluir "nada a fazer" sem saber se a promoção anterior subiu. Ali os
dois runs anteriores do `cd-staging` tinham falhado. Correção verificada: `origin/staging` = merge
commit do PR de promoção, run do `cd-staging` verde naquele sha, container com a imagem `sha-*`
correspondente e `Created` no mesmo instante da migration, health respondendo.

## 2026-10-01 — PR pulado pelo `paths-ignore` também chega sem gate — bump 2.2.0 → [2.2.1]

**O quê:** o Step 4 ganha um parágrafo: além do bloqueio de cobrança, um PR cujos arquivos casam
**todos** com o `paths-ignore` do CI não gera run nenhum, e "nenhum run" não é verde quando o
linter verifica esses mesmos arquivos. Antes de promover, compare `paths-ignore` com o escopo do
linter e rode o lint do repositório inteiro no `SOURCE`.

**Por quê:** numa promoção real (`develop → staging`) o deploy foi pulado porque o CI do
`cd-staging` reprovou no `prettier --check .` por causa de um único arquivo, `TODO.md`. Ele tinha
entrado por um PR que só mexia em `.md`; o `ci.yml` ignora `**/*.md` e o PR saiu sem nenhum
check, enquanto o Prettier cobre `.md`. A skill só citava o bloqueio de cobrança como origem de
conteúdo sem gate. Correção verificada no projeto: o arquivo foi para o `.prettierignore` e o CI
dos dois PRs seguintes (develop e promoção) passou nos três checks.

## 2026-09-03 — Falha transitória de registry: reexecutar, não re-promover — bump 2.1.1 → [2.2.0]

**O quê:** o Step 7 ganha a seção *"Some red runs mean run it again, not start over"*, e o Step 4
ganha como criar alvo de rollback quando o ambiente só tem tag móvel.

**Por quê:** numa promoção real o `Build & Push` falhou com `ERROR: unknown blob` ao empurrar para
o GHCR — **depois** de todas as camadas subirem (76,7 s), no fechamento do manifesto. Não havia
nada a corrigir: `gh run rerun --failed` passou verde sem uma linha de mudança. A skill só
ensinava o desfecho terminal ("say the deploy did not happen"), então o reflexo disponível era
re-promover, que gera um segundo merge commit na branch de ambiente e não conserta nada.

Três detalhes que a seção fixa, e que não são adivinháveis:

- **Qual passo falhou decide se o rerun é neutro.** Falha em build-and-push acontece antes de
  qualquer deploy; falha em smoke ou cleanup acontece *depois* de a imagem nova estar no ar, e ali
  reexecutar **redeploya**. A prova é o `docker inspect ... {{.Created}}`, não o raciocínio — foi
  assim que se confirmou que staging seguia no container antigo antes de retentar.
- **`gh run rerun --failed` reaproveita o MESMO run id.** O `gh run watch <id>` e os comandos de
  verificação continuam valendo, e o `gh run list` não mostra run novo — quem procura um id novo
  perde tempo achando que o rerun não disparou.
- **Duas falhas iguais no mesmo passo deixam de ser transitórias.** Sem esse limite, "é só
  reexecutar" vira laço.

No Step 4, a lacuna era outra: ele já mandava ter o alvo de rollback pronto, mas o pipeline
publicava só a tag móvel `:staging`, que o próprio deploy re-aponta — depois de promover não
sobra nome para a imagem anterior. A saída é marcá-la **antes** do push, e ela sobrevive ao
`docker image prune -f` do próprio deploy porque prune sem `-a` só remove imagem *dangling*.

## 2026-08-28 — Ler o `Config.Image`, e contar o backlog antes de promover — bump 2.1.0 → [2.1.1]

**O quê:** Step 7 passa a dizer como **ler** os dois campos do `docker inspect`, e o Step 4 ganha a contagem do backlog com a consequência de um CD longamente parado.

**Por quê:** o Step 7 já mandava inspecionar `{{.Created}} {{.Config.Image}}`, mas só explicava o `Created`. Medido num host real: o container servia `report-web:latest` — **sem prefixo de registry** — enquanto o compose declarava `ghcr.io/<org>/<img>:staging`. Ou seja, aquilo tinha sido buildado à mão no host e o pipeline **nunca** havia entregado ali; por semanas "container up + hostname 200" foi lido como pipeline funcionando. O campo já estava no comando; faltava a leitura. No Step 4, a mesma investigação mostrou por que contar o backlog importa: com o CD parado por seis semanas, o primeiro deploy verde carregaria 15 commits **e** trocaria a imagem feita à mão por uma de pipeline nunca executada naquele ambiente — duas novidades no mesmo instante, e nenhuma forma de separá-las se algo quebrar depois.

## [2.1.0] - 2026-08-28

### Adicionado (a promoção passa a checar se o pipeline-alvo vai RODAR, não só qual branch o dispara)

- **Step 0b — `runs-on` no commit promovido.** Numa sessão real, o `cd-staging.yml` de
  `develop` tinha o job `ci` em `ubuntu-latest` e o org estava com o Actions hospedado
  bloqueado por cobrança: o job **nunca iniciava** (assinatura: `failure` com zero steps,
  `runner_name` vazio, ~3 s, `log not found`; a mensagem só aparece nas annotations do
  check-run). Staging ficou dois meses sem deploy, servindo a imagem antiga, enquanto PRs
  eram mergeados — um deles com zero CI. A skill agora lê o `runs-on` do workflow **na versão
  do commit promovido** e diz, antes do push, se a promoção vai deployar ou só mergear. Se a
  própria promoção move os jobs para self-hosted, é esse push que revive o pipeline.
- **Step 3 — PR em conflito não tem run de `pull_request`.** O GitHub não cria a merge ref,
  então não enfileira o workflow; "esperar o verde" esperava para sempre e o último verde
  encontrado era de um commit antigo. Checar `mergeable` vem antes de procurar o run. E um run
  vermelho com zero steps é o bloqueio de cobrança, não teste falhando.
- **Step 4 — a dívida do alvo vira o seu gate.** Ao reconciliar com o alvo, o conteúdo que
  ele traz entra no CI da promoção inteira: 17 arquivos fora do prettier vindos de um PR
  mergeado sem gate derrubaram o `Lint`. Não é regressão sua, mas é sua para limpar — em
  commit separado, para o merge commit continuar reconciliação pura. Junto:
  `git merge-tree --write-tree --name-only` mede os conflitos antes de tocar o worktree.
- **Step 6 — `paths-ignore` em push.** Promoção só de docs não gera run no alvo, e isso é o
  comportamento esperado, não falha; promoção com código e sem run é o caso do Step 0b.
- **Step 7 — prova pelo dado.** Verde é a opinião do pipeline sobre si mesmo. Sem smoke step,
  provar no ambiente-alvo: `migrate status` no banco de destino, `docker inspect … Created`
  comparado ao horário do run, HTTP no hostname público. Um run verde com container
  `Up 5 days` não é deploy.

### Alterado

- Descrição espelhada (SKILL/`plugin.json`/`marketplace.json`) enxuta, 491 chars: ganha a
  frase sobre `runs-on` e o bloqueio de cobrança; o detalhe fica no corpo do comando.

## [2.0.0] - 2026-08-10

### Corrigido (CRÍTICO — a skill podia deployar produção achando que ia para staging)

- **A topologia de branches deixa de ser presumida e passa a ser descoberta.** A
  versão anterior afirmava que push em `develop` dispara o `cd-staging.yml` e
  mandava `git checkout main && git merge origin/develop --ff-only && git push
  origin main` para "sincronizar". Isso vale no repo onde a skill nasceu — que
  não tem branch `staging` —, mas num repo com a cadeia `develop → staging →
  main` os dois passos estão errados **e o segundo é destrutivo**: `cd-staging`
  escuta `staging`, e push em `main` dispara `cd-production`. Seguir a skill
  deployaria **produção** enquanto reportava "staging".
- Novo **Step 0 — Discover the topology**: lê o bloco `on:` de cada workflow,
  monta o mapa branch → pipeline e exige identificar qual branch é gatilho de
  **produção** antes de qualquer push. Aborta se o alvo de staging coincidir
  com ele.
- **A skill só empurra a branch-alvo.** O `git push origin main` embutido no
  fluxo de staging morreu. Produção virou promoção separada e explícita, com
  confirmação do usuário.
- Step 6 captura o run na **branch-alvo** — antes era `--branch develop` fixo,
  que num repo de topologia diferente monitora o pipeline errado (ou nenhum).

### Alterado

- **Pre-flight derivado do repo** em vez de hardcoded. `yarn test
  --watchAll=false` e `npx eslint src/` eram do stack de origem e viram no-op
  silencioso em npm/pnpm, monorepo ou outro escopo de lint. Agora detecta o
  gerenciador pelo lockfile e roda os scripts que existem no `package.json`.
  Dois gotchas documentados: script de raiz que não existe sai 0 e parece
  aprovação; e `tsc --noEmit` é **no-op** em tsconfig solution-style
  (`"files": []` + project references) — ali é `tsc -b --noEmit`.
- **Gate novo: CI verde no commit exato que está sendo promovido**, conferindo o
  `headSha` (run verde num commit anterior não prova nada sobre este).
- **Promoção por PR com merge commit, não squash.** Branch de ambiente é
  long-lived: o squash cria commit sem ancestralidade com a origem, e a
  promoção seguinte enxerga divergência sobre conteúdo idêntico.
- **Sensores antes de promover**: `git log --no-merges $TARGET..$SOURCE` (o que
  vai), o inverso (conteúdo exclusivo do alvo — vazio é o caso saudável, porque
  merges de promoções anteriores são filtrados) e `git diff --name-only --
  .github/workflows/`, que responde qual pipeline vai rodar quando a própria
  promoção altera os workflows.
- Step 7 pede para reportar **qual ambiente está servindo o código novo**, e
  para conferir que o smoke rodou em vez de ter sido pulado — pipeline verde
  que pulou a verificação não é deploy verificado.

### Motivação

Numa promoção real (cadeia `develop → staging → main`), seguir a
skill ao pé da letra teria empurrado `main` e disparado o deploy de produção no
host de produção, enquanto anunciava "staging". A skill foi descartada em favor
do fluxo correto e esta versão nasce daí.

A lição generalizável não é "a topologia certa é develop → staging → main" —
cravar isso reintroduz o mesmo defeito com outros nomes. É que **nome de branch
não carrega significado universal**, e a única fonte de verdade sobre o que um
push dispara é o `on.push.branches` do workflow. Por isso o passo de descoberta
vem antes de tudo, e por isso a skill nunca empurra uma branch que não provou
ser o gatilho do ambiente pedido.

---

## [1.4.0] - 2026-03-16

### Corrigido

- Pre-flight: `npx eslint .` corrigido para `npx eslint src/` (alinhado com CI)
- Pre-flight: `yarn vitest run src/test/` corrigido para `yarn test --watchAll=false` (projeto usa Jest, nao Vitest)

### Alterado

- Step 9 reescrito: agora captura o `run-id` do pipeline triggado pelo push
- Novo step 10: monitora o pipeline com `gh run watch <run-id>` ate completar
- Novo step 11: avalia resultado — se falhar, exibe `gh run view --log-failed`; se suceder, reporta com link
- A skill so considera o deploy concluido quando o pipeline terminar com sucesso

### Motivacao

A versao anterior apenas listava os runs recentes sem monitorar o resultado. O usuario precisava verificar manualmente se o pipeline passou. Agora o fluxo e end-to-end.

---

## [1.3.0] - 2026-03-13

### Alterado

- Plugin renomeado de `deploy-staging` para `deploy` (namespace fix)
- Command file renomeado de `deploy-staging.md` para `staging.md`
- Invocação muda de `/deploy-staging:deploy-staging` para `/deploy:staging`
- Preparado para futuros subcomandos (e.g. `/deploy:production`)

---

## [1.2.0] - 2026-03-13

### Adicionado

- Detecção automática de cenário: branch atual `develop` vs feature branch
- Fluxo simplificado quando já em `develop`: sincroniza main com `origin/develop` (ff-only), pusha commits locais e pula direto para verificação de pipeline
- Steps 6-8 preservados como fluxo completo para feature branches

### Motivação

Quando o usuário já está em `develop`, os passos de merge de feature branch são desnecessários. O fluxo simplificado evita checkouts e merges redundantes.

---

## [1.1.0] - 2026-03-13

### Adicionado

- Passo pre-flight: `eslint --max-warnings 0`, `tsc --noEmit`, `vitest run` antes do push
- Aborta o fluxo se qualquer verificação local falhar, evitando falhas no pipeline remoto

### Motivação

Deploy `23060872731` falhou por warning ESLint (`react-refresh/only-export-components`) que teria sido pego localmente.

---

## [1.0.0] - 2026-03-13

### Adicionado

- Workflow completo: verificar working tree → fetch → sincronizar main com develop → merge feature → push develop → verificar pipeline
- Sincronização automática de `main` com `origin/develop` via fast-forward
- Verificação de pipeline via `gh run list`
- Notas sobre CD staging (GHCR `:staging`, self-hosted runner)
