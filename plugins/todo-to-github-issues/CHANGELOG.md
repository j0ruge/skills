# Changelog — todo-to-github-issues

Changelog **versionado** do plugin. O registro por sessão da skill fica em
`skills/todo-to-github-issues/CHANGELOG.md`.

## [2.9.10] — 2026-12-21

### Recuperar os permalinks depois de um push em clone de uma só branch

O plano consulta as refs remotas **locais** para decidir se liga o corpo ao sha. Num clone com
`--single-branch`, a branch pode estar publicada e o plano avisar `HEAD is not on any remote branch`,
que se lê como falta de push. `references/identidade.md` mostra como confirmar a branch no servidor,
buscar a ref e conferir o permalink no mesmo `HEAD`, e o `SKILL.md` aponta para lá pelo aviso. O caso
foi reproduzido com um remoto local. A mudança é só de texto, e o smoke do Codex segue na 2.9.8.

## [2.9.9] — 2026-11-22

### O `--fix` não quebra mais a linha `RECURRED`

A regra 6 do sensor do kit mede a linha `RECURRED <n>: …` **fora** do teto e da largura, e exige que
ela seja a última do item, numa linha só. O `wrap_long_lines` (`todo_format.py`) quebrava toda linha
acima do `WIDTH_CAP`, essa inclusive: o `--fix --write` terminava com `the kit's sensor now says
(rc 1): 2 shape violation(s)` (`RECURRED is the last line of the item`) e a linha era reunida à mão.
Medido duas vezes nos chores de pós-merge do próprio kit (2026-11-21 e 2026-11-22). Agora o
`kit.recurred_token` lê o `RECURRED_TOKEN` que o sensor publica para este espelho (coluna 0, entre
aspas duplas), como o `kit.width_cap` já lia a largura, e a linha que ele abre fica inteira. O kit
sem o token (anterior à regra 6) não ganha isenção. Oito asserções novas em `test_todo_format.py`
(51 ok, eram 43), vermelhas antes do conserto; o `--fix --write` sobre o `TODO.md` do kit em
`cef90b1` passou de 2 violações a `71 finding(s)`, rc 0. O smoke do Codex segue na 2.9.8, não refeito:
a mudança é só do `--fix`, e o caminho de instalação e leitura que o smoke mede não mudou.

## [2.9.8] — 2026-11-15

### O `TEST_CMD` verde não libera o plano

O `TEST_CMD` de um repo sdd roda o sensor do kit com `--baseline origin/<padrão>`, que reprova só a
violação nova: uma âncora que outro commit deslocou conta como herdada (`ok … (3 inherited)`). O plano
roda o mesmo sensor sem baseline (`sensor_gate`, em `todo_issues.py`) e recusa o arquivo inteiro (rc 4,
`the kit's sensor refuses TODO.md (rc 1)`, com `nearest … is at line N`). Numa sessão de um projeto,
três itens antigos travaram as oito issues novas da revisão. O `SKILL.md` ganha o caso em *Erros comuns*:
reancorar na linha atual do símbolo num commit próprio, com push, e rodar o plano de novo. O script não
muda. O smoke do Codex segue na 2.8.0, dívida anterior a esta versão.

## [2.9.7] — 2026-11-11

### O nome do arquivo do `--dump`

O `--dump DIR` grava cada corpo em `L<linha>-<todo-key>.md`, com a linha do item no arquivo em 4
dígitos (`todo_issues.py`, `f"L{it.start:04d}-{it.key}.md"`), e o `SKILL.md` não dizia isso. Numa
sessão de um projeto, conferir um `UPDATE (text)` pelo dump começou pelo número do item: a busca
voltou vazia e o `sed` caiu na pasta. O `SKILL.md` diz agora, na linha das opções, que o nome vem
da linha `L<N>` do plano. O script não muda. O smoke do Codex segue na 2.8.0, dívida anterior a
esta versão.

## [2.9.6] — 2026-11-10

### A órfã sem `RESOLVED by` ganha um roteiro para fechar à mão

A linha `ORPHAN … no RESOLVED by — close by hand` diz em que commit o item saiu, e não para onde ele
foi. Numa rodada de um projeto, quatro órfãs tinham quatro destinos: a seção decidida, um título novo
com o texto reescrito abaixo dos 85% do `RENAME?`, uma divisão em duas partes e um conserto feito 27
dias antes da remoção. A `references/fechar-orfa-a-mao.md` diz como descobrir cada destino e qual
motivo dar ao fechar. O `SKILL.md` a cita na linha `ORPHAN` e em *Erros comuns*. O script não muda.
A ideia de o plano marcar o sucessor pelo commit da remoção ficou de fora: o mesmo commit tirou um
item e acrescentou outro sem relação com ele. O smoke do Codex segue na 2.8.0, dívida anterior a
esta versão.

## [2.9.5] — 2026-11-08

### O rc 1 do `--audit`/`--fix` é "há o que corrigir", não falha

`--audit` e `--fix` sem `--write` saem com rc 1 quando há o diff AUTO ou um MANUAL, e rc 0 com o
arquivo limpo; com `--write`, rc 1 é MANUAL pendente (`todo_format.py`, fim de `run`). Nada disso
estava escrito. O `SKILL.md` diz agora como separar esse rc 1 da falha, que também sai com 1: o
relatório traz a linha `summary`, e a falha não. A seção *Identidade* foi para
`references/identidade.md`, sem mudar uma palavra, para abrir espaço: o `SKILL.md` estava a 36 chars
do teto do C1. O comportamento não muda.

