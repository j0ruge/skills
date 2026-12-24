---
name: retrofit-watch
description: "Stop hook that notices when one of our skills (j0ruge/skills marketplace or a git-tracked project skill) or one of our kits (sdd) did real work in the session and asks Claude for an evidence-backed retro: /retrofit-skill for a skill, a TODO.md finding for a kit. Headless sessions (sdd run phases) are queued outside the repo for a later retro. Triggers — skill retro, retrofit-watch, session lessons, skill pitfalls, sdd kit lessons, pending retros."
license: MIT
compatibility: Claude Code 2.1.163+ (Stop additionalContext); testado na 2.1.283 em 2026-09-30. Hook em Python 3, só biblioteca padrão, e git no PATH.
metadata:
  author: JorUge
  version: "0.7.0"
---

## Codex

No Codex, siga apenas esta seção. O hook Stop em `scripts/codex_retrofit_watch.py`
lê o turno atual no histórico local e sugere revisão após cinco chamadas de
ferramentas ou uma falha associada ao turno com uso de skill da loja.
Revise o hook no cliente antes de habilitá-lo. Para uma revisão manual,
use `$retrofit-watch:retrofit-watch <plugin>`. Identifique a evidência,
a causa, a correção repetível e o teste. Omita segredos. Se houver lição
útil, proponha `$retrofit-skill:retrofit-skill <plugin>` e aguarde autorização.
Não publique automaticamente nem processe filas Claude.

# retrofit-watch

Sem este plugin, a melhoria de uma skill depende de alguém lembrar, no fim da sessão, de
pedir a análise e o `/retrofit-skill`. Com ele, um **Stop hook** percebe que uma skill nossa
trabalhou e pede ao Claude a retro dela ali mesmo, enquanto a evidência ainda está no contexto.
Há dois modos. No modo manual, o padrão, o Claude pergunta se roda o
`/retrofit-skill:retrofit-skill <alvo>` quando há lição, e basta um "sim". No modo autônomo, um
revisor independente confere a lição, um executor faz o retrofit num worktree, e uma porta
determinística publica ou segura o resultado (seção *Modo autônomo*).

O hook não edita nada, não commita e não roda o retrofit. Ele só pede a retro. No modo manual, o
retrofit continua exigindo a sua confirmação.

## Como o hook decide

1. **Detecta a skill.** Em cada Stop, lê só as linhas novas do transcript. A carga de uma skill
   deixa uma entrada `isMeta` com `Base directory for this skill: <path>`, tanto quando o
   Claude chama a skill quanto quando você digita `/skill`. Plugin só de comandos é
   reconhecido pelo nome `plugin:comando`. Um **kit** (padrão `sdd`) é reconhecido pelo prefixo:
   o comando `/sdd-*`, o subagente `sdd-*` e o binário `sdd` chamado no Bash (no início do
   comando ou depois de `;`, `&`, `|`, `(`; `grep sdd arquivo` não conta).
2. **Classifica o dono** pelo `realpath` do path:

   | Origem | Modo | Argumento do retrofit |
   |---|---|---|
   | cache ou clone do `chewiesoft-marketplace` (j0ruge/skills), inclusive por symlink e worktree | full | o **nome do plugin** (`codereview:coderabbit-pr` → `codereview`) |
   | skill rastreada no git de um repo cujo `origin` é de `j0ruge`, `chewiesoft` ou de um dono em `owners` na config | lean | o nome da skill |
   | kit: o binário no `PATH` (por `realpath`, então o symlink de `~/.hermes/bin` vale) cai num repo cujo `origin` é nosso | kit | nenhum: a lição vai para o `TODO.md` do repo do kit, ou o do worktree ligado onde a missão roda |
   | `skills-lock.json`, `.agents/skills`, `~/.agents`, `~/.hermes`, outro marketplace, origin de terceiro, fora do git | ignora | — |

   Ficam sempre de fora `retrofit-skill`, `retrofit-watch` e a família `skill-quality-audit`.
