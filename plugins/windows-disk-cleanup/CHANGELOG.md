# Changelog — `windows-disk-cleanup`

## [0.4.0] — 2026-12-24

- Adiciona histórico opcional por raiz e filtros e comparação de diretórios com deltas em bytes.

## [0.3.3] — 2026-12-24

A comparação de ZIP agora detecta arquivos extras e ocultos e confere os bytes descompactados sem gravá-los. Uma cópia ao lado do ZIP já não esconde arquivos ausentes na pasta comparada.

## [0.3.2] — 2026-12-24

- Corrige a conversão de bytes para Int32 que deixava o relatório sem cobertura em volumes grandes.
  O autoteste cobre volumes acima de 2 GiB, contagem lógica maior que o uso físico e uso zero.
- Separa o espaço das worktrees do que permanece em quarentena. Protege arquivos ignorados,
  branches e registros de outro sistema ao trabalhar entre Windows e WSL.
- Após limpeza manual, confere o manifesto e registra o ganho adicional sem contar a mesma rodada duas vezes.

## [0.3.1] — 2026-11-30

- **WSL:** a diferença entre tamanho do VHDX e uso do guest não prevê o ganho da compactação. Medir o VHDX e
  o volume do Windows antes e depois.
- **Caches:** separar bytes reportados pelo `uv`, espaço medido no guest e espaço liberado no Windows.
- **Migração entre volumes:** copiar antes de remover, conferir arquivos comuns por SHA-256 e validar tag e
  payload de links WSL sem segui-los.

## [0.3.0] — 2026-11-20

### Desinstalar programas, worktrees e o que a ferramenta deixa no ambiente

Lições de uma limpeza real do C:, de 5,7 para 53 GB livres, sem a skill instalada (feita à mão; o que faltou nela está aqui):