## [2.9.4] — 2026-11-06

### O plano sem permalink lê o deslocamento de linha como `(anchor)`

Com o `TODO.md` sujo ou o `HEAD` fora de qualquer branch remota, o plano escreve a âncora sem link, e o
`update_kind` lia a diferença dos colchetes como texto: todo `UPDATE` só de âncora saía `(text)`. Agora um
trecho de código conta igual com ou sem link (dois testes novos). O `SKILL.md` diz também que a órfã só
mostra o commit da remoção depois do commit; sem ele, sai `removal not found`.

## [2.9.3] — 2026-11-05

### Apelidos de projeto saem do texto

Os apelidos de projeto da limpeza anterior saem do texto, também nas entradas antigas deste arquivo.
Onde a frase dependia do nome, ficou um termo genérico. As medições continuam valendo. O comportamento não muda.

## [2.9.2] — 2026-11-05

### Nomes de repositórios privados saem do texto

Nomes de repositórios privados saem do texto, também nas entradas antigas deste arquivo.
Onde a frase dependia do nome, ficou um termo genérico. As medições continuam valendo, sem identificar a origem. O comportamento não muda.

## [2.9.1] — 2026-11-04

### Dados da empresa saem do texto

Nome da empresa, repositórios privados, hosts, e-mails, chaves de ticket, IDs de instância e marca da
instalação de origem viram substitutos fixos (`Acme`, `acme.example`, `QUO-…`), também nas
entradas antigas deste arquivo. As medições continuam valendo, sem identificar a origem. O comportamento não muda.

## [2.9.0] — 2026-11-02

Minor: o `--refs` revisita os links já espelhados, e a medida sai do título.

### Added

- **`--refs` no plano.** O `REF?` passa a valer para todos os corpos, inclusive `UPDATE (anchor)` e
  OK. Sem a flag, o plano não muda. Um `#N` errado que já foi espelhado ficava fora do plano para
  sempre: no `TODO.md` do `sdd_agents`, o `#29` de um `UPDATE (anchor)` ligava ao PR #29 do kit, e
  só apareceu quando um plano rodado de uma branch o transformou em `text`.
  - A escolha de quais itens entram virou `ref_items`, com teste dos dois modos. Cada um de dois
    mutantes reprova a sua checagem.

### Changed

- **`SKILL.md`, *Identidade*: número que muda vai no corpo, não no título.** A chave é o título,
  então uma medida no título gera `ORPHAN` + `CREATE` a cada nova medição. Num projeto, a #39
  ("O docs/monitor.md tem 501 linhas…", que depois foi a 520 e a 547) teve a chave trocada à mão três
  vezes, em três sessões.

## [2.8.3] — 2026-10-26

Patch: o `#N` solto se pega na branch do PR, antes do merge.

### Added

- **`SKILL.md`, *Erro comum* "Deixar um `#N` solto no item".** Rode o plano (sem `--apply`) na
  branch do PR, antes do merge. O `REF?` só sai para os corpos que a rodada escreve (`CREATE` e
  `UPDATE (text)`), e na branch do PR são justamente os itens que o PR acrescenta ou muda. O conserto
  vai no mesmo PR. Depois do merge, ele pede outro PR: os 3 `#N` soltos do PR #114
  pediram o PR #115.

## [2.8.2] — 2026-10-25

Patch: a órfã sem `RESOLVED by` que foi consertada fecha como `completed`, e não como `not planned`.

### Fixed

- **`SKILL.md`, linha `ORPHAN`.** O caso `no RESOLVED by` mandava fechar tudo como `not planned`,
  inclusive o item "consertado sem o marcador", que é o jeito de a missão do kit sdd apagar o item.
  Agora a linha separa os dois: consertado fecha com `--reason completed` e o commit e o PR; decidido,
  refutado ou adiado fecha com `not planned` e o destino. A seção *Erros comuns* já dizia isso.
- **`scripts/todo_issues.py`.** A dica que o `--close-orphans` imprime ao pular essa órfã mostra os
  dois casos. Só a mensagem muda.

### Added

- **Conferir o motivo do fechamento:** `gh api repos/<dono>/<repo>/issues/N --jq .state_reason`. O
  `gh issue view --json stateReason` não existe no gh 2.45.
- **Espelhar de um worktree destacado** no `origin/<padrão>` quando o checkout da branch padrão está
  ocupado ou atrás do remoto.

## [2.8.1] — 2026-10-22

Distribuição individual no catálogo Codex após instalação isolada, descoberta e smoke seguro de entrada dos workflows. Conteúdo canônico compartilhado com Claude Code/Cursor. Requisitos e limites em `docs/codex/compatibility.md` na raiz do marketplace.

## [2.8.0] — 2026-10-20

Minor: o plano ganha a linha `REF?`, porque um `#N` solto no item vira, na issue, link para o `#N`
deste repo.

### Added

