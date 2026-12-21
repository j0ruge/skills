# Changelog — skill `todo-to-github-issues`

Registro por sessão da skill; o changelog **versionado** é `plugins/todo-to-github-issues/CHANGELOG.md`.
Cada entrada registra **o que mudou e por quê** — a lição que a motivou, não só o diff.

## 2026-12-21 — um push pode deixar a ref remota fora do clone

Na **v2.9.10**, o `SKILL.md` aponta para `references/identidade.md` quando o plano avisa
`no line permalinks`. Num clone com `--single-branch`, o `git ls-remote` achou o commit publicado e o
`git branch -r --contains HEAD` veio vazio. Depois do fetch explícito da ref, ele listou a branch.

## 2026-11-22 — o `--fix` partia a linha `RECURRED`, e o sensor recusava o item

Publicado como **v2.9.9**. Saiu da retro de uma sessão do kit sdd, no chore de pós-merge do L4 da
campanha `20261117-zerar-as-issues`.

- **O sintoma.** O `--fix --write` apagou os 15 itens resolvidos e terminou com `the kit's sensor now
  says (rc 1): 2 shape violation(s)`: `line 464: RECURRED is the last line of the item` e
  `RECURRED entry 1 is not <where> (YYYY-MM-DD)`. A linha `RECURRED 2: …` (141 colunas) de um item
  que ficava tinha saído em duas. O chore do L3, na véspera, já tinha reunido duas assim à mão.
- **A causa.** O `wrap_long_lines` quebra toda linha acima do `WIDTH_CAP`. A regra 6 do sensor mede a
  `RECURRED` fora da largura e só a lê numa linha. O kit publica o `RECURRED_TOKEN` dizendo que este
  espelho o lê, e a skill não o lia em lugar nenhum (`grep -i recurred scripts/*.py` vazio).
- **O conserto.** `kit.recurred_token` lê o token do sensor; o `Fixer` recebe o token e pula a linha que
  ele abre. Testes vermelhos antes (3 FAIL: a linha intacta, o sensor que aceita, o arquivo no padrão
  byte a byte), verdes depois; `test_todo_issues.py` segue com 104 ok.

Publicado como **v2.9.8**. Saiu da retro de uma sessão de um projeto: depois de commitar a revisão
(com o `TEST_CMD` verde), o plano do espelho recusou o `TODO.md`.

- **O sintoma.** `FAIL  the kit's sensor refuses TODO.md (rc 1)`, com três violações do tipo
  ``anchor `<arquivo>:104` is off target — nearest `<símbolo>` is at line 119``. O `TEST_CMD` do mesmo commit
  tinha dado `ok … 0 new shape violation(s) against origin/main (3 inherited)`.
- **A causa.** O `TEST_CMD` passa `--baseline origin/<padrão>` ao `check-todo.sh`, e a âncora que um
  commit anterior deslocou conta como herdada. O `sensor_gate` do `todo_issues.py` chama o sensor
  sem baseline: o espelho mede o arquivo inteiro, porque é o arquivo inteiro que vai para as issues.
  O comportamento do script está certo; o `SKILL.md` não avisava.
- **Correção conferida.** Os três itens foram reancorados na linha atual do símbolo num commit
  próprio, com push; o plano rodou, o `--apply` criou as oito issues, e o plano final deu
  `create=0 update=0`.
- **Onde entrou.** Um item em *Erros comuns*, logo depois de "Espelhar antes de acertar o formato",
  que é a outra recusa antes do plano. O `SKILL.md` ficou em 19.800 chars, abaixo do aviso de 20 mil
  do C1.

## 2026-11-11 — o nome do arquivo do `--dump` no `SKILL.md`

Publicado como **v2.9.7**. Saiu da retro de uma sessão de um projeto, na ressincronização do espelho
depois de uma missão sdd: o plano deu 5 `CREATE` e 2 `UPDATE (text)`.

- **A busca pelo número do item volta vazia.** Para ler os dois `UPDATE (text)` antes do `--apply`, o
  arquivo do item 32 foi procurado no dump pelo número. Não achou nada, e o `sed` caiu na pasta
  (`sed: read error on …-dump/: Is a directory`). O dump nomeia o corpo pela linha do item e pela
  chave (`L0106-9ca6949e1738.md`), e a linha é a da coluna `L106` do plano.
- **Correção conferida.** Achado pela linha do plano, o `diff` contra o corpo vivo
  (`gh issue view N --json body`) mostrou as duas mudanças reais, e o plano final deu
  `create=0 update=0 orphans=0`.
- **Onde entrou.** Na linha das opções do `SKILL.md`, no `--dump DIR`. O formato do nome já estava
  nesta página (a entrada de 2026-11-10, *Medido junto*), mas não no `SKILL.md`, que é o que a
  sessão lê. Ficou em 19.367 chars, abaixo do aviso de 20 mil do C1.