3. **Conta os sinais** desde a carga, para a skill vigiada carregada por último:
   - **trabalho:** chamadas de ferramenta;
   - **atrito:** erro de ferramenta, interrupção, prompt seu com cara de correção ("não…",
     "errado", "na verdade", "de novo"), ou o próprio Claude narrando que a realidade não bate
     com a instrução ("não existe", "em vez de", "not in the expected location"). Este último é o
     pitfall contornado **sem** erro de ferramenta.
4. **Adia** quando o turno terminou esperando você (pergunta, `AskUserQuestion`,
   `ExitPlanMode`, plan mode).
5. **Pede a retro:**
   - na 1ª vez, com atrito ≥ 1, ou com trabalho ≥ 5 se não houve atrito;
   - na 2ª vez, com atrito ≥ 2 desde a anterior;
   - **no máximo 2 retros por skill por sessão**, e várias skills entram num pedido só.

   O pedido chega ao Claude como "Stop hook feedback" e a você como um aviso de uma linha.
6. **Cala:**
   - numa continuação que o próprio Stop hook pediu (`stop_hook_active`);
   - depois que o `/retrofit-skill` rodou para aquela skill.
7. **Em sessão desassistida** (`claude -p`, fase do `sdd run`, cron) **não devolve nada à
   sessão**: um turno a mais seria pago e poria um escritor a mais no checkout da fase. Com atrito
   ≥ 1, grava uma linha em `${CLAUDE_PLUGIN_DATA}/queue.jsonl`, fora de qualquer repo, com
   sessão, transcript, repo, a fase (`sdd:REVIEW:<sid8>`, do `GIT_REFLOG_ACTION`) e as contagens.
   Trabalho sem atrito não entra. Ao abrir uma sessão interativa, um aviso de uma linha (só para
   você, fora do contexto) diz quantas retros estão pendentes. O `"entrypoint":"cli"` do transcript
   vence o ambiente: com ele, a sessão recebe a retro ao vivo em vez de ir para a fila.

## Quando a retro for pedida (ou sob demanda)

Ao fazer a retro, leia `references/criteria.md` (para um kit, a seção 7): sinais, filtro de evidência, triagem
skill × projeto × descarte, auto-audit de segredos e o formato do bloco. Em resumo:

1. **Levante as lições** desta sessão que caibam no escopo da skill:
   - **pitfall:** uma instrução da skill falhou ou estava errada (path, flag, ordem), ou faltou
     um aviso;
   - **melhoria:** faltou passo, gatilho ou exemplo.
2. **Mantenha só o que tem evidência.** Cada lição precisa ter o comando ou erro observado e o
   padrão de falha que a skill passaria a evitar. Palpite não entra.
3. **Diga o que resolveu.** Se nada resolveu, a lição **fica**, marcada "sem correção
   verificada". Uma instrução quebrada é o pitfall mais importante, e a tarefa ter falhado não é
   motivo para calar.
4. **Separe a lição que só vale neste projeto.** Ela vai para memória ou `CLAUDE.md` e não
   entra na skill.
5. **Responda no formato certo:**
   - sem lição: uma linha só, `retro <skill>: sem lições novas`;
   - com lição: o bloco "Retro", terminando com a pergunta
     `Rodo /retrofit-skill:retrofit-skill <alvo>?`;
   - com pitfall sem correção verificada: proponha investigar e verificar a correção antes do
     retrofit.
6. **Não execute o retrofit** sem o "sim". Nunca cite valor de segredo.

**Sob demanda:** `/retrofit-watch:retrofit-watch <skill>` faz a mesma retro sem esperar o hook.
Sem argumento, faz a retro de cada skill nossa usada na sessão.

