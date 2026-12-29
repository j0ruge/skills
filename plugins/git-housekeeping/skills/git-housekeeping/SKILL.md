---
name: git-housekeeping
description: "Safely deletes merged git branches (local and remote) and their worktrees, and clears session scratch folders (old handoffs, temp dirs). A read-only scan proves each merge and each folder's other copy; only the approved plan runs, with sha leases, a quarantine and confirmations. Triggers — merged branches, branch cleanup, stale worktrees, git housekeeping, prune branches, old handoffs, scratch folders."
metadata:
  version: 0.13.2
---

# git-housekeeping

Apaga as branches que já foram mergeadas, locais e no remoto, e os worktrees delas, sem perder
trabalho. Quem decide é o dado: um script que só lê prova cada merge, e outro só apaga o que o
usuário aprovou, provando de novo na hora. Um segundo fluxo, com prova e confirmação próprias, limpa
as pastas de rascunho que não são worktree (seção *Pastas de rascunho*).

## Armadilhas

O que faz a limpeza feita à mão perder trabalho, e que os scripts já tratam. Os quatro últimos itens
foram medidos no git 2.43.0 em 2026-10-20, num repo descartável.

- `git branch --merged` não vê squash merge, e `-D` numa branch squash-mergeada apaga junto o commit
  que entrou depois do merge.
- Apagar no remoto a branch que é gatilho de deploy (`on.push.branches`) ou head de PR aberto quebra
  o deploy ou fecha o PR.
- O plano editado à mão para aprovar só parte dele falha calado: um filtro que não casa (o tipo
  gravado é `local-branch`, não `branch`) dá `nada a apagar neste escopo` com rc 0, igual a um
  plano vazio (medido em 2026-10-24). O `--only` recusa o nome que não casa com rc 2.
- `git worktree remove`, sem `--force`, apaga os arquivos ignorados (`.env.local`, `node_modules/`)
  com rc 0, sem aviso. O apply move antes os `sem outra cópia` para a quarentena (passo 7).
- `git worktree add -b X <wt> origin/main` deixa `X` rastreando a `main`, e o fast-forward publicado
  (`push origin HEAD:main`) deixa a ponta num commit da `main`, como a de uma branch nunca usada.
  Quem os separa é o reflog local: com commits feitos nela, todos na default, a branch sai (evidência `reflog`). Medido em
  2026-10-25: quatro `retrofit-*` ficavam presas como se fossem a branch default. O rebase sobre o
  `origin/main` antes do push deixa no reflog os commits de antes, fora da default: eles provam por
  patch-id (`git cherry <default> <sha>` só com `-`, evidência `reflog+patch-id`). O amend que mudou o
  conteúdo dá `+` e não se prova (medido em 2026-12-04, em 5 branches rebaseadas ou emendadas antes do push: 2 provaram assim).
- A branch local sem upstream cujos commits entraram na default por cherry-pick tem a ponta fora da
  default, e saía em `FICA` como `trabalho só local`. O mesmo `git cherry <default> <ponta>` só com
  `-` a tira com a evidência `patch-id`. Medido em 2026-12-16: uma branch assim foi apagada à mão,
  sem a reconferência do apply. Vale também para a que rastreia a própria default (o
  `worktree add -b X <wt> origin/main`): em 2026-12-18, um ramo de lote levado por cherry-pick ficava
  em `FICA` como `não mergeada`, com o worktree junto.
- No WSL, o git do Linux não resolve o caminho `J:/...` que o git do Windows grava no worktree de
  um repo em `/mnt/<letra>`, e lista o worktree como `prunable` com a pasta viva. Esse worktree
  fica em `FICA` (`caminho do Windows`): limpe-o pelo `git.exe`. Sem a regra, em 2026-12-16, o
  prune tirava o registro de uma pasta viva e a branch dela saía junto.
- O `.venv` que é symlink para o do checkout aparece entre os ignorados sem a barra final, porque
  para o git o link é arquivo. O `git worktree remove` apaga só o link, e o destino fica: medido em
  2026-10-26 em 5 worktrees, com um processo rodando do `.venv` do checkout. O
  relatório marca o link (`.venv → <destino> (link: só o link sai)`).