## 2026-11-10 — fechar à mão a órfã sem `RESOLVED by`

Publicado como **v2.9.6**. Saiu da retro de uma sessão de um projeto, na ressincronização do espelho
depois de um PR de 17 commits: o plano deu 5 `CREATE`, 3 `UPDATE` e 4 `ORPHAN … no RESOLVED by`.

- **A mesma linha para quatro destinos.** Uma órfã foi para a seção decidida (o `+` do diff da
  remoção trazia a linha lá). Outra ganhou título novo e texto reescrito: saiu como `ORPHAN` mais um
  `CREATE`, sem `RENAME?`, porque o texto ficou abaixo dos 85% de `guess_renames`. Uma terceira foi
  dividida, e a parte que ficou nasceu num commit posterior, fora do diff da remoção. A quarta tinha
  sido consertada 27 dias antes de sair, num commit que não tocou o `TODO.md`.
- **O que achou cada destino.** `git show <remoção> -- TODO.md` mostrou os dois primeiros. O conserto
  só apareceu com `git log -S'<trecho que a Direção pedia>' -- <arquivo da âncora>`: o `-S` com o
  título, que a skill já ensinava, acha a remoção e não o conserto.
- **Por que o script não marca o sucessor.** O commit que mandou um item para a seção decidida
  acrescentou outro sem relação com ele, então "mesmo commit" daria falso positivo nesta mesma rodada.
- **Medido junto.** O `gh` 2.85.0 só aceita `--reason completed` ou `not planned`
  (`gh issue close --help`), sem "duplicada". A órfã retitulada fechou como `not planned`, apontando a
  issue nova, e os quatro motivos foram relidos por `.state_reason`. O nome do arquivo do `--dump`
  termina na `todo-key` que a issue recebe (`L<linha>-<chave>.md`, conferido numa issue criada na
  mesma rodada), e é dali que sai a chave para refazer a de uma issue retitulada.

## 2026-11-08 — o rc 1 do `--fix` e a *Identidade* numa reference

Publicado como **v2.9.5**. Saiu da retro de uma sessão de um projeto (07 e 08/11), no ciclo de limpeza
do `TODO.md` depois de um PR que resolveu 7 itens.

- **O rc 1 sem documento.** O `--fix` deu rc 1 com `diff only — rerun with --fix --write to apply
  the AUTO part`, e o `--fix --write` seguinte deu rc 0 com o sensor limpo. O SKILL.md, as
  references e o `--help` documentavam os rc 2 a 6, mas não o 1. Quem lê só o rc toma o "há o que
  corrigir" por falha e para antes do `--write`. O código o faz de propósito, como um linter
  (`todo_format.py`, fim de `run`): `return 1 if (pending or new != text) else 0` sem `--write`, e
  `1 if pending` com ele.
- **Por que a regra é a linha `summary`.** O rc 1 também é falha: o `main` do espelho não tem
  `try/except`, e um `RuntimeError` do `gh` sai com traceback e rc 1. Nos modos de formato,
  `raise SystemExit("…")` sai com rc 1, uma mensagem e nenhum traceback. Medido no interpretador: o
  `--audit` num arquivo limpo dá rc 0 com `summary`; num arquivo sem marcador, rc 1 com `summary`;
  e com um `--open-heading` que não casa, rc 1 sem `summary`. A primeira redação desta versão dizia
  "a falha traz traceback", e o terceiro caso a desmentiu antes do commit.
- **A *Identidade* foi para `references/identidade.md`.** O SKILL.md estava em 19.964 chars, a 36 do
  limiar de 20 mil do C1, e a lição ocupa uns 330. O `repetidos.py` da `skill-refactoring` não achou
  trecho repetido, então nada saiu por ser cópia. A seção foi movida inteira, com a diferença
  conferida por `diff` (rc 0). Ela explica o porquê do script e serve a quem vai mudá-lo. No SKILL.md
  ficou o que se usa ao escrever o item: a chave é o título, renomear deixa a antiga órfã
  (`RENAME?`), e número que muda vai no corpo. A citação em `migrar-a-mao.md` (*Identidade*) segue
  valendo.

## 2026-11-06 — o plano sem permalink e a órfã sem commit

Publicado como **v2.9.4**. Saiu da retro de uma sessão de um projeto (05 e 06/11). A causa foi medida
por uma sonda que roda o plano em três estados do mesmo `TODO.md`, com uma âncora deslocada e um item
apagado:

| Estado do `TODO.md` | âncora deslocada | órfã |
|---|---|---|
| sujo | `UPDATE (text)` | `removal not found` |
| commitado numa branch sem push | `UPDATE (text)` | `left the file in <sha>` |
| commitado, `HEAD` numa branch remota | `UPDATE (anchor)` | `left the file in <sha>` |