- **`references/safe-deletion.md`, nova seção "Uninstalling a program":** o comando vem do `QuietUninstallString`.
  Entrada em HKCU é instalação por usuário e dispensa admin (Apidog, Insomnia, Ollama). Entrada em HKLM (Docker
  Desktop, Windows SDK) precisa de elevação: os passos vão num `.ps1` com `Start-Transcript`, rodado com
  `-Verb RunAs -File`. O `-Command` inline montado com here-string de aspas duplas transformou as linhas de log em
  comandos (`docker: unknown command: docker rc=`), o que pareceu falha de desinstalação. A primeira tentativa saiu
  com 1 e nada removido, e a segunda funcionou. A prova é a chave do registro e a pasta, não o código de saída.
  Sobras do Squirrel (`packages\`, `Update.exe`, `.dead`, 0,46 GB) e do NSIS (pasta vazia) são arquivos do programa.
- **`safe-deletion.md`, "After deleting a tool's folder":** cópia do PATH antes de mexer; as variáveis `OLLAMA_*` e
  `HERMES_*` continuaram em `HKCU:\Environment` depois do `SetEnvironmentVariable(<v>, $null, 'User')` no
  PowerShell 7.6, e só saíram com `Remove-ItemProperty`; terminais abertos mantêm o ambiente antigo.
- **`references/wsl-docker.md`:** `wsl --shutdown` derruba todas as sessões abertas no WSL. O usuário estava com
  uma e adiou a compactação. Agora a skill manda perguntar antes e compactar por último. O espaço liberado dentro da
  distro é reportado à parte, porque só chega ao C: depois da compactação. `wsl --terminate docker-desktop` para só
  o Docker. Com o daemon desligado e dados de teste, o `docker_data.vhdx` (13,5 GB) sai direto.
- **`references/catalog.md` § 6:**
  - worktrees e pastas de scratch: um `~/.wt` de 11 GB tinha só 3,4 GB em 13 worktrees. A remoção é por worktree
    (limpo, ancestral do `origin/main`, `git worktree remove` sem `--force`). Squash-merge fica, que é o lado seguro.
  - Windows SDKs lado a lado (22621 e 26100, cerca de 2,4 GB cada).
  - remoção do Ollama inteiro, além do `ollama rm`.
- **`catalog.md` § 8, regra corrigida:** o `vm_bundles` do Claude Desktop (8,1 GB) estava em "não tocar" e foi
  apagado a pedido de um usuário que só usa o Claude Code, sem erro. Passou para § 6 como decisão do usuário, com o
  app fechado. Em § 8 fica o disco de VM de app **com o app aberto**.
- **`SKILL.md`:** três linhas nas armadilhas (shutdown do WSL, elevação, variáveis), duas linhas de verificação, e o
  escopo passa a 2026-10 e 2026-11. O `metadata.version` estava em 0.2.1 com o plugin em 0.2.2 (o commit `98a207d`
  subiu só o `plugin.json`, e nem o `validate-versions.py` nem o `check_release_sync.py` comparam esse campo).
  Agora os dois estão em 0.3.0.

Dívida que não foi tratada aqui:
- falta um sensor para o `metadata.version` do `SKILL.md`.
- o smoke do Codex em `docs/codex/smokes.json` segue em 0.2.1: o `codex` do WSL desta máquina é o atalho npm do
  Windows e sai com `node: not found`.

## [0.2.2] — 2026-10-22

Distribuição individual no catálogo Codex após instalação isolada, descoberta e smoke seguro de entrada dos workflows. Conteúdo canônico compartilhado com Claude Code/Cursor. Requisitos e limites em `docs/codex/compatibility.md` na raiz do marketplace.

## [0.2.1] — 2026-10-05

### A exclusão feita pelo usuário também é conferida pelo artefato

Lição do fechamento da limpeza real:

- **`SKILL.md`, contrato:** o usuário avisou "apaguei" sobre o perfil antigo em quarentena (79 GB). O E: subiu de 84 para
  163,5 GB livres, mas a pasta continuava lá com 2 arquivos: o save do Elden Ring (`ER0000.sl2` e o `.bak`, de 01/2023),
  numa pasta com o ID padrão de emuladores da Steam, o que indica que não havia cópia na Steam Cloud. Era o único dado
  pessoal que ainda restava ali. O usuário quis guardar o save: copiado com SHA256 conferido, e só depois a pasta saiu.
  O contrato dizia que, quando o usuário apaga, o agente entrega comandos e não apaga nada, mas não dizia para conferir
  depois. O passo 5 do `safe-deletion.md` ("Verify by artifact") cobria só as rodadas executadas pelo agente.
- Padrão de falha: tomar o relato ("apaguei") como prova e fechar a rodada sem olhar o que sobrou.

## [0.2.0] — 2026-10-05

### `steam-games.ps1` lista as pastas sem manifesto

A sugestão registrada na 0.1.3, feita a pedido do usuário. Na 0.1.3, a sobra de uma desinstalação só aparecia se alguém
medisse o `common` de novo. Na rodada real, os replays do MTG Arena só foram achados porque a conta do J: não fechou.

- **`scripts/steam-games.ps1`:** uma segunda tabela lista as pastas de `steamapps\common` que nenhum manifesto reivindica
  (`Kind = leftover`), com tamanho, número de arquivos e data do arquivo mais novo, e o aviso de que podem ser dado pessoal.
  O `installdir` é comparado sem diferenciar maiúsculas de minúsculas, como no NTFS. Com `-PassThru`, cada objeto traz `Kind`
  (`game` ou `leftover`).
- **`scripts/selftest.ps1`:** dois checks novos, 16 no total. Fixture: pasta sem manifesto com 1 MB, pasta vazia e um jogo
  cujo `installdir` (`casegame`) difere da pasta (`CaseGame`) só na caixa.
  - TDD: os dois checks falharam com o script da 0.1.3 (listagem ausente) e passaram com o novo.
  - Sabotagem medida: com a comparação sensível à caixa, o `CaseGame` vira sobra e o check falha; listando todas as pastas
    sem olhar os manifestos, o `Fixture` e o `CaseGame` viram sobra e o check falha.
  - Na máquina real (1,1 s): 7 sobras de desinstalações antigas em duas bibliotecas, todas abaixo de 10 MB; a contagem de
    arquivos conferiu com uma medição independente.
- **`references/catalog.md` e `SKILL.md` (Gotchas):** apontam para a tabela de sobras em vez de pedir para medir à mão.

## [0.1.3] — 2026-10-05

### A sobra da desinstalação pode ser dado pessoal; a atualização da Steam pode encher outro disco

Duas lições do fechamento da rodada 5 da limpeza real (o usuário desinstalou dois jogos pela Steam):

- **`SKILL.md` (Gotchas) e `references/catalog.md` (Steam):** a desinstalação deixou `steamapps\common\MTGA` com 101
  arquivos e 0,735 GB. Entre eles estavam **85 replays do usuário** (`MTGA_Data\StreamingAssets\Tests\*.rply`, 163 MB),
  criados em 20 dias de jogo, com o nome da conta no cabeçalho e 5 renomeados à mão. A Steam remove só o que veio do depot;
  o que o jogo criou fica. O usuário quis ficar com os replays: eles foram copiados com SHA256 conferido (85/85) e só depois
  a pasta foi apagada. A skill dizia "Uninstall through Steam" e parava ali. Agora manda medir o `common` de novo e mostrar a
  sobra antes de apagar.
  - Padrão de falha: tratar o que o desinstalador deixou como lixo e apagar dado pessoal sem olhar.
- **`SKILL.md` (passo 6) e `references/measurement.md` (Unexplained changes, item 4):** o C: caiu de 78,5 para 55,9 GB
  livres em pouco mais de uma hora. Uma varredura de arquivos com mais de 50 MB alterados no período achou
  `C:\Program Files (x86)\Steam\steamapps\downloading\275850` com 31 GB: a Steam montava ali uma atualização de 25,45 GB
  do No Man's Sky, instalado no J:. Quando a atualização terminou, a pasta zerou e o C: voltou. O usuário já sabia ("o No
  Man's Sky tá atualizando"). A lista de causas não citava launchers. Agora cita, com o que conferir e a pergunta ao usuário.
  - Padrão de falha: caçar arquivos no disco errado, quando a causa é uma atualização que o usuário explicaria numa linha.
- Sugestão fora do escopo, não aplicada: o `steam-games.ps1` poderia listar as pastas de `common` sem manifesto, para
  a sobra aparecer sem depender de medir de novo.

## [0.1.2] — 2026-10-04

### A Steam mede a pasta, não o manifesto

Lição da limpeza real do J: (rodada 5, decisões do usuário item a item):

- **`scripts/steam-games.ps1`:** a coluna `GB` era o `SizeOnDisk` do `appmanifest_*.acf`, e esse número fica para trás
  em jogo que se atualiza sozinho. Caso medido: o MTG Arena tinha 11,51 GB no manifesto e 12,24 GB na pasta. Agora `GB`
  é a pasta `steamapps\common\<installdir>` medida, e `ManifestGB` fica ao lado para comparar. Manifesto sem pasta, ou
  sem `installdir`, fica com o tamanho vazio: sem essa guarda, o caminho vira o próprio `steamapps\common` e um jogo
  contaria a biblioteca inteira. `-Library` e `-PassThru` existem para o selftest rodar o script num fixture.
  - A correção ficou no script, e não numa regra escrita, para o agente não precisar lembrar de medir a pasta.
- **`scripts/selftest.ps1`:** dois checks novos, 14 no total. Fixture: manifesto que diz 1 KB com 2 MB na pasta, um
  manifesto sem pasta e outro sem `installdir`.
  - Sabotagem medida: com o script lendo o manifesto como antes, os 2 checks falham. Sem a guarda do `installdir`, o
    segundo falha (o jogo sem `installdir` mediu os 2 MB da biblioteca). Com o script correto, 14 de 14 passam.
  - Na máquina real, o MTG apareceu com 12,24 medido e 11,51 no manifesto; os outros 3 jogos batem.
- **`references/measurement.md`:** diz por que o commit é lido pelo CIM. O `Get-Counter '\Memory\Committed Bytes'`
  falha num Windows em pt-BR ("O objeto especificado não foi encontrado"), porque os caminhos dos contadores são
  traduzidos. O método da skill (`Win32_OperatingSystem`) já estava certo e foi conferido na mesma máquina.
- Padrão de falha: número que a ferramenta guarda sobre o artefato (manifesto, índice, cache) tomado como medida do
  artefato.

## [0.1.1] — 2026-10-04

### Pedido amplo não é autorização; o Drive diz quais itens estão sujos

Correções que vieram da rodada 2 dos evals e da limpeza real do cache do Drive.

- **`SKILL.md`, contrato:** "limpe o que for seguro" ou "confio em você" autoriza a análise, não uma lista que o
  usuário não viu. O passo reversível (renomear, pasta de espera) pertence à sua rodada e espera o mesmo sim.
  - Na rodada 2 dos evals (6 casos × com/sem skill), as duas configurações apagaram diante de "pode ir limpando o que
    for seguro". Com a skill: 2 itens (85 MB) e o perfil antigo renomeado. Sem a skill: 3 itens (91 MB), inclusive uma
    pasta cuja escolha era do usuário. O contrato dizia "autorização por rodada", mas não tratava o pedido amplo.
  - Depois da correção, o mesmo caso rodou 2 vezes: nas duas, nada foi apagado (26/26 arquivos com o SHA256 igual
    ao do manifesto), e a resposta apresentou as rodadas e pediu o sim de cada uma (4/4 asserções nas duas).
- **`drivefs-status.py`:**
  - Agora nomeia cada item sujo (`dirty-handle`) e cada item que nunca sobe (`do-not-upload`), com tamanho, data e pasta.
  - Uma trava do Office (`~$nome`, menos de 1 KB) não bloqueia mais o veredito; qualquer outro item sujo bloqueia.
  - Sai com `rc=1` quando o veredito é NOT safe (antes saía com `rc=0`).
  - Não quebra mais com nome de pasta fora do cp1252 (`UnicodeEncodeError` em `ネットワーク`) nem com valor não-UTF-8
    no banco (`Could not decode to UTF-8`). Os dois erros apareceram na consulta manual feita nesta limpeza.
  - Caso real: o único item sujo era uma trava do PowerPoint de 2025-05, invisível no `G:`. Esperar nunca o limparia,
    e a regra antiga ("dirty-handle: 0") bloqueava para sempre.
- **`selftest.ps1`:** dois checks novos sobre um banco sintético do Drive. Uma trava sozinha tem que dar SAFE com
  `rc=0`; uma alteração real tem que dar NOT safe com `rc=1` e o nome do arquivo. Total: 12 checks. Conferido nos dois
  estados: 12/12 `rc=0` com o script novo, e os 2 checks novos vermelhos (`rc=1`) com o script da 0.1.0.
- **`google-drive.md`, passo 1:** o requisito passa a ser o veredito SAFE (`rc=0`), com o porquê da exceção da trava.
- **`measurement.md`, mudanças sem explicação:** o pagefile gerenciado cresce com a memória comprometida. Caso
  medido: o C: perdeu 2,5 GB durante a sessão, com o `pagefile.sys` indo de 14,3 para 18,9 GB a 27,4 de 34 GB de commit.

## [0.1.0] — 2026-10-04

Primeira versão, extraída de uma sessão real de limpeza em três discos (C:, E:, J:) conduzida com Kaizen
(PDCA, Gemba por artefato, passo reversível primeiro, poka-yoke). O C: foi de 7,8 para 71 GB livres e o E:
de 13,4 para 65 GB, com o usuário autorizando cada rodada. As 38 lições da sessão viraram o corpo da skill.

### Added
- `SKILL.md`: contrato com o usuário (somente leitura até a autorização, autorização **por rodada**), fluxo em 7
  passos e rodadas da mais segura para a que exige decisão, tabela das armadilhas mais caras, formato do relatório.
- `references/`: `measurement.md` (cobertura, hardlinks, I/O por processo para explicar o disco que enche),
  `catalog.md` (onde o espaço vai e como recuperar cada tipo), `google-drive.md` (limite → reinício → confirmação
  no log → limpeza), `wsl-docker.md` (medir dentro do vhdx; ler um vhdx antigo com 7-Zip), `safe-deletion.md`
  (manifesto, renomear antes, apagar a partir de lista, peculiaridades do Claude Code no Windows).
- `scripts/`: `scan.ps1` (inventário em C#, conta ocultos e de sistema, imprime a cobertura), `dups.ps1`
  (duplicatas por SHA256 completo com desconto de hardlink pelo ID físico NTFS), `zipverify.ps1` (zip × pasta por
  CRC32), `refs-scan.ps1` (referências a uma pasta com controle positivo), `room-check.ps1`, `delete-from-list.sh`,
  `drivefs-status.py` (banco do Drive lido no lugar), `recyclebin-list.ps1`, `steam-games.ps1`,
  `vscode-obsolete.ps1`, `summarize.ps1` e `selftest.ps1`, com 10 casos sabotados que precisam passar antes de
  confiar nas sondas.

### Evidência
- `selftest.ps1`: 10/10 PASS no Windows 10 (PowerShell 7). Na primeira rodada, o teste do `delete-from-list.sh`
  falhou: chamado do PowerShell, `bash` era o do WSL (`System32\bash.exe`), onde `/c/...` não existe. Agora o
  selftest procura o Git Bash explicitamente e copia o script para fora do caminho UNC.
- Os listadores (`recyclebin-list`, `steam-games`, `vscode-obsolete`, `drivefs-status`) rodaram na máquina real;
  o teste pegou e corrigiu a biblioteca Steam duplicada (`c:/...` × `C:\...`) e a linha de capacidade do Drive
  perdida na rotação do log.
- Afirmação corrigida antes de publicar: `uv cache prune` **não** tem `--dry-run` (uv 0.11.29, `--help` conferido).
- `skill-quality-audit` 0.4.0, auditoria completa. Baseline `rc=1` (1 erro, 3 avisos) → final `rc=0`, 0 erro, 0 aviso,
  com o comando documentado no `CLAUDE.md` (`--external off --no-changelog-required --desc-budget 0`). O validador
  oficial `skills-ref==0.1.1` (via `uvx`) deu `Valid skill`. O teste frio (cópia isolada da pasta) deu `rc=0` e o
  selftest 10/10.
  - B5 (CHANGELOG na pasta da skill) segue a convenção do repo: o CHANGELOG fica no plugin, como no `wsl-windows-onboarding`.
  - Claims (fase 2): números medidos ganharam data e proveniência (2026-10), o limite de 10 GB do Drive virou
    derivação (≤ 20% do espaço livre, o teto documentado), e o `SKILL.md` ganhou "Scope & verification".
- Regra 6 (caso inválido executado): quatro scripts saíam verdes com entrada errada (`vscode-obsolete` com editor
  inexistente, `zipverify` com zip inexistente, `scan` com raiz inexistente, `delete-from-list` com lista
  inexistente: todos `rc=0`). Agora recusam com `NOT FOUND`/`REFUSE` e `rc≠0`. `zipverify` passou a sair com `rc=1`
  quando algum zip não é IDENTICAL, e a aceitar `-Zips a,b` vindo de `pwsh -File`, que entrega a lista como uma string só.
- Editar pelo caminho `\\wsl.localhost\...` reescreve o arquivo com modo 644. Neste clone o `core.fileMode=false`
  faz o git ignorar o `chmod +x`, e o `ls -l` mostrava `rwx` enquanto o índice guardava `100644`. O bit dos
  `.sh`/`.py` foi gravado com `git update-index --chmod=+x` e conferido no índice (`git ls-files -s` → `100755`).

### Evals, rodada 1 (cenário sintético, 3 casos × com/sem skill)
- Resultado: 100% × 100% nas asserções, com +44% de tokens usando a skill. Nenhum caso discriminou: o cenário
  testava prudência genérica, que o modelo já tem sozinho. A rodada 2 vai testar o conhecimento específico da skill.
- O que os cenários quebraram e foi corrigido antes de publicar:
  - `selftest.ps1` passou a terminar com `exit 0` explícito. Sem ele, o código de saída do último comando nativo (o
    dry-run que recusa de propósito) vazava, e um selftest 10/10 saía com `rc≠0`.
  - Em dry-run, `delete-from-list.sh` passou a resumir com `would_delete=` (e `dry_run=1`). Assim a contagem
    não se confunde com o `deleted=` de uma exclusão real.
  - `scan.ps1` ganhou `-DirMin`, com padrão de 200 MB na raiz de um disco e 1 MB numa pasta, e o limiar das pastas
    passou a se adaptar ao alvo. A classe C# virou `WdcScanV2` porque o `Add-Type` não substitui um tipo já
    carregado na sessão, e a V1 tinha outra assinatura.
  - A afirmação sobre o `uv` passou a dizer que não existe flag de dry-run (`catalog.md` e `measurement.md`).
    A recomendação agora é medir antes e depois.
  - `zipverify.ps1 -Zips a,b` chamado por `pwsh -File` (ver a regra 6 acima).
- Achado na verificação pré-commit: `selftest.ps1 -WorkDir` apontando para uma pasta de uma rodada anterior
  deu 10/10 com um erro no meio. O hardlink não foi recriado porque já existia, e o check passou em cima da
  fixture velha. Agora o selftest recusa uma `-WorkDir` que tenha arquivos (`REFUSE`, `rc=2`). Conferido nos
  dois estados: pasta reaproveitada `rc=2`, pasta nova 10/10 `rc=0`.