- Os ignorados de um worktree misturam cache com o que só existe ali: em 2026-11-02, um worktree
  levava 16, entre eles 11 caches ou venv e 3 mocks iguais aos do checkout, e os
  rascunhos `.superpowers/` só existiam ali. O relatório os separa em `sem outra cópia`, `igual no
  principal` (byte a byte; pasta só até `TETO_ARQUIVOS` e `TETO_BYTES` de `housekeeping.py`) e
  `regeneráveis` (`REGENERAVEIS`, `*.egg-info`, venv pelo `pyvenv.cfg`, `bin/` e `obj/` com
  `*.csproj`, `*.fsproj` ou `*.vbproj` na pasta-mãe, `.godot/` com `project.godot` na pasta-mãe,
  e o link). Sem essa regra, em 2026-11-15, de 8 a 12 `bin/` e `obj/` de .NET por worktree
  enterravam o único log sem cópia.
- `%(upstream:track)` não diz `[gone]` enquanto a ref remote-tracking velha existe. O "sumiu do
  remoto" só sai confiável do `git ls-remote`.
- `git remote get-url` aplica o `insteadOf`. O `owner/repo` do GitHub sai da URL crua
  (`git config --get remote.<r>.url`).
- `git push --porcelain` com pre-push que recusa não imprime linha de ref nenhuma. A ausência da
  linha é o sinal.
- A config do usuário muda o git "padrão": com `fetch.prune`/`fetch.pruneTags`, um `git fetch` comum
  apaga a ref órfã e as tags locais; com `status.showUntrackedFiles=no`, o `git status` não mostra o
  arquivo não rastreado, e o `git worktree remove` o apaga. Os scripts passam os flags explícitos
  (`--no-prune --no-prune-tags`, `--untracked-files=normal`).

## O que a limpeza libera de verdade

Diga ao usuário antes de prometer disco: **apagar uma branch libera quase nada.** A ref tem bytes, e
os objetos só saem com `gc` depois que o reflog expira. O espaço sai dos **worktrees** que vão
embora, menos o arquivo com hardlink para fora deles (o `node_modules` ligado ao cache do gerenciador
de pacotes), que o relatório não soma. Ele mostra os dois números separados. A pasta de rascunho que sai
vai para a quarentena, e o disco só libera no `--purge`. O mesmo vale para os ignorados
`sem outra cópia` do worktree que sai.

## Os scripts

`SCRIPTS` é a pasta `scripts/` ao lado deste arquivo (o Claude Code mostra a pasta da skill ao
carregá-la, em "Base directory for this skill"). Precisam de Python 3.9+ (só stdlib; o código usa
`str.removeprefix`), git 2.31+ (`rev-parse --path-format=absolute`) e, para provar squash merge, o
`gh` autenticado. As regras de classificação moram em `housekeeping.py`, que as duas CLIs importam:
o `apply_plan.py` reclassifica com o mesmo código que gerou o plano. As das pastas de rascunho moram
em `scratch.py`, da mesma forma.

| Script | O que faz | rc |
|---|---|---|
| `analyze.py --repo <repo> --remote origin --plan <arquivo>` | `git fetch` (sem prune), consulta o remoto e o gh, grava o plano e imprime o relatório. Não apaga nada. | 0 ok; 2 remoto que não responde, repo inválido ou plano dentro do repo |
| `analyze.py --scan <pasta>` | Uma linha por repo da pasta. Sem rede, sem plano, sem escrever nada. | 0 |
| `apply_plan.py --plan <arquivo> --scope local\|remote [--only <nome>]... [--dry-run]` | Reclassifica cada item `delete` do escopo com os fatos de agora e apaga o que ainda passa. Do worktree, move antes para a quarentena os ignorados `sem outra cópia`. O `--only` restringe aos nomes aprovados, e só ele tira um worktree `SAI SÓ A PEDIDO`. | 0 tudo feito; 1 algo recusado; 2 plano inválido ou `--only` fora do plano |
| `scratch_scan.py --root <pasta> --repo <repo>... --plan <arquivo>` | Classifica cada entrada da pasta de rascunho, grava o plano e imprime o relatório. Não move nada. | 0 ok; 2 raiz inválida, plano dentro dela ou `--repo` que não é repo |
| `scratch_apply.py --plan <arquivo> [--only <nome>]... [--dry-run]` | Reconfere e move para a quarentena o que sai; o handoff só com `--only`. | 0 tudo feito; 1 algo recusado; 2 plano inválido ou `--only` fora do que pode sair |
| `scratch_apply.py --purge --root <pasta> --older-than <dias> [--dry-run]` | Apaga os lotes da quarentena mais velhos que isso (`<dias>` aceita fração) e lista a origem e o motivo de cada item. É o único passo sem volta. | 0 |