**Pendentes das sessões headless:** `/retrofit-watch:retrofit-watch pendentes` faz a retro de
cada entrada da fila, lendo o transcript da sessão que já acabou. Leia antes a seção 8 do
`references/criteria.md`: como listar (`python3 <dir da skill>/scripts/retrofit_watch.py queue`),
onde procurar a evidência no transcript e quando tirar a entrada da fila (`queue --done <id>`).
Rodado à mão, o `queue` acha sozinho a pasta `~/.claude/plugins/data/retrofit-watch-<loja>`; sem
ela, com duas, ou com um id que não está na fila, sai 1 e diz por quê. Até a 0.3.3 respondia `[]`.

## Modo autônomo

Com `"mode": "auto"` e a chave `store` na config, o hook pede a retro no modo autônomo. O pedido
começa com `[modo autônomo: …]` e dá os caminhos absolutos do `licoes.json` e do script.

Leia `references/modo-autonomo.md` inteira ao receber um pedido autônomo do hook ou o verbo
`/retrofit-watch:retrofit-watch segurados`, antes do primeiro passo. Ela traz os formatos, os
despachos do revisor e do executor, os verbos do script, a tabela de motivos e o que nunca fazer.

Em resumo: você grava as lições; o revisor (`retrofit-watch:retrofit-reviewer`) as confere sem o
contexto da sessão; a triagem separa os lotes; um executor por lote roda o `/retrofit-skill` no modo
`--auto`, num worktree próprio; o revisor confere o diff; e a porta (`publish`) publica ou segura.
Publicado com a cópia instalada em dia (rc 0), o lote da loja perde o worktree e o ramo, quando nada
deles existe só ali; o campo `limpeza` da linha diz `ok` ou por que ficaram.
Ninguém dá push fora da porta no fluxo autônomo. Para skills locais rastreadas de repos em
`lean_auto`, o worktree sai do clone dedicado. O pre-push roda em ensaio até a janela v2
permitir publicação sozinha, ou até o dono aprovar o patch ensaiado.

Nunca rode `approve`, `--publico-add` nem `--add` sem a palavra do dono nesta conversa.

**Segurados:** `/retrofit-watch:retrofit-watch segurados` lista os retrofits à espera do dono, com o
motivo e o ramo. Para cada um, o dono libera ou descarta (passo 6 da referência). Nada é apagado: o
ramo e o worktree ficam até a `git-housekeeping`, com o "sim" do dono.

O registro fica em `${CLAUDE_PLUGIN_DATA}/autonomo.jsonl`, uma linha por lote ou por lição sem ramo.
O aviso de startup diz quantos itens estão segurados, sem registro de fim ou com a cópia instalada
atrás.

## Controle

| Quer | Como |
|---|---|
| desligar | `RETROFIT_WATCH=off` no ambiente, ou desabilitar o plugin |
| testar em `claude -p` | `RETROFIT_WATCH=force` (pede a retro na própria sessão) |
| sessão desassistida calada, sem fila | `"unattended": "off"` no `~/.claude/retrofit-watch.json` |
| mudar donos (`owners` substitui a lista padrão: repita `j0ruge` e `chewiesoft`), incluir ou excluir skills | `~/.claude/retrofit-watch.json`: `{"owners": [...], "include": ["skill"], "exclude": ["plugin-ou-skill"], "deny_roots": ["~/x"]}` |
| mudar os kits vigiados | `"kits": ["sdd"]` no mesmo arquivo (`[]` desliga) |
| escolher o modo | `"mode"`: `manual` (o padrão), `auto`, ou `auto-dry` (faz tudo e para na porta, sem push) |
| deixar plugins ou skills sempre no modo manual | `"manual": ["plugin-ou-skill"]` |
| dar à colheita denylists locais | `"private_sources": ["~/x/nomes.txt"]`, lidas e nunca copiadas para repo |
| mudar onde a colheita procura repos git | `"harvest_roots"`, padrão `["~/repos"]`, profundidade 2 |
| mudar os tetos do modo autônomo | `"auto_limits": {"per_skill": 2, "per_session": 3}` (o padrão) |
| apontar o clone de trabalho da loja | `"store": "~/repos/<loja>"`; sem ela, o `auto` não vale (motivo `sem-loja`) |
| autorizar repos locais pelo slug do origin | `"lean_auto": ["dono/repo"]` (padrão `[]`), com o dono em `owners` |
| mudar a raiz dos clones em uso | `"live_dir": "~/.local/share/skills-live"` (padrão); use `live-setup <dono/repo>` |
| ver o que aconteceu | `${CLAUDE_PLUGIN_DATA}/metrics.jsonl` (resultado de cada retro: `none`/`lessons`) e `errors.log` |