- **Linha `REF?` no plano.** Para cada corpo que a rodada escreve (`CREATE` e `UPDATE (text)`), o
  plano lista os `#N` soltos e o que o GitHub vai ligar a cada um: issue, PR ou "nenhum #N neste
  repo". O título sai da lista de issues que o plano já carrega; só o que falta custa um
  `gh api repos/{repo}/issues/{n}`, que também responde por PR. O espelho continua literal: o script
  não reescreve nenhum `#N`, e o conserto é na fonte (`dono/repo#N` ou "item N").
  - `scripts/todo_issues.py`: `bare_refs`, `ref_target`, `ref_lines` e `_fetch_number`. Ficam de fora
    os `#N` em crase ou em bloco de código, e os colados a letra ou a `&` (`dono/repo#N`, `repo#N`,
    `&#N;`). Um `#N` seguido de letra, como `arquivo#L12`, também não conta. O 404 do `gh` lê como
    "nenhum #N", e qualquer outra falha aparece na linha, sem derrubar o plano.
  - `scripts/test_todo_issues.py`: 10 casos sem rede, com as formas medidas. As 12 sabotagens das
    regras novas ficaram vermelhas, cada uma no teste da sua regra.
- **`references/modo-relatorio.md`.** A seção *Relatório de achados* saiu do `SKILL.md` palavra por
  palavra (`cmp` igual), com uma nota sobre o `$S`. No lugar ficou um roteador que diz quando ler.

### Why

- Em 2026-10-20, a issue #34 de um projeto (espelho do item 19) trazia "Liga com o #1". O #1 era o
  item 1 do arquivo, mas o HTML renderizado tinha `href=".../pull/1"`, um PR sem relação. O plano
  mostrou `CREATE` sem aviso. Medidos os `#N` soltos das seções abertas desse projeto e do kit
  sdd, 4 de 8 apontavam para outro lugar (um item, PRs de outros repos) e 4 estavam certos. Por isso
  o plano avisa, e não reescreve.
- O `REF?` sai só para `CREATE` e `UPDATE (text)`: um `UPDATE (anchor)` leva o texto já espelhado, e
  repetir as mesmas linhas a cada plano viraria ruído.
- O `SKILL.md` estava em 19.960 caracteres, a 40 do AVISO do C1. A linha nova só coube com a seção
  do modo relatório movida para uma reference (Estratégia A da `skill-refactoring`), e o arquivo
  ficou com 19.188.

## [2.7.0] — 2026-10-19