## Fluxo (um repo)

1. **Analisar.** Grave o plano **fora do repo**: no Claude Code, no scratchpad da sessão; fora dele,
   numa pasta temporária. Dentro do repo, o plano sujaria a árvore, e o script recusa com rc 2.

   ```bash
   python3 "$SCRIPTS/analyze.py" --repo <repo> --remote origin --plan <scratchpad>/plano.json
   ```

   rc 2: mostre o erro e pare. Sem o remoto não há prova, e um plano com dado velho é pior que nenhum.

2. **Mostrar o relatório inteiro**: os grupos (`SAI`, `NÃO PROVADO`, `FICA` e, quando houver,
   `SAI SÓ A PEDIDO`) e o disco. Não resuma o que fica: é ali que o usuário vê o que a skill não vai
   apagar, e por quê. Do worktree que sai, leia em voz alta os ignorados `sem outra cópia`,
   sobretudo os marcados com ⚠ (`.env*`): são o que se perde de fato. Os outros dois grupos basta
   citar. O apply move os `sem outra cópia` para a quarentena antes de remover o worktree (passo 7).
   Cite só o nome; nunca abra nem imprima o conteúdo. A pasta vem com os arquivos e o tamanho
   (`.superpowers/ (44 arquivos, 816 KB)`): diga os dois, porque o nome não mostra o que ela guarda.
   Em 2026-11-15, uma limpeza foi autorizada pensando num rascunho, e a pasta levava 44.

3. **1ª confirmação: o local** (branches locais, worktrees e refs remote-tracking). Pergunte com a
   lista na frente do usuário. Se ele aprovar só parte, passe um `--only <nome>` por item aprovado
   nos passos 4 e 6, com o nome que o relatório mostra (a branch, ou o caminho do worktree), e rode
   antes com `--dry-run`. Nunca edite o plano à mão. A ref remote-tracking vai pelo nome da branch,
   sem o `origin/` do relatório, e esse `--only` leva a branch local e a ref juntas: o
   `--only origin/<b>` sai com rc 2 (medido em 2026-10-25).

4. **Apagar o local:**

   ```bash
   python3 "$SCRIPTS/apply_plan.py" --plan <scratchpad>/plano.json --scope local
   ```

5. **2ª confirmação: o remoto.** Mostre de novo a lista das branches remotas que saem, com o autor do
   último commit de cada uma: apagar no remoto mexe com quem usa o repo.

6. **Apagar o remoto:** o mesmo comando com `--scope remote`.

7. **Provar.** Rode o `analyze.py` de novo, com outro `--plan`: o grupo `SAI` tem de vir vazio (ou
   só com o que foi recusado). Mostre o disco antes e depois e as linhas `desfazer:` que o
   `apply_plan.py` imprimiu. Um item do `SAI` que o 1º plano não tinha vem do repo que andou entre
   as duas análises (um PR mergeado no meio). Ele não é recusa nem falha do apply: mostre-o e peça
   uma confirmação nova, porque a dos passos 3 e 5 não o cobre. Em 2026-11-03,
   outra sessão mergeou dois PRs no meio, e os dois ramos apareceram aí.

   Mostre também cada linha `quarentena: <origem> → <destino>`. Os ignorados `sem outra cópia` do
   worktree ficam em `<pasta-mãe>/.housekeeping-lixeira/<data>/itens/<worktree>/`, num lote que o
   `scratch_apply.py --purge` reconhece. Quem citava um desses arquivos pelo caminho antigo (um
   handoff, um log de outro repo) fica com a citação quebrada: o script não procura essas citações.
   Diga ao usuário o caminho novo, e não edite o texto dele. Em 2026-11-23, o `.superpowers/` de um
   worktree foi copiado à mão para a quarentena, e duas citações dele em outro repo quebraram.

Confirmação negada no passo 3: pare tudo. Negada no passo 5: o local fica feito e o remoto não.

**Autorização dada na própria mensagem.** "Pode apagar o local sem perguntar" é a confirmação do
passo 3: mostre o relatório e siga. Ela não cobre o passo 5. "Do remoto, só me mostra" quer dizer
parar no passo 5 com a lista.