- **O `(text)` falso.** Sem permalink (`ctx.sha` vazio: arquivo sujo ou `HEAD` fora do remoto), o
  `render_body` escreve a âncora sem link, `` `arq:N` ``, e a issue viva tem `` [`arq:N`](…) ``. O
  `update_kind` tirava o alvo dos links, mas guardava os colchetes. No plano rodado na branch de um PR
  de limpeza, os 4 `UPDATE` só de âncora saíram `(text)`; depois do merge, rodados do `main`, os
  mesmos 4 saíram `(anchor)`. É a causa do "rodado de uma branch, o mesmo item virou `text`" da
  entrada de 02/11, que ficou sem explicação. Agora o `norm` lê um trecho de código com ou sem link,
  e a sonda dá `(anchor)` nos três estados. Isso fecha também o *Erro comum* "Editar o corpo à mão
  sem o link da âncora", que fica como história.
- **A órfã precisa do commit.** O `last_text` procura a remoção no histórico do `HEAD`: sem commit,
  sai `removal not found · last text unknown`, que lido às pressas parece "saiu por decisão". O
  `SKILL.md` diz isso na linha `ORPHAN` e no conselho de rodar o plano na branch do PR, já commitado.
- **Teste:** dois checks no `test_todo_issues.py`: a âncora com link de um lado só, com a linha
  deslocada, dá `anchor`; o mesmo com uma palavra mudada dá `text`. O primeiro ficou vermelho antes
  do conserto.

## 2026-11-02 — o link errado que já foi espelhado, e a medida no título

Publicado como **v2.9.0**. Saiu da fila do `retrofit-watch`: três sessões de um projeto (de 21 a
22/10) e uma de outro (02/11). Cada lição foi conferida no transcript.

- **O `REF?` não revisita o que já foi espelhado.**
  - No espelho do `TODO.md` do `sdd_agents`, o plano na `main` deu `UPDATE #312 L323 (anchor)` sem
    nenhum `REF?` (`update=18 (anchor 15)`).
  - Rodado de uma branch, o mesmo item virou `text` (`anchor 0`), e só então apareceu
    `REF? L323 #29 → PR #29: chore(todo)…`. O alvo era o PR do kit, mas o item queria
    `dono/repo#29`. A fonte foi corrigida, e o plano final deu `ok=67`.
  - A causa era uma escolha escrita no código: o `REF?` só sai para o corpo que a rodada escreve,
    para não repetir as mesmas linhas a cada plano. O preço não estava escrito.
  - Agora o `--refs` varre todos os corpos quando alguém pede, e o plano padrão fica igual.
- **A medida no título troca a chave.** O item 18 de um `TODO.md` dizia "O
  docs/monitor.md tem 501 linhas, e 318 são dos replays". Nas três sessões seguintes o número foi
  501, 520 e 547, e cada vez o plano deu `CREATE` para o "novo" item e `ORPHAN` para a #39. A chave da
  #39 foi trocada à mão via REST três vezes: `a9fcf6bb` → `32ba80cb` → `d1b38e18` → `046f9784`. A
  *Identidade* explicava o custo de renomear, mas não tirava a conclusão para quem escreve o item:
  número que muda vai no corpo.
- **Fica de fora:**
  - avisar disso no cabeçalho do `TODO.md` do kit, que é do kit e não da skill;
  - a suposição de que o `gh issue edit` "falha aqui", que veio de uma memória sobre o `gh pr edit`.
    O `--apply` usou o `gh issue edit` sem erro.

## 2026-10-26 — o plano na branch do PR, antes do merge

Publicado como **v2.8.3**. Saiu do espelho do `TODO.md` de um projeto depois do merge do PR #114
de lá (a revisão do draft), que trouxe os itens 58 a 64.