Minor: três lições da migração e do espelho do `TODO.md` de um projeto (PR #9 de lá).

### Added

- **`references/migrar-a-mao.md`.** Esta reference cobre o arquivo em que cada `##` é um achado
  (`## 1. Título`). Nesse caso, o `--audit` dá `no open marker … (candidates: none)`, e o
  `--open-heading` não serve. O passo a passo:
  - um rascunho não rastreado dentro do repo, medido pelo `check-todo.sh --check`/`--anchors` do
    kit;
  - o plano com `--file`;
  - só então o humano aprova a troca do `TODO.md`.

  A reference também traz a numeração antiga que o repo cita. É roteada da linha "nenhum/mais de
  um `##` candidato" da tabela MANUAL.

### Changed

- **Espelhar da branch padrão vale também para um `HEAD` contido nela e sem diff para ela.** Numa
  sessão isolada numa worktree, a cópia principal do repo não pode ser usada. Depois do merge, o
  `HEAD` do PR serve. Isso foi medido em 2026-10-19:
  - `git merge-base --is-ancestor HEAD origin/main` deu rc 0;
  - `git diff --stat HEAD origin/main` saiu vazio;
  - o plano saiu com `permalinks at ffb2c0f`;
  - foram criadas 6 issues (#10–#15), e o plano seguinte deu `create=0 update=0`.

### Removed

- Do `SKILL.md` saiu a frase "Mexeu no script? `python3 scripts/test_todo_format.py` (sem rede;
  precisa do kit e do git)." Ela repetia a linha do `test_todo_format.py` na tabela *Scripts
  disponíveis*, e a remoção abre espaço para os ponteiros acima. Com ela, o `SKILL.md` fica abaixo
  dos 20 mil chars do C1.

## [2.6.2] — 2026-10-16

Patch: a dívida que a auditoria da `skill-quality-audit` (0.7.1) apontava. Reparo autorizado pelo
humano.

### Added

- **`assets/trigger-evals.json`** (F4). Eval set de gatilho no formato do `skill-creator`: 10
  pedidos que devem disparar a skill e 9 quase-acertos que não devem. Os quase-acertos são issue
  avulsa, Jira, TODO no código, release notes, comentários de PR, migração do GitLab, GitHub
  Project, checklist e issue velha. O `SKILL.md` o roteia ao lado do teste offline.

### Fixed

- **Os 22 trechos factuais do D1 têm veredito.** Cinco textos mudaram:
  - `TITLE_MAX` (`todo_format.py`) no lugar do `150` solto;
  - "teto de linhas" do sensor do kit no lugar de "8 linhas";
  - `WIDTH_CAP` de 120 datado em 2026-10-16;
  - o 422 da vírgula em label com a medida de 2026-09-24, que está em `_label_safe`;
  - o atraso do índice de busca do GitHub marcado como não medido, porque nenhum arquivo do repo
    registra essa medição.

  O `364` da `references/conferir-o-fix.md` ganhou a origem (2026-10-16).
  Os demais têm sensor no código ou no CHANGELOG, ou são instrução, e a tabela está no CHANGELOG
  da skill.
- O `scripts/__pycache__` local, ignorado pelo git (B6), foi para a lixeira.

## [2.6.1] — 2026-10-16

Patch: a documentação do canário diz o que o `--limit` limita.

### Fixed

- **O canário `--apply --limit 1` não toca uma issue só.** O `--limit` corta só `plan.create`. Todo
  `UPDATE` do plano é aplicado já no canário, e com `--close-orphans` os fechamentos também. No
  espelho do kit sdd de 2026-10-16, o mesmo `--limit 1` deu `created …/277` e `updated #271`. O passo
  2 do `SKILL.md` ("canário: uma issue") e a docstring de `todo_issues.py`, que é a descrição do
  `--help`, agora dizem "1 criação (os UPDATE saem todos)". O bullet "Passar `--link` no canário" foi
  fundido num só, "Contar com o canário para uma issue só", que manda ler cada `UPDATE (text)` antes
  do canário e mantém o caso do `--link` do modo relatório. Sem mudança de comportamento. Fazer o
  `--limit` limitar também os `UPDATE` fica como sugestão para uma versão própria.

## [2.6.0] — 2026-10-16

Minor: o `--fix` passa a apagar o item **aberto** já resolvido, e uma reference nova diz o que
conferir antes de commitar uma migração de formato.

### Added

- **`--fix` apaga o `- [ ] … RESOLVED by <hash>` cujo commit já está na branch padrão**, com a
  mesma prova do `- [x]` (`git merge-base --is-ancestor` de cada hash declarado; hash não mergeado
  ou desconhecido não é tocado). O ciclo de vida do kit mantém esse item só até o merge, e nada o
  tirava depois: o sensor o aceita, o `--audit` dá `clean` e o plano o lê `SKIP` para sempre. Na
  migração do `TODO.md` de um projeto (2026-10-16), 10 itens assim só saíram porque
  subagentes leram o arquivo item a item, e 3 ficaram mesmo assim (`ae5051e`, `84f0d9c` duas vezes,
  todos ancestrais de `origin/develop`); a 2.6.0 os acha sozinha. Sem efeito nos `TODO.md` do kit
  sdd e de um projeto (`--fix` em seco: `auto=0`). Regra `resolved_open` em `todo_format.py`;
  quatro casos novos em `test_todo_format.py`, os dois de apagar vistos vermelhos antes.
- **`references/conferir-o-fix.md`**, roteada do `SKILL.md` para antes do commit de um `--write`:
  provar palavra a palavra que a quebra de linha não mudou o texto (com o marcador ancorado na
  linha inteira, porque o preâmbulo novo o cita e o recorte solto acusou 364 diferenças onde havia
  0); achar o plano condicional de um item que sai (o `a7755bc` dizia "se a Direção recusar,
  `git revert`", e só sobreviveu porque também estava no roadmap); e o sensor do repositório que
  lia `## Open`/`## Resolved` e ficou verde com uma caixa aberta plantada na seção decidida.

### Changed

- `ticked()` usa os auxiliares novos `declared()` e `delete_item()`, sem mudar de comportamento:
  os 39 casos anteriores de `test_todo_format.py` e os 90 de `test_todo_issues.py` seguem verdes.

## [2.5.2] — 2026-10-15

Patch: a linha `MANUAL` da âncora quebrada manda conferir se o achado ainda vale antes de reancorar.

### Changed

- **Âncora que perdeu o alvo às vezes é achado já consertado.** A célula dizia só "reancorar no
  código atual". Num projeto (2026-10-15), o sensor recusou o plano com 8 âncoras
  fora da ADR 0015 §2, e a do item "`tsc --noEmit` como step do CI" (`.github/workflows/ci.yml`) não
  tinha alvo porque o job `typecheck` já existia (`0a369c9`, PR #56). Reancorado, o primeiro
  `--apply` abriria uma issue para um achado fechado: o `SKIP` só pega quem traz `RESOLVED by`. O
  item saiu citando o commit, e o espelho fechou em `create=0 update=0 ok=17`.

## [2.5.1] — 2026-10-15

Patch: o símbolo designado da âncora volta para a linha **Âncora:** do corpo da issue.

### Fixed

- **O símbolo que a âncora designa abria o parágrafo seguinte, solto.** Desde a ADR 0015 §2 do kit
  sdd, todo item ancorado escreve `` `arq:N` (`símbolo`) ``. O `render_body` tirava do texto só o
  token `` `arq:N` ``, então a issue lia `**Âncora:** [`bin/sdd:6340`](…)`, uma linha em branco e
  `(`preflight-test`) — a forma só é medida…` (kit #255 e #249, vistas em 2026-10-15). Medido em
  2026-10-15: 6 de 6 itens do `TODO.md` do kit e 125 de 186 de um projeto carregam o símbolo.
- **`SLOT_RE`**: lê o slot pela regra do `check-todo.sh` do kit (`(`, um trecho entre crases, `)`
  logo depois). O slot vai para a linha da âncora, e o `—` depois dele sai, como já saía depois do
  token. Um slot que não fecha continua no texto, porque o kit também não o lê como slot.
- **`update_kind` lê o corpo antigo como o de hoje** (`LEGACY_SLOT_RE`). Sem isso, medido no
  protótipo, a issue publicada pela 2.5.0 cujo item só deslocou a linha da âncora voltava
  `UPDATE (text)` em vez de `UPDATE (anchor)`: num projeto, onde um PR desloca dezenas de
  âncoras, cada uma viraria um falso positivo para conferir à mão.
- Testes sem rede: 5 casos novos (o símbolo na linha da âncora, o slot que não fecha, o corpo da
  2.5.0 com a linha deslocada e com uma palavra trocada, e o item ancorado com símbolo de que os
  outros dependem). Cada regra nova foi sabotada uma a uma (5 casos), e todas reprovaram algum teste.

### Mantido

- O `todo-hash` sai do título, da seção e do texto, nunca do corpo renderizado: o conserto não
  marca nenhuma issue como `UPDATE`. As issues já publicadas ganham o layout novo no próximo
  `UPDATE` do item delas; nada é reescrito em massa.

## [2.5.0] — 2026-10-13

Minor: uma linha nova no plano, `PENDING`, e o `--close-orphans` passa a decidir só pelo veredito.

### Added

- **A issue viva num PR aberto lia como órfã, e a tabela mandava fechá-la.** No kit sdd, a #249 nasceu
  de um `--apply` na branch do PR #248, 45 s depois de o PR abrir, com o permalink no sha da branch
  (`17ce3b7`). A partir do `main`, e de qualquer outra branch, a remoção do item não está no
  histórico: o plano dizia `ORPHAN · removal not found · last text unknown`, e a linha `ORPHAN` da
  tabela só oferecia `completed` ou `not planned` para um achado que segue aberto no PR.
- **`pending_in_prs`**: para a órfã sem remoção achada, um `gh pr list` e o arquivo na cabeça de cada
  PR aberto, pelo git quando o commit está no clone ou pela API de conteúdo (raw) quando não está.
  Medido em 2026-10-13 no kit: 0,41 s para listar 4 PRs, ~0 s por cabeça local, 0,31 s por cabeça
  lida pela API, byte a byte igual ao `git show`. Ao vivo, a #249 sai como
  `PENDING #249  item in open PR #248 (…)` a partir do `main` do kit e de um clone `--single-branch`
  (a cabeça fora do clone, lida pela API), com o resumo em `orphans=0 … pending=1`.
- **`orphan_verdict`**: a escolha do verbo de cada órfã saiu do `main()` para uma função pura, e o
  `--close-orphans` fecha só quando ela diz `CLOSE`. `PENDING` é sempre `SKIP`.
- Testes sem rede: o PR e o leitor da API são injetados (cabeça local num repo git temporário, cabeça
  fora do clone, cabeça ilegível), mais o veredito. Cada linha nova foi sabotada uma a uma (9 casos), e
  todas reprovaram algum teste.

### Limite declarado

- **PR de fork** (`isCrossRepository`): ler a cabeça de outro repositório pela API do repositório-base
  não foi medido. Se a leitura falha, a issue segue `ORPHAN`, como antes. Se o `gh pr list` falhar,
  o plano avisa e também segue como antes.

### Mantido

- A regra "espelhe da branch padrão" fica. O `PENDING` só impede que o plano engane quem já criou a
  issue da branch de um PR; ele não transforma esse caminho em recomendação.

## [2.4.1] — 2026-10-09

Patch: só texto, uma linha nova em *Erros comuns*.

- **Órfãs com o espelho bloqueado pelo formato.** Num projeto, o `TODO.md` é anterior à regra da
  âncora com símbolo (ADR 0015 §2 do kit): `--audit` deu `manual=206`, o plano recusa (rc 4) até a
  migração, e 8 issues cujo item já tinha saído do arquivo seguiam abertas desde 2026-09-24. A linha
  manda fechá-las à mão, achando a remoção por `git log -S`, sem esperar a migração; e manda não fechar
  à mão a issue cujo item ainda está no arquivo (o próximo plano a leria `CLOSED`).

## [2.4.0] — 2026-10-09

Minor: uma opção nova, `--allow-empty`.

### Added

- **Um backlog esvaziado de propósito não tinha como fechar as últimas issues.** O `TODO.md` do kit
  sdd chegou a 0 itens abertos (marcador presente, o sensor do kit aceitando e contando 0), e o
  script respondeu `FAIL 0 items parsed … refusing to plan against an empty file`, com rc 2, antes
  do plano. O `--close-orphans` nunca chegava às 4 últimas issues (#236, #238, #239, #240), que
  foram fechadas à mão.
- **A recusa fica, e a saída é explícita.** Ela só dispara depois do `sensor_gate`, que já barra a
  falta de marcador (rc 4) e a divergência de contagem (rc 5); um marcador sob um `##` vazio com os
  itens em outra seção também é recusado pelo sensor (`a finding under an H2 the skeleton does not
  have`). O que sobra é um parser que perca todo item junto com o sensor, e o custo seria ler o
  espelho inteiro como órfão. Por isso a decisão é do humano: `empty_gate` recusa sem a flag e
  nomeia a saída; com `--allow-empty`, o plano lê toda issue espelhada do arquivo como `ORPHAN`, e o
  `--close-orphans` segue fechando só a que traz `fixed by`.
- Cinco casos novos no `test_todo_issues.py`, incluindo a chamada da guarda no `main()`, que nenhum
  caso sem rede executava (apagá-la deixava tudo verde). Com o `TODO.md` de um projeto: 78 de 78.

## [2.3.3] — 2026-10-07

Patch: documentação e a mensagem de um caso de teste. O script não muda.

### Fixed

- **O `test_todo_issues.py` reprovava um `TODO.md` real com menos de 5 itens sem dizer por quê.** O
  `SKILL.md` pedia só "um `TODO.md` de um repo real, já no esqueleto"; o do kit sdd caiu para 4 itens
  num chore pós-merge, e o teste deu `FAIL parsed 4 items (>= 5)` sem nenhuma mudança no script. O
  piso é legítimo e fica: o caso `4 deleted -> 4 orphans` usa `items[:-4]`, e com 4 itens ele passa
  sem nada mantido, sem medir nada. O `SKILL.md` diz agora o mínimo, e a mensagem do caso diz o
  motivo e o que fazer.

## [2.3.2] — 2026-10-07

Patch: documentação e fixtures de teste. O script não muda.

### Fixed

- **A regra de âncora era a de antes da ADR 0015 §2 do kit sdd.** A linha `MANUAL` do `SKILL.md`
  dizia que bastava *qualquer* símbolo entre crases do item perto da linha (ADR 0011). Desde o lote 4
  do kit (2026-10-05, `69eeb4f`) a âncora designa o símbolo entre parênteses logo depois dela,
  `` `arq:N` (`símbolo`) ``, fechado pelo `)`, e só ele é medido. Os fixtures do
  `test_todo_format.py` repetiam a forma antiga, e o sensor do kit os recusava com
  `designates no symbol`: 5 casos vermelhos, que passam a verdes só com o símbolo entre parênteses.

### Added

- Dois itens em *Erros comuns*: espelhar a partir de uma branch de trabalho (o `--apply` leva o
  texto da branch a toda issue que difere da padrão), com a receita para mudar uma issue só antes do
  merge; e o corpo editado à mão sem o link da âncora, que nunca mais é `UPDATE (anchor)`.

### Dívida registrada (não consertada aqui)

- Com `RESOLVED by A e B`, o `--close-orphans` cita só o primeiro hash: a #227 do kit sdd fechou como
  `fixed by 0f5ad85`, e o `92f7d5c` sumiu do comentário. Pede tarefa própria, com teste.

## [2.3.1] — 2026-10-04

Patch: o contrato do `--close-orphans` não muda (fecha só a órfã cujo último texto trazia
`RESOLVED by`); a busca da remoção deixa de perder commits, e a órfã sem remoção achada deixa de
ser empurrada para `not planned`.

### Fixed

- **A remoção é achada pela chave quando o título não acha.** O `last_text()` procurava candidatos só
  pelo `git log -S` dos 40 primeiros caracteres do título, e esse filtro é cego duas vezes: o parser
  normaliza espaços repetidos (`re.sub(r"\s+", " ")`), então um título com `` `^  ok    ` `` nunca
  aparece no arquivo como a issue o escreve; e o commit que apaga o item e cita o título na seção
  decidida não muda a contagem. Agora, quando nenhum candidato do `-S` serve, o script percorre todo
  commit que tocou o arquivo, do mais novo ao mais antigo, com o mesmo teste da chave (o pai tem o
  item, o commit não tem). Cada leitura do arquivo fica em cache durante a execução: 3 ms por versão,
  ~1,2 s para os 352 commits do `TODO.md` do kit, medido em 2026-10-04.
- **`removal not found` deixa de virar "not planned".** O plano dizia `no RESOLVED by — close by hand`
  também quando não achava a remoção, e o `--close-orphans` sugeria `--reason "not planned"`. Agora a
  linha diz `last text unknown — read it before closing`, e o `SKIP` manda ler o último texto antes de
  escolher o motivo.

Medido no re-sync do kit em 2026-10-04: a #113 (consertada, `RESOLVED by 0521972`) saiu como
`removal not found` e só não foi fechada como `not planned` porque o operador sabia do conserto; as
#143, #154 e #158 (decididas, movidas para a seção decidida com o mesmo título) também saíram sem
commit. Com a 2.3.1, as quatro saem com a remoção certa (`8a45e71 · fixed by 0521972`, `8577df6`,
`db2eee1`, `db2eee1`), e as que o `-S` já achava respondem igual (#216, #63). Testes: 71 → 73 `ok`;
o teste `q3` mantém "o commit que só citou o título nunca é a remoção" e passa a esperar a remoção
verdadeira em vez de `None`. Sabotado numa cópia: sem o percurso, os dois testes novos ficam
vermelhos; sem a 2ª metade do teste da chave, o `q3` fica vermelho.

## [2.3.0] — 2026-10-02

Minor porque a saída do plano e o comportamento do `--close-orphans` mudam.

### Changed

- **A órfã é julgada pelo ÚLTIMO texto do item, lido no commit que o removeu.** `last_text()` acha
  esse commit pelo `git log -S` do título, lê o `TODO.md` do pai com o mesmo `parse()` e casa o item
  pela `todo-key` da issue (nunca pelo título: dois títulos com os mesmos 40 caracteres se
  confundiriam). O commit só vale como remoção se o pai tem o item **e** ele mesmo não tem; na dúvida
  responde `None`, nunca um commit errado. Custo medido: ~0,1 s por órfã no histórico do kit.
- **`ORPHAN` diz onde e por quê:** `left the file in 156ebf9 · fixed by 813f808`, ou
  `no RESOLVED by — close by hand`, ou `removal not found in history`; o resumo ganha
  `orphans=N (fixed M)`.
- **`--close-orphans` fecha só a órfã consertada**, como `completed`, com comentário que cita o
  conserto e a remoção. A que saiu sem `RESOLVED by` (decidida, refutada, adiada) é pulada com
  `SKIP` e o comando para fechá-la à mão como `not planned`. Antes ele fechava **todas** como
  concluídas, com "O item saiu de `TODO.md` em `<HEAD>`" — um sha onde o item já não existe, sem
  conserto nenhum citado.

Medido em 13 issues de resposta conhecida do kit: as 8 órfãs do PR #197 (remoção `156ebf9`, cada
conserto certo), as 4 que saíram por decisão na varredura D15 (`7ee1c3e`, nenhum `RESOLVED by`) e a
#62 (`121a696`, removida em `3c01b88`): **13/13**. Testes sem rede: cinco mundos num repo git
temporário, e cada regra nova sabotada numa cópia ficou vermelha (sem a 2ª metade da remoção,
`RESOLVED_RE` sem grupo, `HEAD` no lugar da remoção, título no lugar da chave).

## [2.2.0] — 2026-10-01

Minor porque a saída do plano muda: cada `UPDATE` vem marcado e o resumo ganha a contagem.

### Added

- **`UPDATE (anchor)` × `UPDATE (text)` no plano, e `update=N (anchor M)` no resumo.** A skill
  mandava provar à mão que um `UPDATE` em massa era só número de linha ("`--dump` contra o corpo
  vivo, dígitos normalizados"). Medido num espelho recém-sincronizado (`update=0`), essa receita
  acusava diferença em **86 de 86** issues cruas, 59 sem a linha `# título` do dump, 59 com o sha do
  permalink normalizado e **16** ainda com dígitos normalizados (issues antigas sem `todo-src`). Cada
  camada só aparece por tentativa. Agora `update_kind()` compara o corpo vivo com o novo sem destino
  de link e sem marcadores, e normaliza só o número depois de `:` dentro de crases. Um número solto
  (`90 → 85`), o título e a seção continuam sendo `text`. Medido em duas versões antigas do `TODO.md`
  do kit contra as issues vivas: 25 de 25 e 23 de 24 `anchor`; o único `text` é o #156, que de fato
  ganhou uma frase.

### Changed

- **`ORPHAN`: o item que saiu por decisão se fecha à mão, como `not planned`.** O `--close-orphans`
  fecha como concluída, com o comentário fixo "achado fechado". Na varredura D15 do kit
  (`7ee1c3e`), quatro itens saíram por decisão (cabeçalho de sensor, refutação, YAGNI) e teriam ficado
  registrados como consertados. A linha da tabela e "Erros comuns" mandam achar o commit que removeu o
  item (`git log -S`) e fechar esses com `gh issue close --reason "not planned"`, antes do
  `--close-orphans`.

### Limites

- Cinco probes novos no `test_todo_issues.py`, e a sabotagem de cada regra da classificação (sem tirar
  os marcadores, sem tirar os links, sem normalizar a referência, normalizando todo dígito, sem olhar o
  título, sempre `anchor`) deixa a suíte vermelha. Dois desses sabotadores sobreviviam à primeira
  versão dos probes e ganharam probe próprio. **Sobrevive** apagar o marcador da linha impressa: o
  `main()` precisa do `gh`, e nenhum teste offline passa pela saída do plano, como antes.

## [2.1.0] — 2026-09-28

Conformidade com a spec do agentskills.io, apontada pelo `skill-quality-audit` v0.2.0: 6 avisos → 3,
e os 3 que ficam são falso positivo (ver B7 abaixo). Minor porque o frontmatter muda; nenhum script
muda.

### Changed

- **A4, `user_invocable` e `argument_description` saem do topo do frontmatter e vão para
  `metadata`, em texto.** A doc do Claude Code (code.claude.com/docs/en/skills, "Frontmatter
  reference") só reconhece os campos com hífen (`user-invocable`, `argument-hint`) e diz que um
  campo que não casa com a tabela, hífen incluído, é ignorado sem erro. Os dois nunca tiveram
  efeito: `user_invocable: true` repetia o default de `user-invocable` (`true`), e o
  `argument_description` nunca apareceu no autocomplete. Converter para `argument-hint` ligaria um
  hint que a skill nunca teve, com um campo fora da spec: o `skills-ref` reprova, e o upload para
  claude.ai ou a Skills API falha com "Unexpected key(s)". Em `metadata` o texto continua no
  arquivo para quem o lê, e o comportamento é o mesmo de antes.

### Fixed

- **B2, quatro scripts contados como órfãos.** O `SKILL.md` invoca o espelho como
  `{SKILL_DIR}/scripts/todo_issues.py`, forma que o auditor não reconhece (o normalizador dele trata
  `<x>/`, `{{x}}/` e `MAIUSCULA/`, não `{x}/`); `kit.py`, `report.py` e `todo_format.py` são módulos
  importados por ele e não eram citados em lugar nenhum. Nova seção `## Scripts disponíveis`: os
  seis arquivos de `scripts/`, o que cada um é e quando abrir. O bloco `## Comando` não muda.
- **B6, `scripts/__pycache__`.** Não era versionado (o `.gitignore` da raiz já ignora
  `__pycache__/`); era lixo local, movido para a lixeira.

### Mantido

- **B7, `kit.py`, `report.py` e `todo_format.py` sem shebang.** São módulos (sem `__main__`, sem
  argparse, modo 644) que `todo_issues.py` importa conforme o modo. Um shebang anunciaria uma
  execução direta que não existe; o B7 e o F3 do auditor sobre eles são falso positivo.
- Números: `SKILL.md` 186 → 200 linhas (13.110 → 14.238 chars).
- Como reverter: `git revert` do commit que traz esta entrada.

## [2.0.2] — 2026-09-26

### Fixed

- **`--audit` / `--fix` quebravam linha numa largura que o kit não tem.** O `todo_format.py`
  guardava um `WRAP = 100` próprio, de antes de o kit ter regra de largura. A regra 5 do sensor do
  kit chegou em 2026-09-25 com `WIDTH_CAP=120`, e desde então a skill dava uma segunda opinião:
  no `TODO.md` do próprio kit, que o sensor chama de limpo (82 achados, âncoras no alvo), o
  `--audit` acusava 42 linhas longas e **6 itens acima do teto de 8 linhas** que só existiam na
  quebra em 100. A largura agora é **lida do sensor** (`kit.width_cap`, `^WIDTH_CAP=N` na coluna
  0); com ela o mesmo `--audit` dá `auto=0 manual=0`. Kit sem `WIDTH_CAP` (anterior à regra):
  `--audit`/`--fix` recusam com rc 3 e o `git pull` que resolve, como o resto do preflight. O
  espelho não usa a largura e não muda.
- **`test_todo_issues.py` reprovava `body edit -> 1 update` no `TODO.md` real do kit** sem defeito
  no espelho: a sonda editava o item 3 pela **última linha**, uma atribuição (`— descoberto por …`)
  que se repete em 7 itens, e o `replace(…, 1)` editava o primeiro deles (#102). Agora edita o
  bloco inteiro do item, que é único.

### Added

- Testes da largura em `test_todo_format.py`: a largura usada é a do kit; uma linha entre 100 e o
  `WIDTH_CAP` **não** é quebrada (a regressão); `width_cap` ignora o nome citado num comentário; um
  kit sem `WIDTH_CAP` é recusado com rc 3. Cada regra foi sabotada numa cópia e o teste ficou
  vermelho (o probe do comentário só passou a morder depois de a fixture perder o texto depois do
  número).
- `SKILL.md`: o requisito do kit com `WIDTH_CAP`, e a nota de que o número da âncora é texto — um
  PR que desloca linhas gera `UPDATE` em massa, que se prova com `--dump` antes do `--apply`.

## [2.0.1] — 2026-09-26

A skill entra no marketplace. Até aqui ela vivia só em `~/.claude/skills/`, fora de qualquer
repositório; a 2.0.0 é o estado em que ela rodava local, e esta versão traz a primeira correção
publicada.

### Fixed

- **`--audit` / `--fix` contavam toda âncora como inválida.** O ADR 0011 do kit sdd (2026-09-25)
  passou a resolver a âncora `arquivo:linha` contra o repositório **do arquivo checado**, e a skill
  media uma cópia gravada em `/tmp` — fora de qualquer repositório. Resultado medido no `TODO.md`
  de um projeto: 188 violações acusadas onde o sensor do kit vê 97. A cópia agora é gravada ao
  lado do arquivo (oculta, apagada no `finally`), como o `with_decided` do próprio kit faz.
- **5 casos de `test_todo_format.py` vermelhos** pelo mesmo motivo: as fixtures ancoravam em
  arquivos que não existiam (`bin/x:1`, `a:1`). Ganharam um repositório temporário com os arquivos
  citados, e cada item cita um símbolo presente no arquivo ancorado. Sensor provado por sabotagem:
  devolver a cópia a `/tmp` traz de volta exatamente as 5 falhas.

### Changed

- `SKILL.md`: linha nova na tabela de MANUAL para âncora que não aponta arquivo do repo (com o
  `check-todo.sh --anchors` do kit), e o porquê da cópia ao lado do arquivo.
- `description` encurtada de 839 para 369 caracteres (cap do marketplace: 500).
- O comando do `SKILL.md` apontava `~/.claude/skills/todo-to-github-issues/scripts/`, caminho que só
  existe na instalação local por symlink — instalado pelo marketplace (cache de plugins) ou no Cursor,
  o primeiro comando quebraria. Passa a `{SKILL_DIR}/scripts/`, a convenção da skill `codereview`.
- Entrada no `CURSOR_SKILL_MAP` do `install.py` (a pasta `scripts/` é copiada inteira).

## [2.0.0] — antes de 2026-09-26

Estado local, não publicado: espelho idempotente `TODO.md` → issues (`plan` / `apply` /
`--close-orphans`), `--audit` / `--fix` contra o sensor do kit sdd, e o relatório `ACHADOS-*.md`.