**Só a pasta, a branch fica.** O worktree de uma branch que fica (PR aberto, não mergeada) vai para
`SAI SÓ A PEDIDO` quando nada dele existe só ali: árvore limpa, ponta contida na branch do remoto e
ignorados só regeneráveis ou iguais no principal. Ele sai só quando o usuário pede aquela pasta, com
`--only <caminho>` no passo 4: sem o pedido, é ali que o PR recebe os ajustes. A branch e o PR
ficam, e o `desfazer:` traz a pasta de volta. Um commit só ali ou um ignorado sem outra cópia (um
`.env`) a deixa em `FICA`, com o motivo. Até a 0.8.0 ela herdava o `FICA` da branch, e em
2026-11-18 a pasta de um PR aberto, já publicada, só saiu à mão, sem a reconferência do apply.

## Quando o apply recusa

rc 1 é um resultado, e não um erro a contornar. Cada `recusado:` diz o que mudou desde o plano: a
ponta andou, o worktree sujou, apareceu PR aberto, o pre-push barrou. Mostre a linha ao usuário. Não
apague o item por outro caminho (`git branch -D`, `git push --delete`, `--force`, `--no-verify`):
a recusa existe porque a prova caiu, e o outro caminho apaga sem prova. Se o usuário quiser o item
fora mesmo assim, rode o `analyze.py` de novo e mostre o motivo novo antes.

## Como ler um "não provado"

| Motivo no relatório | O que quer dizer | O que o usuário pode fazer |
|---|---|---|
| `a ponta andou depois do merge: N commit(s) depois` | Há commit na branch que não está na default. | Abrir PR com o que sobrou, ou decidir que é descartável. |
| `PR #N mergeado na staging, não na main (o commit do merge, <sha>, não está nela)` | O merge foi noutra branch, e nem o commit dele nem a ponta estão na default. Com a ponta do PR, basta um deles estar nela para a branch sair. | Esperar a promoção para a default. Se ela foi por squash, o sha mudou: conferir o conteúdo. |
| `a ponta é um commit da main: branch nunca usada, ou fast-forward sem PR` | Não dá para distinguir branch recém-criada de merge fast-forward. Na branch local, o reflog distingue: com commits feitos nela, todos na main (ou iguais por patch-id), ela sai; aqui chega a nunca usada. | Apagar à mão, se ele souber qual é. |
| `a ponta é um commit da main, mas o reflog guarda N commit(s) … sem igual por patch-id (…)` | Um amend, reset ou rebase deixou para trás um commit cujo conteúdo não está na main. O motivo dá os shas. | Comparar o antigo com o publicado (o commit de mesmo assunto na main, ou a ponta da branch), na raiz do repo: `git diff <sha> <publicado> -- $(git diff-tree --no-commit-id --name-only -r <sha>)`. A linha `-` que o `git show <sha>` acrescenta é o que falta na main; a `+` pode vir de outro commit, e por isso o `--stat` não basta. Se o que falta é descartável, apagar à mão. |
| `sem prova por PR (...)` | Sem `gh` (ou remoto fora do GitHub), o squash não se prova. | `gh auth login` e analisar de novo. |
| `o PR aberto não pode ser conferido (...)` | Sem `gh`, nenhuma branch remota sai, nem a mergeada: apagá-la fecharia um PR aberto. | `gh auth login` e analisar de novo; a local mergeada sai assim mesmo. |
| `esta ref é o único ponteiro local para esses commits` | O remoto apagou a branch sem merge, e o `fetch --prune` apagaria a última cópia. | Criar uma branch na ponta (`git branch <nome> <sha>`), se o trabalho importa. |

## Proteções

Ficam sempre: a branch default, a branch atual, `main`, `master`, `develop`, `staging`,
`production`, `release/*`, as citadas em `branches:` de algum workflow, as que são head ou base de
PR aberto (sem `gh` para conferir, nenhuma remota sai), a branch de um rebase em andamento, e as do
padrão local do usuário. Também fica o worktree onde a sessão está (o diretório atual), o que tem
rebase, merge, bisect, cherry-pick ou revert parado, o que ganhou arquivo ignorado novo depois do
plano, e o que tem um processo com o diretório atual lá dentro. No Linux, a verificação usa `/proc`. No Windows, instale `psutil` no Python que executa os
scripts (`py -3.13 -m pip install --user psutil` se usar o 3.13). A análise e a aplicação conferem o
diretório atual dos processos visíveis. Sem leitura disponível, mantenha as pastas. Revise também
editores abertos fora da pasta, processos sem permissão e sessões do outro sistema. Execute o Git
no sistema dono do caminho. Um registro Linux marcado como removível no Windows pode estar vivo.
Em outros sistemas sem `/proc`, o relatório avisa que a conferência não ocorreu. O padrão local:

```bash
git config --add housekeeping.protect 'deploy/*'
```

## Varredura de vários repos

Para "quais repos têm mais branch velha", rode `analyze.py --scan <pasta>` e mostre a tabela. Ela
usa o último fetch de cada repo (a data aparece na linha) e conta só o merge commit como prova. Daí
ofereça o fluxo completo no repo que o usuário escolher, um por vez.

## Pastas de rascunho

Para o que não é worktree numa pasta como `~/.wt` (handoffs, `tmp.*`, rascunhos de missão, estudos),
quando o usuário pede para limpá-la. É uma etapa à parte, depois do fluxo das branches, com
confirmação própria. Aqui não há merge para provar: a entrada sai quando tudo o que ela guarda tem
outra cópia ou se recria, e fica quando algo vivo a cita, quando é recente ou quando tem um processo
dentro. As regras, cada uma com o caso que a criou, a leitura dos handoffs e a quarentena estão em
`references/pastas-de-rascunho.md`. Leia a reference antes do passo 3.

1. **Analisar.** Passe cada repo de onde vêm os handoffs da pasta, depois de um `git fetch` em cada
   um (o scan não faz fetch). Grave o plano fora da raiz: dentro dela, o scan recusa com rc 2.

   ```bash
   python3 "$SCRIPTS/scratch_scan.py" --root ~/.wt --repo <repo> --repo <outro> --plan <scratchpad>/rascunho.json
   ```

   Uma linha `aviso:` abaixo do cabeçalho quer dizer que o remoto andou depois do fetch, e as refs
   que ela nomeia não provaram nada: rode o `git fetch` e o scan de novo antes do passo 2.

2. **Mostrar o relatório.** Mostre `SAI` e `SAI SE A LEITURA CONFIRMAR` inteiros, cada item com o
   tamanho e o motivo. `NÃO PROVADO` e `FICA` podem passar de cem itens. Agrupe-os pelo motivo, com a
   contagem e os nomes, e mostre-os inteiros se o usuário pedir.
3. **Ler os handoffs.** O script confere o que é mecânico: os shas na default, os PRs fechados, os
   anexos com outra cópia. Se as pendências foram cumpridas é julgamento. Leia o `HANDOFF.md` de cada
   item do grupo da leitura e mostre o veredito com a frase que o sustenta. A pendência que só existe
   no handoff o segura.
4. **Confirmar.** Uma confirmação, com a lista do que sai e os handoffs que a leitura liberou.
5. **Mover.** `scratch_apply.py --plan <plano>` move o grupo `SAI`; passe um `--only <nome>` por item,
   se a aprovação for parcial, e um `--only` por handoff liberado. Rode antes com `--dry-run`. Tudo
   vai para `<raiz>/.housekeeping-lixeira/<data>/`, e cada item imprime um `desfazer:`. A recusa
   segue a regra de *Quando o apply recusa*: não mova o item à mão (`mv`, `rm`).
6. **Provar.** Rode o scan de novo, com outro `--plan`, e mostre os `desfazer:`. Diga que o disco não
   liberou nada: a quarentena ocupa o mesmo espaço até o `--purge`, que só roda quando o usuário
   pede, depois de um `--dry-run` e de uma confirmação só para ele.

## Desfazer

Cada item apagado deixa uma linha `desfazer:` (`git branch <b> <sha>`,
`git push origin <sha>:refs/heads/<b>`, `git worktree add <path> <b>`), impressas do último item
apagado ao primeiro. Rode-as nessa ordem: o worktree só volta depois da branch dele. Elas funcionam
enquanto o `gc` não levar os objetos, e por isso esta skill nunca roda `gc` nem `reflog expire`. O
worktree volta sem os ignorados regeneráveis. Os `sem outra cópia` voltam da quarentena pelas linhas
`mv -n -T <destino> <origem>`, impressas depois do `git worktree add`.

## Manutenção

`tests/` roda com `python3 -m unittest discover -s tests` (remoto bare e `gh` falso, sem rede).
`assets/trigger-evals.json` é o eval set de gatilho da description, no formato do otimizador da
`skill-creator`: rode-o quando a description mudar.