O estado fica em `${CLAUDE_PLUGIN_DATA}/sessions/<session_id>.json` e é apagado depois de
14 dias. O texto do assistente nunca é gravado.

## Gotchas e limites conhecidos

- **Skill usada dentro de subagente** não é vista: ela não aparece no transcript principal.
- **A atribuição gruda na última skill carregada** até outra ser carregada, inclusive em outra
  tarefa da mesma sessão. Uma skill externa não encerra a atribuição da monitorada quando o hook
  consegue ligar as duas cargas à mesma mensagem do assistente. Se a externa veio depois ou o vínculo
  não pôde ser confirmado, ela encerra a atribuição para trabalho futuro. Metadado atrasado sem
  vínculo não reabre a atribuição. O erro ligado sem ambiguidade à carga ativa encerra seu crédito
  futuro, mesmo sem `message.id`, e preserva outros vínculos. Uma externa que encerra a atribuição
  expira o slash anterior à sua chamada, não o slash mais novo. Metadado externo com ID
  comprovadamente aposentado por uma mensagem posterior
  não encerra a atribuição atual. Ao retomar a 0.4.0, o primeiro Stop consulta uma vez o trecho
  até o offset salvo para recuperar vínculos e distinguir uma chamada pendente anterior à externa
  de uma posterior. Para comparar mensagens fragmentadas, vale a primeira ocorrência de
  cada `message.id` válido do assistente, mesmo antes do bloco `Skill`. A ordem, por si só,
  não comprova o vínculo com uma chamada. O hook não reconta trabalho antigo.
  Se um registro ultrapassar 2 MiB ou o
  prefixo não for utilizável, o hook processa o trecho novo a partir do estado já gravado,
  sem importar vínculos parciais. Se não havia atribuição ativa e a reconstrução não pôde
  confirmar o estado salvo, o hook mantém a atribuição encerrada. Metadado atrasado sem vínculo
  não inicia uma atribuição, mas cargas novas no trecho novo continuam válidas.
  IDs falhos ou repetidos não comprovam origem. A primeira confirmação não descarta
  uma marca sem origem. Acima de 64 mensagens ou 1.024 IDs retidos, o hook deixa de correlacionar
  mensagens até outra sessão. O erro de uma chamada explícita ainda pode encerrar seu crédito
  pelo ID direto. O hook preserva até 2.049 IDs ainda retidos na transição e registra à parte
  até 1.024 IDs distintos observados depois. Nenhum registro valida metadados. IDs reutilizados não provam erro
  próprio e IDs novos também deixam de prová-lo quando seu registro enche. Registros salvos
  com tipo inválido voltam vazios. Os contadores são preservados e um slash explícito ainda pode iniciar
  a atribuição da skill que ele nomeia. Medido em 2026-10-02 (376 sessões, 14 dias): 41% do atrito atribuído
  vem depois de um prompt novo seu. Encerrar no prompt novo foi refutado: a continuação chega como
  "sim", "roda", "pode empurrar", sem "?" antes. Por isso a retro filtra por evidência ligada à
  skill (seção 2 do `criteria.md`): atrito de outra tarefa é "sem lições novas". Fases headless
  quase não sofrem (5 de 373 com mais de um prompt).
- **As fases headless do `sdd run`** (`claude -p`) nunca recebem a retro: ela vai para a fila e é
  feita depois, com você. A fila mora no diretório de dados do plugin para que nenhum sensor do kit
  a veja (`git status`, `hat_guard_check`, guarda de kit); um arquivo dentro do repo, mesmo
  ignorado, seria um escritor a mais no checkout da fase.