- **O `REF?` chegou depois do merge.** O plano na `main` (`a328e42`, o #114 mergeado) deu 3 linhas
  `REF?` (L205 `#58`, L31 `#57`, L165 `#26`): os 3 queriam dizer "item N" e iam virar link para a
  issue #58, a issue #57 e o PR #26. Os `#N` vieram do `9ce446b`, um commit da branch do #114. O
  conserto pediu um PR só para isso, o #115.
- **Na branch, o plano já mostra.** O mesmo plano, rodado na branch do #115 (`bc3d1d4`), deu rc 0 e
  nenhum `REF?`. Na branch do #114, antes do merge, teria mostrado os 3, porque o `REF?` sai para os
  corpos que a rodada escreve, e são os itens que o PR mexe. O plano só lê: isso não contradiz o
  *Erro comum* "Espelhar a partir de uma branch de trabalho", que é sobre o `--apply`.
- **O espelho depois do #115:** `create=7 update=3`, o canário criou a #116 e o `--apply` as #117 a
  #122. O plano final deu `create=0 update=0 ok=23 orphans=0`.

## 2026-10-25 — a órfã consertada sem o marcador, o motivo conferido e o worktree destacado

Publicado como **v2.8.2**. Saiu do espelho do `TODO.md` de um projeto depois do merge do PR #101
de lá (missão `20261024-dica-na-hora` do kit sdd), que criou a #102 e deixou 4 órfãs.

- **A missão apaga o item sem `RESOLVED by`.** As 4 órfãs saíram do arquivo no PR #101, sem o
  marcador: a #90, a #64 e a #91 consertadas pela missão, e a #53 conferida ao vivo. O plano as leu `no RESOLVED by`, o `--close-orphans` as
  pulou, e a linha `ORPHAN` do `SKILL.md` e a dica do script mandavam fechar como `not planned`. Isso
  diria "não vamos fazer" sobre o que foi feito. Elas foram fechadas à mão como `completed`, com o
  commit e o PR, como a seção *Erros comuns* já dizia. Agora a linha e a dica dizem os dois casos.
- **O motivo, conferido depois.** O `gh issue view N --json stateReason` deu `Unknown JSON field` no
  gh 2.45.0, e o `gh api repos/<dono>/<repo>/issues/N --jq .state_reason` deu `completed` nas 4.
- **O checkout da `main` estava ocupado:** o aluno jogava lá com o monitor ligado, e ele estava atrás
  do merge. O espelho rodou de um `git worktree add --detach … origin/main`: `permalinks at 8d1eaab`,
  e o plano final deu `create=0 update=0 orphans=0`.

## 2026-10-20 — o `#N` solto que o GitHub liga ao número errado

Publicado como **v2.8.0**. Saiu do espelho do `TODO.md` de um projeto depois dos PRs #32 e #33
de lá, que criou as issues #34 a #39.

- **"Liga com o #1" virou link para o PR #1.** O item 19 citava o item 1 do arquivo (a issue #10). Na
  issue #34, o GitHub ligou o `#1` ao PR #1 ("revisão de código até nota A…"), conferido no HTML
  renderizado. O plano mostrou `CREATE` sem nenhum aviso, e a skill já protegia o `@nome` (`defang`),
  mas não o `#N`.
- **Reescrever não serve.** Nas seções abertas desse projeto e do kit sdd havia 8 `#N` soltos.
  Quatro estavam certos (`#11`, `#246`, `#247`, `#254`) e quatro apontavam para outro lugar: o item
  1, um PR de outro projeto e dois de um terceiro. Esses dois ainda saem como texto puro, e
  vão virar link errado quando o kit chegar ao #405. Por isso a saída é uma linha `REF?` com o
  destino, e o conserto é na fonte: o projeto abriu o PR #40 com "item 1 (#10)".
- **Conferido num plano real.** Na branch do PR #40, o plano mostrou
  `REF?    L12   #10 → issue #10: 1. Ver a dica de bloqueio chegar a tempo…`. Na `main`, sem corpo
  a escrever, não saiu nenhuma linha `REF?`.

## 2026-10-19 — migrar à mão, a numeração citada e espelhar da worktree

Publicado como **v2.7.0**. São três lições da migração de um `TODO.md`: 6 itens no
formato `## N. Título`, migrados e espelhados no PR #9 de lá.

- **Cada `##` era um achado.** O `--audit` deu `no open marker … (candidates: none)`, e nenhuma das
  duas saídas sugeridas servia. Não havia `##` para o `--open-heading`. Um `## Open` acima do
  primeiro achado deixaria a seção vazia, porque o próximo `##` a fecha.
  - **O que resolveu:** um rascunho não rastreado na raiz do repo. Fora dele, toda âncora falharia
    (ADR 0011 do kit). O sensor do kit deu `ok 6 finding(s) … every anchor on target`, e o
    `--anchors` deu `0 off target`. O plano com `--file` deu `create=6`. Só com o OK do humano o
    rascunho trocou o `TODO.md`, e o `--audit` deu `auto=0 manual=0`.
  - **Agora:** `references/migrar-a-mao.md` §1, roteada da tabela MANUAL.
- **A numeração antiga era citada pelo repo.** O `git grep -nE 'TODO\.md`? ?#[0-9]'` achou 18
  linhas: o `CLAUDE.md`, uma `SKILL.md`, CHANGELOGs, `docs/` e uma mensagem no código. Nenhum
  sensor lê essas citações.
  - **O que resolveu:** manter o `N.` no título. O template deixa o título livre, o sensor aceitou
    e a issue saiu "1. Ver a dica…".
  - **Agora:** a reference §2 traz as duas saídas. A outra é citar a issue, como o kit faz nos
    planos dele.
- **Espelhar da worktree depois do merge.** A sessão estava isolada numa worktree e não podia usar
  a cópia principal do repo. "Espelhe da branch padrão" travaria aí.
  - **O que resolveu:** `git merge-base --is-ancestor HEAD origin/main` deu rc 0, e
    `git diff --stat HEAD origin/main` saiu vazio. O plano deu `permalinks at ffb2c0f`, foram
    criadas 6 issues (#10–#15), e o plano seguinte deu `create=0 update=0`.
  - **Agora:** uma frase em *Erros comuns*.
- **O orçamento:** o `SKILL.md` tinha 19.948 chars, para um C1 que avisa acima de 20 mil. O
  `repetidos.py` não achou nada repetido. Por isso saiu a frase do `test_todo_format.py`, que repetia
  a linha dele na tabela *Scripts disponíveis*.
- **O alinhamento com o kit sdd** (`6366972`): a reference aponta para o template e para o
  `check-todo.sh` do `$SDD_HOME` e não copia tetos, largura nem distância de âncora.

## 2026-10-16 — a dívida da auditoria: claims com sensor, eval de gatilho

Publicado como **v2.6.2**. Reparo autorizado pelo humano, na auditoria da `skill-quality-audit`
0.7.1. O baseline tinha 0 ERRO, 0 AVISO e três INFO: B6, D1 com 22 trechos e F4.

- **F4 (sem evals).** Criado o `assets/trigger-evals.json`, com 10 casos que devem disparar e 9
  quase-acertos que não devem: issue avulsa, ticket do Jira, TODO no código, release notes,
  comentários de PR, migração do GitLab, GitHub Project, checklist e issue velha. Ele é roteado do
  `SKILL.md`, ao lado do teste offline.
- **D1 (22 trechos).** Cada trecho recebeu um veredito. Seis mudaram o texto, cinco no `SKILL.md`
  e um na reference:
  - **derivar:** `≤ 150` passou a `≤ TITLE_MAX` (`todo_format.py`), e "teto de 8 linhas" passou
    a "teto de linhas", porque o teto é do sensor do kit.
  - **datar:** o `WIDTH_CAP` de 120 ganhou "em 2026-10-16"; o 422 da vírgula ganhou "medido em
    2026-09-24, `_label_safe`"; e o 364 da reference ganhou "2026-10-16".
  - **sem medida:** o atraso do índice de busca do GitHub virou "pode atrasar (não medido aqui)".
    Nenhum arquivo do repo registra essa medição.

  Os outros 16 ficam como estão. Treze **têm sensor**:
  - a versão: `validate-versions.py`;
  - Python ≥ 3.8: `kit.py:MIN_PY`;
  - os requisitos e o `SDD_HOME`: `kit.py`;
  - o ORPHAN no commit da remoção: `todo_issues.py:orphan_verdict`;
  - as ADRs do kit: `docs/adr/` do kit;
  - `TODO*.md` sempre backlog: `todo_issues.py:detect_format`; a unidade seção: `report.py`;
  - `UPDATE (anchor)`: `update_kind`;
  - os marcos 2.2.0, 2.3.x e 2.5.0: cada um tem a sua seção no CHANGELOG versionado.

  Os outros três são **instrução, não fato**: "um grupo por vez", "~6 linhas" e "nunca o primeiro
  comando".
- **B6.** O `scripts/__pycache__` foi para a lixeira com `gio trash`. O git o ignora
  (`.gitignore:1`), então ele nunca chegou ao repo, e cada execução dos scripts o recria.
- **Tamanho.** O `SKILL.md` passou de 19 757 para 19 948 caracteres (`wc -m`), abaixo do AVISO
  do C1, que dispara acima de 20 000.
- **Como reverter:** `git revert` do commit desta versão. O eval set é arquivo novo e sai junto.

## 2026-10-16 — o canário não é uma issue só

Publicado como **v2.6.1**.

- Espelho do kit sdd depois do lote 9: o plano dava `create=5 update=1`, e o canário
  `--apply --limit 1` respondeu `created …/277` **e** `updated #271`. O `--apply` faz
  `todo = plan.create[: a.limit]` e logo depois percorre o `plan.update` inteiro, sem corte. O
  `--help` do `--limit` dizia isso certo ("at most N creations"), mas o passo 2 do `SKILL.md` e a
  docstring do script, que é a descrição do `--help`, diziam "uma issue" e "one issue". Aqui não
  houve dano, porque o `UPDATE (text)` do #271 foi conferido no `--dump` antes. Com dezenas de
  `UPDATE (anchor)` depois de um PR que desloca linhas, um renderizador quebrado estragaria todas
  no mesmo canário que existe para pegá-lo numa issue só.
- Corrigido o texto, não o comportamento. O bullet do `--link` no canário foi fundido no novo
  "Contar com o canário para uma issue só", que cobre os dois modos.

## 2026-10-16 — o item aberto já resolvido, e o que conferir numa migração

Publicado como **v2.6.0**.

- Primeiro espelho do `TODO.md` de um projeto: o plano parou em rc 4 com 139 violações. O
  `--fix --write` levou a 55, e os 57 `MANUAL` foram conferidos contra o código por quatro
  subagentes só de leitura, antes de uma aprovação única do humano. Dez itens abertos tinham
  `RESOLVED by` com o commit já em `develop`. O `--fix` só apagava `[x]`, e esses passavam no
  sensor e liam `SKIP` no plano. Três ficaram até a pré-visualização do plano depois da migração
  (`skip=4`, um deles legítimo, por não mergeado). Daí a regra `resolved_open`.
- Conferir o `--write` mostrou três armadilhas que nenhum gate da skill vê, agora em
  `references/conferir-o-fix.md`:
  - o recorte da seção aberta casando o marcador citado no preâmbulo;
  - a contingência de um item apagado (o `a7755bc` e a decisão 6);
  - o `docs.test.ts` do repositório, cego depois que `## Resolved` saiu. Ele foi reescrito sobre os
    marcadores e visto vermelho em três sabotagens.

## 2026-10-15 — a âncora sem alvo que era achado fechado

Publicado como **v2.5.2**.

- Primeiro espelho do `TODO.md` de um projeto: o plano parou em rc 4 com 8 âncoras
  fora da ADR 0015 §2, e o `--audit` deu `manual=8`. Ao procurar o alvo da âncora
  `.github/workflows/ci.yml` do item "`tsc --noEmit` como step do CI", o `grep` achou o job
  `typecheck` já no arquivo, e `git log -S"typecheck:"` apontou o commit que o trouxe.
- A célula `MANUAL` mandava só reancorar. Seguida à risca, ela daria âncora nova a um achado
  fechado, e o `--apply` abriria a issue dele: o `SKIP` só reconhece `RESOLVED by <hash>`, que o
  item nunca recebeu. O item saiu do arquivo citando o commit; os outros 7 foram reancorados, o
  sensor aceitou 17 achados e o plano final deu `create=0 update=0 ok=17`.

## 2026-10-15 — o símbolo longe da âncora

Publicado como **v2.5.1**.

- Na sincronização do kit sdd depois dos merges dos PRs #252 e #246, o canário (#255) saiu com a
  âncora num parágrafo e `(`preflight-test`) — …` abrindo o seguinte; a #249 já saía igual. O
  espelho continuava fiel ao `TODO.md`, mas o leitor via um parêntese solto longe do arquivo que ele
  designa.
- O conserto mudava o corpo, e o corpo é o que o `update_kind` compara: a issue antiga leria
  `UPDATE (text)` no próximo deslocamento de linha. Por isso ele aprendeu o layout antigo junto.
- Lição de método: mudar o renderizador de um espelho é mudar o lado vivo de uma comparação. Antes de
  mexer no formato, meça o que o comparador diz sobre os corpos já publicados. O hash não precisou,
  porque nunca leu o corpo.

## 2026-10-13 — a órfã que ainda vive num PR

Publicado como **v2.5.0**.

- Ao registrar um achado no `TODO.md` do kit sdd (PR #250), o plano rodado da branch mostrou
  `ORPHAN #249  removal not found in history · last text unknown — read it before closing`. A #249 é
  o espelho do item do PR #248, ainda aberto: criada por `--apply` na branch dele, 45 s depois de o PR
  abrir. A tabela do plano só oferecia `completed` ou `not planned`, e fechar teria perdido um achado vivo.
- O conserto procura a chave da órfã sem remoção nas cabeças dos PRs abertos e imprime `PENDING`;
  o `--close-orphans` nunca a fecha. Ver o changelog versionado para as medidas.
- Lição de método: uma linha do plano que manda o humano escolher entre duas saídas precisa listar
  também a terceira, "não é com você agora", quando ela existe. "Desconhecido não é ausente" já valia
  para o histórico; valia também para os PRs.

## 2026-10-09 — o espelho parado pelo formato

Publicado como **v2.4.1**.

- Faxina das issues de um projeto: o `--audit` deu `summary auto=1 manual=206` (175 âncoras sem
  símbolo — o arquivo é anterior à ADR 0015 §2 do kit), e o plano recusa até a migração. O espelho
  estava sem sincronizar desde 2026-09-24, com 8 órfãs abertas.
- Fechadas à mão: `git log --format='%h %ad %s' --date=short -S"<começo do título>" -- TODO.md` deu o
  commit de remoção de 7 delas, e `gh issue close N --reason completed --comment` citou cada um. A 8ª
  (#350) ficou aberta: o commit que a removeu não prova o conserto. Os 10 itens consertados que ainda estavam no arquivo saíram por PR
  (#419), com o doc da `Fonte:`, que o contrato de `docs/achados/` daquele repo exige.
- Fora deste retrofit, sem correção verificada: o `--fix` só apaga `[x]` com `merge-base --is-ancestor`,
  que nunca vale num repo de squash merge (PRs #405 e #406). Registrado no `TODO.md` do kit.

## 2026-10-09 — o backlog que esvaziou de verdade

Publicado como **v2.4.0**.

- Re-sync do kit sdd depois do lote 6 (chore #245, `4f16a6d`): a seção aberta ficou vazia, e o plano
  recusou com rc 2. As 4 órfãs foram fechadas à mão, com o texto que o `--close-orphans` escreveria,
  depois do `--is-ancestor` dos consertos e da remoção.
- Investigado antes de mexer: a recusa vem depois do `sensor_gate`, e o marcador fora do lugar já é
  recusado pelo sensor (testado num repo descartável). Remover a guarda tiraria a última trava humana
  antes de um fechamento em massa; a saída virou `--allow-empty`. Provado no próprio kit: sem a flag,
  rc 2 nomeando a saída; com ela, `create=0 update=0 orphans=0`.
- O `TODO.md` do kit não serve mais de entrada do `test_todo_issues.py` (0 itens, abaixo do piso de 5):
  use o de um projeto real.

## 2026-10-07 — o piso de 5 itens que o teste exigia calado

Publicado como **v2.3.3**.

- Retro da mesma sessão da v2.3.2: rodado contra o `TODO.md` do kit (4 itens depois do chore
  pós-merge), o `test_todo_issues.py` deu `FAIL parsed 4 items (>= 5)` e rc 1, idêntico sem as
  mudanças da v2.3.2. A docstring do teste pedia 5+ itens; o `SKILL.md`, que é o que se lê antes de
  rodar, não.
- Investigado antes de mexer: o piso protege contra vacuidade. `items[:-4]` com 4 itens é lista
  vazia, e o caso das órfãs passaria sem item mantido. Baixar o piso seria trocar um vermelho
  explicado por um verde que não mede. Mudou só onde o mínimo é dito: o `SKILL.md` e a mensagem do
  caso. Com o `TODO.md` de um projeto (223 itens), 73 de 73.

## 2026-10-07 — a regra de âncora que a skill ainda ensinava, e o espelho feito da branch

Publicado como **v2.3.2**.

- Chore pós-merge do lote 5 do kit sdd. A linha 124 do `SKILL.md` descrevia a regra de âncora da
  ADR 0011 (qualquer símbolo entre crases perto da linha), e o kit mede outra desde a ADR 0015 §2: o
  símbolo designado `` `arq:N` (`símbolo`) `` logo depois da âncora. A defasagem não era só de
  prosa: o `test_todo_format.py` estava vermelho em 5 casos, todos "o sensor do kit aceita o
  fixture". Sondado direto no sensor: a forma antiga dá `designates no symbol`, a nova passa. Com
  os fixtures corrigidos, 39 `ok` (antes 34). É a mesma classe da v2.0.1: a skill não carrega o
  sensor, mas os testes e a tabela dela descrevem a regra, e a regra andou.
- Mudar só a #240 antes do merge: rodado na branch, o plano queria 15 `UPDATE`, 14 deles com o
  texto da branch (`RESOLVED by` ainda não mergeado). O script não filtra por issue. Saída: corpo do
  `--dump`, `gh issue edit`, e o plano pós-merge leu a #240 como em dia.
- O re-sync pós-merge trouxe a #239 e a #236 como `UPDATE (text)` com só a âncora mudada. Causa no
  `update_kind`: ele tira o alvo do link e deixa os colchetes, e os corpos dessas issues tinham sido
  escritos à mão com a âncora sem link. Lição de uso, não de código: editar partindo do `--dump`.
- Visto e não consertado: o `fixed by` cita só o primeiro hash de `RESOLVED by A e B` (#227).

## 2026-10-04 — a órfã consertada que quase saiu como "not planned"

Publicado como **v2.3.1**.

- Re-sync do `TODO.md` do kit depois do lote 3 (PRs #219 e #220): 35 órfãs, 12 com `fixed by`.
  Quatro saíram como `removal not found`, e o `--close-orphans` sugeriu `--reason "not planned"` para
  todas. Uma delas, a #113, estava consertada (`RESOLVED by 0521972`); fechei como `completed` à mão
  porque sabia do conserto, não porque a ferramenta disse.
- Causa, provada com o histórico: o título da #113 tem `` `^  ok    ` ``, o parser normaliza para
  `` `^ ok ` ``, e o `git log -S` com esse trecho acha 0 ocorrência no arquivo. As outras três
  (#143, #154, #158) foram movidas para a seção decidida com o mesmo título, e a contagem 1/1 esconde
  o commit do `-S`.
- Protótipo antes do código: percorrer os commits do arquivo com o teste da chave achou as quatro e
  concordou com o `-S` onde ele já achava. Teste vermelho escrito antes do conserto (título com
  espaços repetidos), sabotagem nos dois sentidos depois.

## 2026-10-02 — a órfã que fechava sem dizer quem a consertou

Publicado como **v2.3.0**.

- Re-sync do `TODO.md` do kit depois dos PRs #196/#197: o plano deu 8 `ORPHAN`, todas de itens
  consertados (`RESOLVED by` no último texto). O `--close-orphans` as fecharia com "O item saiu de
  `TODO.md` em `<HEAD>`" — sem o conserto. Fechei as 8 à mão para citar cada hash; a memória já
  registrava o mesmo trabalho manual com 14 órfãs em 2026-09-25, e o caso inverso (4 órfãs por
  decisão que o `--close-orphans` chamaria de concluídas) em 2026-10-01.
- O script tinha o dado: o commit que removeu o item guarda o texto dele no pai. `last_text()` o lê
  e o plano passa a dizer `fixed by <hash>` ou `no RESOLVED by`; o `--close-orphans` fecha só o que
  foi consertado. Protótipo antes do código: 13/13 casos conhecidos em 1,3 s.
- A sabotagem achou uma regra sem probe (casar pelo título em vez da chave): ganhou o mundo dos
  títulos gêmeos antes do commit.

## 2026-10-01 — a receita de prova que mentia

Publicado como **v2.2.0**.

- O humano pediu para sincronizar o `TODO.md` do kit depois da varredura D15. O plano deu 24
  `UPDATE` e 4 `ORPHAN`. A prova "é só número" pela receita da skill acusou as 24; descontada a
  linha `# título` do `--dump`, sobrou uma (#156) — prova feita à mão, por tentativa. Medida depois
  num espelho já sincronizado, a receita tinha quatro camadas de falso positivo (86 → 59 → 59 → 16
  de 86). A prova saiu da skill e entrou no script: `UPDATE (anchor)` / `UPDATE (text)`.
- As 4 órfãs tinham saído por decisão (`7ee1c3e`), não por conserto. O `--close-orphans` as
  fecharia como concluídas, com o texto "achado fechado". Foram fechadas à mão como `not planned`, cada uma
  com o destino. A tabela passou a dizer isso.
- A sabotagem achou dois probes cegos na primeira versão: o teste roda sem sha (o permalink não
  mudava) e o número "trocado" era acrescentado, não trocado. Os dois foram reescritos e agora mordem.

## 2026-09-26 — a largura que a skill guardava sozinha

Publicado como **v2.0.2**.

- O humano pediu para mergear um PR do kit com o `TODO.md` "em harmonia com a skill". O sensor do
  kit dizia limpo; o `--audit` dizia 42 linhas longas e 6 itens acima do teto. O mesmo `--audit`
  sobre a `main` do kit dava o mesmo — não era o PR. Era a skill: `WRAP = 100` no `todo_format.py`,
  contra `WIDTH_CAP=120` no `check-todo.sh`. Os 100 são mais velhos que a regra do kit; quando o
  kit ganhou a regra, a cópia virou segunda opinião, e o teste da skill (`len(p) <= f.WRAP`)
  concordava consigo mesmo. A skill jurava não carregar cópia do formato e carregava um número.
- A largura passa a ser lida do sensor a cada execução; kit sem ela é recusado, nunca adivinhado.
  Medido: o `--audit` do `TODO.md` do kit foi de `auto=1 manual=6` para `auto=0 manual=0`.
- A sabotagem achou um probe cego: "o nome num comentário não é declaração" passava com a regex
  sem âncora, porque a fixture tinha texto depois do número e nenhuma das duas formas casava.
  Fixture sem esse texto, e o probe morde.
- De carona, um vermelho antigo do `test_todo_issues.py` (`body edit -> 1 update`): a sonda
  editava pela última linha do item, e atribuição se repete. Vermelho pelo motivo errado — o
  espelho estava certo; agora a sonda edita o bloco, que é único.
- Lição de uso, não de código: depois de um PR que desloca linhas de um arquivo ancorado, o plano
  traz `UPDATE` em massa (14 no #170 do kit), e todos eram número de âncora. Normalizar os dígitos
  do `--dump` contra o corpo vivo provou isso antes do `--apply`.

## 2026-09-26 — a regra de âncora do kit, e a cópia que morava fora do repo

Publicado como **v2.0.1**.

- O `test_todo_format.py` tinha 5 casos vermelhos. A hipótese do usuário — "o kit está mudando
  neste momento" — estava certa na causa e errada no tempo: a mudança (ADR 0011, `fb6fb78` +
  `2cf432d`) já estava na `main` do kit, e o `check-todo.sh` do checkout era idêntico ao da
  `origin/main`. Não era trabalho em voo; era a skill defasada.
- O defeito não era só de fixture. `sensor_violations` escrevia o texto em `/tmp`, e a âncora passou
  a ser resolvida contra o repositório do arquivo checado — toda âncora de um `TODO.md` real virava
  "names no file". Sensor que mede uma cópia em outro lugar mede outro arquivo.
- A regra, medida: arquivo **não rastreado** serve (o sensor olha o disco, não o índice); a âncora
  precisa ter forma de caminho (`a:1` não é lida como âncora); e um span entre crases da cabeça do
  item precisa ocorrer no arquivo até 10 linhas da linha ancorada.