- **Missão do kit num worktree ligado:** o binário do `PATH` resolve o checkout principal, e o
  cwd da sessão pode estar nele também. O pedido nomeia os worktrees ligados do kit e aceita o
  registro no `TODO.md` de qualquer um (seção 7 do `criteria.md`).
- **O gate de sessão desassistida** usa `CLAUDE_CODE_SESSION_ATTENDED` e
  `CLAUDE_CODE_ENTRYPOINT`, observadas na 2.1.283 mas não documentadas. Se uma versão nova
  mudar isso, o hook passa a pedir retro também em `-p`, o que dá um turno pago à fase. Confira
  com o probe da skill `hook-builder`. O erro oposto já aconteceu: entre 2026-10-21 e 2026-11-02,
  8 sessões interativas (2.1.305 e 2.1.316) chegaram ao hook como desassistidas e foram para a fila.
  A causa não foi achada (versão, `/clear` e tempo ocioso descartados). Desde a 0.3.4 o `entrypoint`
  do transcript desempata, e cada entrada da fila grava em `gate` o que o hook viu. O aviso de
  pendentes no `startup` ainda decide só pelo ambiente.
- **O transcript some com o tempo** (limpeza do Claude Code, 30 dias por padrão). A entrada cujo
  transcript não existe mais sai como `transcript_exists: false`: sem evidência não há retro, só o
  `queue --done`.
- **Skill local fora do git** (por exemplo `~/.claude/skills/<x>` sem repo) é ignorada, porque
  o retrofit lean commita no repo da skill. Versione a skill, ou ponha no `include`, sabendo
  que o retrofit não terá onde commitar.
- **O modo autônomo só vale com o modo de permissão `bypassPermissions` e com `"entrypoint":"cli"`
  no transcript.** Vale para a loja e para uma skill rastreada de repo listado em `lean_auto`. Fora do bypass, o fluxo pediria permissão para gravar fora do projeto, criar o
  worktree e fazer o push, e um subagente pode não conseguir pedir. Em outro modo, ou com outro
  `entrypoint` (as fases headless do `sdd run` dizem `sdk-cli`), o hook manda o texto do modo manual.
- **A retro sob demanda continua manual.** `/retrofit-watch:retrofit-watch <skill>` nunca abre um
  pedido autônomo: só o Stop hook abre.
- **O critério da v2 só conta um revert quando o commit tem a linha `This reverts commit <sha>`.** Um
  revert feito à mão, sem essa linha, não aparece na conta.

## Arquivos

| Arquivo | Para quê |
|---|---|
| `references/criteria.md` | ao fazer a retro: critérios, triagem, formato e exemplos |
| `scripts/retrofit_watch.py` | o hook (`stop`, `baseline`, `pending`) e a fila (`queue [--done ID...]`), e a entrada dos verbos do modo autônomo. O plugin o registra no `hooks/hooks.json` da raiz, que o formato de plugin exige |
| `references/modo-autonomo.md` | no pedido autônomo e no verbo `segurados`: o fluxo, os formatos e os motivos |
| `scripts/rw_auto.py` | o modo autônomo: o pedido do hook, a triagem, o registro, os verbos e o aviso de startup |
| `scripts/rw_store.py` | a colheita (`harvest`), o worktree do lote (`prepare`), o selo (`seal`) e o critério da v2 |
| `scripts/rw_gate.py` | a porta de publicação (`publish`): as guardas, o push, a instalação e a limpeza do lote |
| `agents/retrofit-reviewer.md`, na raiz do plugin | o revisor independente, nas duas passadas |
| `tests/test_retrofit_watch.py` | os testes: classificação, gatilho, kit e fila (`python3 tests/test_retrofit_watch.py`) |
| `tests/test_auto_*.py`, `tests/fixture_store.py` | os testes do modo autônomo; a loja fixture tem um `origin` `--bare` e um clone, num diretório temporário |
