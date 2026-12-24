# Changelog — retrofit-watch

## [0.7.0] — 2026-12-24

- Inclui um hook Stop próprio para o Codex, com sugestão de revisão local e sem publicação automática.

## [0.6.1] — 2026-12-18

- A sessão aberta dentro do `.git` de um repo (`<repo>/.git`, ou uma pasta abaixo dele) deixa de derrubar
  o selo. A colheita roda `rev-parse --show-toplevel` no `cwd` do pedido, e dentro do gitdir o git sai
  128 ("must be run in a work tree"), porque ali não há worktree. Com um `.git` no pai, a colheita
  recusava o projeto como um que não lê, e todo `seal` da sessão saía com rc 2. Em 2026-12-18, dois lotes
  seguidos (`cicd` e `deploy`) ficaram segurados por `executor-falhou` com o commit pronto.
- Agora, quando o `rev-parse` diz que o `cwd` está dentro do gitdir de um repo não bare e o gitdir se
  chama `.git`, o projeto da sessão é a pasta-mãe dele. O repo bare, o gitdir de um worktree ligado ou de
  um submódulo e o `gitfile` quebrado seguem a regra de antes.
- 1 teste novo, que falhava antes da mudança com o erro do selo.

## [0.6.0] — 2026-12-04

- A porta tira o worktree e o ramo do lote da loja depois de publicá-lo com rc 0. Antes, cada lote
  publicado deixava os dois para trás, e eles só saíam pela `git-housekeeping`, com o "sim" do dono. Em
  2026-12-04, os dois lotes publicados numa sessão (`codereview` 2.30.3 e `git-housekeeping` 0.10.2)
  ficaram assim até uma limpeza à parte.
- Antes de remover, a porta prova de novo, na hora:
  - o worktree está no ramo do lote, com a ponta no commit publicado e esse commit no `origin/main`;
  - não há mudança fora do commit, entrada escondida do status no índice, nem ignorado além de cache;
  - nenhum processo tem o diretório atual lá dentro, e nenhum worktree usa o ramo.
  O que não prova fica, e o campo novo `limpeza` da linha diz por quê.
- Com rc 4, o worktree fica para a retomada. A porta grava `limpeza: pendente` antes de mexer. Daí em
  diante, um `publish` não reinstala e não segura o lote publicado: ele termina ou tenta de novo a
  limpeza, e grava linha só quando o motivo muda. A linha de uma exceção se grava ainda com o
  `publish.lock`: solta antes, outra porta podia terminar a limpeza no meio, e a linha velha cairia por
  cima.
- 22 testes novos. Dos 20 mutantes das guardas, todos morreram. O sha esperado no `update-ref -d` fica como
  defesa contra a corrida com a conferência que vem antes; mutante dele não tem teste determinístico.

## [0.5.0] — 2026-11-28

- Repos explicitamente listados em `lean_auto` passam a preparar cada lote num worktree
  do clone dedicado, sem ocupar o checkout de desenvolvimento.
- O ensaio roda o pre-push do repo e conserva o remoto. Sem aprovação vinculada ao patch,
  a publicação exige 10 publicações autônomas da loja, 14 dias e zero vazamentos.
  Reverter uma publicação autônoma na loja ou num repo listado reinicia a janela.
- O selo, a revisão e a aprovação privados cobrem todos os arquivos alterados
  da skill, inclusive caminhos que o fluxo full reserva às listas da loja.
- O pedido privado vincula o lote ao destino Git efetivo. Fora do GitHub público
  nas portas padrão, o mesmo slug não torna transportes ou caminhos diferentes equivalentes.
  A porta aponta o `local/ci` ao servidor conferido, sem repassar à API a porta do SSH.
  Em HTTPS com porta não padrão, usa a URL absoluta da API e passa ao `gh` o hostname sem porta.
- O Stop reconfere a origem da sessão e inclui o caminho rastreado da skill no pedido
  privado. O preparo e a porta exigem um `SKILL.md` regular nesse mesmo caminho.
- Após publicar, registra o SHA em `local/ci` e avança o clone com `--ff-only`.
  Se detectar uma troca de ramo antes do fetch, registra `fora-da-main` sem buscar.
  Na releitura antes da busca, distingue HEAD ilegível de uma ref da main ilegível.
  Confere novamente o ramo e a árvore após o fetch. O startup assistido avisa por
  `dono/repo` se o último avanço falhou ou se o registro estiver inválido, e avisa
  imediatamente se não conseguiu iniciar o processo.
- `live-setup` preserva até um diretório vazio criado durante a instalação. Se a origem
  efetiva for recusada no caminho final, conserva os arquivos do clone pendente. Na
  retomada ou na instalação inicial, só confirma o clone conferido na `main`, com
  origem declarada e efetiva compatíveis e trava de commit ativa. Setup e elegibilidade
  exigem que `HEAD` aponte para uma `refs/heads/main` direta e existente, inclusive
  empacotada. O setup reconfere a ref na liberação e mantém a pendência se ela deixar
  de ser direta ou legível.

## [0.4.1] — 2026-11-25

### Fixed

- A carga de uma skill externa na mesma mensagem do assistente não interrompe a atribuição da
  monitorada quando os identificadores confirmam o vínculo. A correlação atravessa chamadas de
  Stop. Cargas externas de mensagem posterior ou sem vínculo continuam encerrando a atribuição
  futura, sem apagar contadores de sessões iniciadas na 0.4.0. Corrige a issue #12.
- Após a carga externa encerrar a atribuição, o metadado atrasado da monitorada não a reabre
  sem vínculo comprovado, inclusive na retomada da 0.4.0 ou com IDs repetidos. Metadado externo
  atrasado preserva o slash mais novo e tentativa sem carga não invalida outro vínculo.
- Confirmações fora de ordem preservam as chamadas posteriores que ainda aguardam metadados.
  Resultados de erro descartam o vínculo da tentativa correspondente, inclusive após a retomada.
  Se a tentativa falha não tiver origem, a marca do ID permanece na janela de correlação,
  inclusive após a primeira confirmação.
- Se o erro estiver ligado sem ambiguidade à chamada que abriu a atribuição ativa, seu crédito
  futuro termina sem apagar os outros vínculos, mesmo sem ID de mensagem. Após esgotar a janela,
  uma carga explícita nova ainda pode ter seu crédito encerrado pelo próprio erro, sem reativar
  a correlação por mensagem. Uma origem salva inválida é descartada sem zerar a atribuição,
  os contadores ou o offset.
  Metadados externos atrasados não encerram a atribuição quando remontam à mesma mensagem
  por vínculo confirmado ou quando há prova de ID aposentado.
- Tentativas irrelevantes preservam o slash explícito. Blocos inválidos não ocultam caminhos
  válidos na mesma linha do transcript. Uma carga externa posterior confirmada expira o slash
  anterior se ela encerrar a atribuição, mas não descarta um slash digitado depois da chamada.
- A ordem de uma mensagem é mantida se perder o último vínculo enquanto uma mensagem posterior
  ainda aguarda confirmação. Reusar um ID falho, consumido ou ambíguo na janela retida não
  comprova a origem, mesmo antes de uma carga daquela mensagem ser reconhecida. Ao exceder
  64 mensagens ou 1.024 IDs retidos, o hook deixa de correlacionar na sessão, sem apagar contadores.
  O hook preserva até 2.049 IDs ainda retidos na transição, inclusive o que aciona o limite,
  e registra à parte até 1.024 IDs distintos observados depois. Reutilizar um ID de qualquer
  registro ou exceder a capacidade impede o vínculo por erro próprio. Nenhum registro valida metadados.
  Um registro persistido com tipo inválido volta vazio sem travar Stop nem apagar os contadores.
  Na lista de aposentados, itens inválidos não travam a transição nem impedem a retenção dos IDs válidos.
- Enquanto a mensagem ativa não muda, a poda de uma tentativa intermediária que reutilizou um
  ID consumido sem origem não apaga sua marca. Reusar esse ID numa carga externa não comprova
  a origem para preservar a atribuição.
- Se a mensagem que reutilizou o ID continuar na janela e for confirmada, sua colisão continua
  registrada, inclusive a marca sem origem. Só um ID cujos donos sejam todos conhecidos e
  tenham saído da janela com o avanço pode provar que o metadado é antigo.
- Sem skill ativa, a retomada da 0.4.0 respeita o encerramento indicado pelo histórico ou
  por um caminho de skill não monitorada. A marca de colisão com chamada sem origem
  sobrevive à poda em ambas as ordens da disputa, enquanto a mensagem ativa não mudar.
- Na migração da 0.4.0, o primeiro Stop consulta uma vez o trecho até o offset salvo para
  recuperar a ordem de chamadas pendentes. Uma externa posterior encerra a atribuição até
  sem metadado de caminho. O trecho antigo não reconta trabalho nem gera pedidos de retro.
  A leitura linha a linha preserva o slash pendente se o prefixo confirma o estado salvo.
  Um metadado rejeitado que poderia ser do dono salvo só preserva IDs comprovadamente
  anteriores à mensagem de sua chamada, além das demais cargas compatíveis.
  Na comparação, vale a primeira ocorrência de cada mensagem do assistente, mesmo se
  começar por texto. O vínculo com o ID da chamada ainda exige uma chamada Skill válida.
  Ao preencher o teto de posições, o replay conserva a ordem já comprovada e não atribui
  posição a mensagens novas. O reuso de ID de chamada ainda invalida a prova de ordem.
  Acima de 2 MiB por registro, o hook segue do offset salvo sem importar vínculos parciais.
  Sem atribuição ativa, esse fallback também ignora metadado atrasado sem vínculo.

## [0.4.0] — 2026-11-24

### Added

- **Modo autônomo.**
  - **O quê:** com `"mode": "auto"` e a chave `store` na config, o hook pede a retro sem a pergunta ao
    dono, só para skill da loja (modo full), fora da lista `manual`, com `bypassPermissions`, numa sessão
    interativa e abaixo do teto de `auto_limits`. Kit e skill lean ficam sempre no modo manual. A sessão grava as lições. O revisor `retrofit-watch:retrofit-reviewer` as confere sem o
    contexto da sessão. A triagem separa os lotes. Um executor por lote roda
    `/retrofit-skill <plugin> --auto <dir do lote>` num worktree próprio e termina no `seal`. O revisor
    confere o diff. A porta (`publish`) publica o commit ou o segura. Com `"mode": "auto-dry"`, o fluxo
    inteiro roda e a porta segura tudo antes do push: com o motivo `auto-dry` quando as outras guardas
    passaram, senão com o motivo da guarda que reprovou. O `auto-dry` é um motivo substituível: aprovar
    um lote segurado por `auto-dry` o publica de verdade. O padrão continua `manual`:
    nele, um "sim" do dono e o `/retrofit-skill` assume, como antes.
  - **Por quê:** no modo manual, a melhoria de uma skill ainda dependia de o dono estar na conversa e
    dizer "sim". O modo autônomo tira esse passo e põe no lugar dele um revisor independente e uma porta
    determinística. Ninguém dá push fora da porta.
  - **As guardas da porta**, nesta ordem: o worktree e o ramo do lote (`escopo`); a árvore limpa
    (`arvore-suja`); o `git fetch origin` (`fetch`); o rebase sobre o `origin/main` (`rebase`); um commit só e os arquivos no escopo do
    lote (`escopo`); o arquivo que as camadas não leem (fora do UTF-8, com byte NUL, link simbólico ou
    submódulo) e qualquer mudança num `.gitattributes` (`escopo`); sem `Co-Authored-By` e sem a linha
    `Generated with` do Claude Code (`coautoria`); o trailer `Retrofit-Mode: autonomous`
    (`sem-marca`); a versão do `plugin.json` maior que a do `origin/main`, comparada por número
    (`sem-bump`, que a aprovação do dono não substitui); o veredito do revisor (`sem-veredito`); a lição dentro do pedido (`fora-do-pedido`);
    cada lição do commit publicável (`nao-publicavel`); a mudança da `description` (`muda-description`:
    o lote `description`, e o lote `auto` que muda a `description` do `plugin.json`, do bloco do
    `marketplace.json` ou de um `SKILL.md` contra o `origin/main`, com ou sem a flag);
    a camada 1 de nomes, e-mails, caminhos com usuário e segredos (`nome-privado`); o `anonimato.json`
    da segunda passada (`sem-anonimato`, `revisao-desatualizada`); cada termo novo `publico`
    (`termo-nao-publico`); as duas perguntas do diff (`regra-repetida`, `diff-alem-das-licoes`); os
    testes do plugin e da raiz, com falha quando nenhum teste roda numa suíte (`testes`); o
    `validate-versions.py` (`validate-versions`); o gate da
    `skill-quality-audit` e as fases que a mudança exige (`auditoria`, `fase-de-auditoria`); os tetos de
    `auto_limits` (`teto`); o HEAD que mudou durante as guardas (`arvore-suja`); e o `auto-dry`. O `approve` do dono substitui só os motivos substituíveis
    (`rw_gate.OVERRIDABLE`). Um motivo de nome só sai com a palavra do dono: "privado" ou "público".
    A guarda que reprova grava uma linha `segurado`. O `fetch`, o `push`, a trava (`trava`) e um erro
    interno (`interno`) gravam uma linha `erro` (`rw_gate.ERRORS`). O `segurados` lista as duas.
  - **Chaves novas da config:** `mode` (`manual`, `auto` ou `auto-dry`), `manual` (plugins ou skills
    sempre no modo manual), `store` (o clone de trabalho da loja), `auto_limits` (padrão
    `{"per_skill": 2, "per_session": 3}`), `harvest_roots` (padrão `["~/repos"]`) e `private_sources`
    (denylists locais da colheita, nunca copiadas para repo). A colheita parte cada nome por espaço, `-`,
    `_`, `.` e CamelCase: o repo `foo-bar` gera também a frase `foo bar`, e a camada 1 a acha na prosa,
    em qualquer caixa.
  - **Verbos novos do script:** `triage`, `held`, `hold`, `approve`, `discard` (`rw_auto.py`),
    `harvest`, `prepare`, `seal` (`rw_store.py`) e `publish` (`rw_gate.py`). O verbo
    `/retrofit-watch:retrofit-watch segurados` lista os itens à espera do dono. O aviso de startup diz
    quantos estão segurados, sem fim registrado, ou com a cópia instalada atrás. Nada é apagado: o ramo e
    o worktree ficam até a `git-housekeeping`.
  - **Python:** a porta extrai um tar com `filter="data"`. Ela precisa do Python 3.12, ou de uma versão
    com o filtro `data` do `tarfile` (PEP 706). Medido nesta máquina: Python 3.12.3,
    `hasattr(tarfile, 'data_filter')` é `True`. A documentação do `tarfile` diz só que o filtro pode ter
    *backport* em versões anteriores, sem listar quais: por isso a entrada não cita números de *backport*.
  - **O que a porta lê e de onde:**
    - A porta roda o portão, os testes, o `validate-versions.py` e a auditoria de uma cópia do commit,
      tirada com `git archive`, e o `seal` roda o portão de uma cópia do commit que sela: um arquivo
      ignorado no worktree do lote não troca um módulo do portão nem um teste.
    - O `discard <id> --retro`, só com a palavra do dono, fecha a retro sem conserto: grava uma linha
      `descartado` para cada lote e cada lição sem linha, ou uma linha da retro inteira quando o
      `licoes.json` não se lê.
    - O registro ilegível e a fonte da colheita que existe e não se lê falham fechado: o registro
      ilegível é erro, nunca registro vazio, e a fonte ilegível faz a colheita falhar (na porta,
      `interno`). A fonte ausente continua sem erro.
    - O `fetch` e o `push` da porta leem a config de sistema do git, onde o Git for Windows guarda o
      `credential.helper` padrão, e as outras guardas continuam sem ela.
    - Os testes do git de rede também leem a config de sistema de quem os roda, e esperam o que o
      `network_env` faz com ela: numa máquina com `core.sshCommand` na config de sistema (o Git for
      Windows com "Use external OpenSSH"), o git de rede fica sem o `ssh -o BatchMode=yes`.
    - O termo que o dono põe na lista de públicos (`--publico-add`) conta como citado pela forma, sem
      diferença de maiúscula e com o acento que a recusa escreveu como escape do `ascii()`, e nunca por
      um pedaço do nome citado.
  - **Testes:** a suíte do plugin tem 398 testes (54 da 0.3.7, todos lá e passando), a do
    `retrofit-skill` (`tests/test_modo_autonomo.py`) tem 9, e a da raiz tem 154 (80 da linha de base,
    3 pulados). Os testes novos desta entrada, em `tests/test_auto_docs.py`, prendem os quatro lugares da
    versão (`0.4.0` ou maior, porque a guarda `testes` roda esta suíte em todo retrofit), os verbos no
    `--help`, os modos e o `segurados` no README e a forma do `--auto` igual nos dois plugins.

## [0.3.7] — 2026-11-05

### Apelidos de projeto saem do texto

Os apelidos de projeto da limpeza anterior saem do texto, também nas entradas antigas deste arquivo.
Onde a frase dependia do nome, ficou um termo genérico. As medições continuam valendo. O comportamento não muda.

## [0.3.6] — 2026-11-04

### Changed

- **A organização da empresa sai da lista padrão de donos.**
  - **O quê:** `DEFAULT_OWNERS` agora é `j0ruge` e `chewiesoft`. Outro dono se declara em
    `~/.claude/retrofit-watch.json`, e a `SKILL.md` avisa que `owners` substitui a lista padrão.
  - **Por quê:** o nome estava fixo no código de um plugin público. Sem a config, as skills de
    repositórios desse dono deixam de receber retro.
  - **Teste novo:** um dono fora da lista só entra pela config, e `owners` tira os padrões. Até aqui,
    nenhum teste exercitava `owners`.
- **Textos:** os nomes da empresa e dos projetos viram substitutos fixos, também nas entradas antigas.

## [0.3.5] — 2026-11-04

### Fixed

- **O aviso da licença do `self-learning` acompanha a skill.**
  - `references/criteria.md` adapta critérios do `self-learning` (kulaxyz, MIT) e já dava o crédito, mas o
    texto da licença, que a MIT pede nas cópias, não vinha junto. O `THIRD_PARTY_NOTICES.md` da raiz do
    repositório (`91a57de`) não chega à instalação, que copia só a pasta do plugin.
  - `THIRD_PARTY_NOTICES.md`, na pasta da skill, traz o aviso tirado do commit `1304fce` do `self-learning`,
    e o `criteria.md` aponta para ele.

## [0.3.4] — 2026-11-02

### Fixed

- **O `queue` rodado à mão respondia `[]` com 38 retros na fila.**
  - Sem `CLAUDE_PLUGIN_DATA`, que só o hook recebe, o script caía em `~/.claude/plugins/data/retrofit-watch`.
    A pasta que o Claude Code cria é `retrofit-watch-<loja>`. Esse era o comando que a `SKILL.md` e o
    §8 do `criteria.md` mandam rodar, e a lista vazia não deixava ver as 38 entradas acumuladas desde
    2026-10-19 em `retrofit-watch-chewiesoft-marketplace`.
  - O `queue --done` errava do mesmo jeito: criava a pasta errada e saía 0 sem tirar nada da fila.
  - Os testes não pegavam isso porque sempre passavam a variável.
  - Agora, sem a variável, o script usa a única `retrofit-watch-*` que encontrar. Sem nenhuma, ou com
    duas, o `queue` e o `--done` saem 1 com o caminho no stderr e não criam nada.
  - O `--done` passa a dizer quantas entradas tirou e sai 1 quando um id não está na fila. Era o
    último caminho calado para o mesmo sintoma.
- **Sessão interativa ia para a fila e nunca recebia a retro ao vivo.**
  - Entre 2026-10-21 e 2026-11-02, 8 sessões interativas viraram 12 entradas da fila, nas versões
    2.1.305 e 2.1.316. Todas tinham `"entrypoint":"cli"` no transcript e de 2 a 60 prompts do usuário.
    Nenhuma está no `metrics.jsonl`, e esse arquivo só registra a retro feita ao vivo.
  - O ambiente que o hook recebeu dizia desassistida, por causa não identificada. Foram descartados:
    - a versão: a 2.1.316 também aparece nas sessões com retro ao vivo;
    - o `/clear`: 61 das sessões com retro ao vivo também começam com ele;
    - o tempo ocioso: as entradas foram gravadas de 0,1 a 58 min depois do último prompt, e houve
      retros ao vivo com até 314 min.
  - Agora o `entrypoint` do transcript desempata. Com `cli`, a sessão conta como assistida. O campo
    vem do mesmo trecho que o hook já lia, e o valor fica guardado no estado da sessão.
  - Reaplicada aos transcripts reais, a regra classifica certo os 107 casos: 69 sessões com retro ao
    vivo (`cli`), as 26 entradas de fase do `sdd run` (`sdk-cli`) e as 12 entradas interativas (`cli`).
  - O `"unattended": "off"` da config passa a valer depois do desempate e cala só a sessão de fato
    desassistida. Só o `RETROFIT_WATCH=off` sai antes de ler o transcript.
  - Cada entrada da fila grava em `gate` o que o hook viu (`CLAUDE_CODE_SESSION_ATTENDED`,
    `CLAUDE_CODE_ENTRYPOINT` e o entrypoint do transcript), para que o próximo caso traga a causa.
  - Limite conhecido: o aviso de pendentes no `SessionStart` (`startup`) ainda decide só pelo
    ambiente, porque o transcript está vazio nesse ponto.
- O §8 do `criteria.md` avisa que uma entrada sem `phase` e com `cli` é uma sessão interativa: tem
  prompts do usuário e outras tarefas.
- **Seis testes novos.** Contra o script da 0.3.3, os seis falham, cada um com o sintoma original:
  `[] != ['s9:1']`, "esperava um pedido de retro" e rc 0 onde devia ser 1. Uma mutação que devolve a
  saída antecipada antiga para o `off` da config também é pega.

## [0.3.3] — 2026-10-09

### Fixed

- **Durante a missão do kit num worktree ligado, a retro mandava registrar no checkout principal.**
  O caminho do `TODO.md` sai do repo do binário no `PATH`, e o `sdd` resolve o checkout principal
  do `sdd_agents`, que é onde os `sdd run` dos alvos leem a guarda de kit: escrever ali com uma
  corrida em voo a para com `KIT-TOUCHED`. A missão do kit roda num worktree ligado (ADR 0016 §2
  do kit). Medido no lote 6 (sessão de 2026-10-08): o pedido nomeou `…/sdd_agents/TODO.md` duas
  vezes, com a missão em `…/sdd_agents-lote-6`.
- **O cwd da sessão não resolve, e por isso não é o sinal.** Naquela sessão o cwd do payload era o
  checkout principal, e a missão foi trabalhada por caminho absoluto. O pedido passa a listar os
  worktrees ligados do kit (`kit_worktrees`, via `git worktree list --porcelain`, sem o principal e
  sem os que sumiram do disco) e diz por que o principal é o lugar errado durante a missão.
- **Registrar no worktree não encerrava a retro.** O `kit_todo_written` só reconhecia o `TODO.md`
  do principal. Agora vale o `TODO.md` da raiz de qualquer worktree com o mesmo `.git` comum
  (`_common_dir`, resolvido contra o toplevel e sem `--path-format`, que git velho ecoa de volta).
  O git só roda quando o arquivo editado se chama `TODO.md`.
- Três testes novos, com o `TODO.md` de outro repo nosso como controle negativo. Sabotados à mão,
  ficam vermelhos ao aceitar qualquer `TODO.md`, ao não listar os worktrees e ao listar também o
  principal. O `SKILL.md` deixa de escrever o número de testes, que já estava velho (42 contra 44).

## [0.3.2] — 2026-10-04

### Fixed

- **No Windows o hook quebrava a cada fim de turno: `import fcntl`.** O módulo só existe em Unix,
  e o Claude Code mostrava `Stop hook error: … ModuleNotFoundError: No module named 'fcntl'` em
  todo `Stop`, com o `python3` do PATH (pyenv-win, 3.9.13). A trava passa a ser `fcntl.flock` no
  Unix e `msvcrt.locking` sobre o 1º byte no Windows (`_lock`/`_unlock`), nas duas que existiam:
  o estado da sessão e a fila.
- **Trocar só o import não bastava.** Com o hook rodando no Windows sobre um transcript sintético,
  apareceram três defeitos calados atrás dele, todos de presumir POSIX:
  - **A skill do marketplace era desclassificada logo depois de carregar.** O `classify_path`
    compara com `/`, e no Windows o `realpath` devolve `C:\Users\…\cache\chewiesoft-marketplace\…`.
    O `Skill` vigiava `full:codereview` pelo nome e, uma linha depois, o `Base directory` caía em
    `None` e zerava o `current`: trabalho 0, retro nunca. `_slashed` normaliza o path, o `home` e
    as `deny_roots`.
  - **A retro era contada e não entregue.** O `stdout` do Python no Windows é cp1252, que não tem
    o `→` do pedido: `UnicodeEncodeError` no `errors.log`, saída vazia, e o estado já tinha somado
    a revisão. A saída agora é JSON em ASCII (`\u2192`), que passa por qualquer página de código.
  - **O payload chegava com mojibake.** O `stdin` também é cp1252, e o Claude Code manda UTF-8 cru:
    `sem lições novas` virava `sem liÃ§Ãµes novas`, e a métrica marcava `lessons`. Agora o hook lê
    `sys.stdin.buffer` e decodifica UTF-8.
- **A raiz do repo vinha em dois formatos.** O git do Windows responde `C:/x/y`, e o `TODO.md` do
  kit é comparado com o `realpath` (`C:\x\y`): a escrita nele não encerrava a retro do kit.
  `_toplevel` passa a raiz pelo `normpath`.
- 2 testes novos (44 no total) reproduzem o stdio do Windows em qualquer SO com
  `PYTHONIOENCODING=cp1252:surrogateescape`. O `run_hook` passa a mandar UTF-8 cru, como o Claude
  Code: o `text=True` e o `ensure_ascii` da fixture escondiam o mojibake. No Windows, o binário do
  kit na fixture ganha `.cmd`, porque lá o `shutil.which` só acha extensão do PATHEXT.
- Suíte verde no Linux (3.12.3) e no Windows (3.9.13). Cinco sabotagens, uma por peça: no Windows
  todas pegas; no Linux só as duas de encoding, porque trava e path só divergem no Windows. Por
  isso o docstring da suíte manda rodá-la lá também.

## [0.3.1] — 2026-10-02

### Documented

- **Limite declarado: a atribuição gruda na última skill carregada.** Nesta sessão do
  `sdd_agents`, o hook atribuiu à `todo-to-github-issues` 54 chamadas e 3 atritos. Ela fez 8
  chamadas sem erro; o resto era a implementação da 0.3.0, outra tarefa, e os 3 "atritos" eram
  `Edit` sem `Read` prévio. O `Scanner` mantém `current` até outra skill carregar.
- **Medido antes de consertar.** Sobre 376 transcripts de 14 dias (150 com skill nossa), 41% do
  atrito atribuído (173 de 421) cai depois de um prompt novo do usuário que não responde a uma
  pergunta. Os pedidos de retro elegíveis quase não mudam (195 → 193), porque trabalho ≥ 5 já os
  dispara: o custo é um pedido a mais, que o filtro de evidência descarta.
- **Correção refutada, por isso não há mudança de código.** "Prompt novo encerra a atribuição,
  salvo resposta a uma pergunta" zeraria 8 atritos possivelmente legítimos do `zitadel-idp` (sessão
  `44820556`): a continuação da tarefa chega como "sim", "roda", "pode empurrar" e um pedido longo
  de ajuste, depois de propostas sem "?". O formato do prompt não separa outra tarefa de
  continuação. A fila headless da 0.3.0 quase não sofre: 5 de 373 fases têm mais de um prompt real.
- O caminho que sobra é atribuir por proximidade a uma ação da própria skill; falta um sinal
  confiável do que é essa ação.

## [0.3.0] — 2026-10-02

### Changed

- **A sessão headless deixa de perder a retro: ela vai para uma fila.** Até a 0.2.0, uma fase do
  `sdd run` (`claude -p`) saía calada no `attended()`, e o atrito de uma skill dentro dela se
  perdia. O plugin já carregava nessas fases (a linha `init` dos logs do `sdd_agents` de
  2026-10-01 lista `retrofit-watch`), só não fazia nada. O humano pediu o hook ligado durante o
  pipeline, com os achados num arquivo que o kit não visse.
- Em sessão desassistida o hook **não devolve nada** à sessão (nem `additionalContext`, que
  compraria um turno pago da fase, nem aviso). Com atrito ≥ 1, grava uma linha em
  `${CLAUDE_PLUGIN_DATA}/queue.jsonl`: sessão, transcript, repo, a fase lida do `GIT_REFLOG_ACTION`
  (`sdd:REVIEW:<sid8>`, que o `run_phase` do kit já passa) e as contagens. Nunca texto do assistente.
- **Fora de qualquer repo, de propósito.** Um arquivo dentro do checkout, mesmo no `.gitignore`,
  seria um escritor a mais na árvore de uma fase cujo `hat_guard_check` e cuja guarda de kit leem
  a árvore. No diretório de dados do plugin, nenhum sensor do kit o vê.
- Só entra com atrito. Trabalho sem atrito numa sessão que já acabou quase sempre dá "sem lições
  novas", e reler o transcript para descobrir isso custa caro.
- Não espera resposta: o adiamento por pergunta no fim do turno (`waiting_for_user`) vale só em
  sessão com gente, porque ninguém vai responder à fase.

### Added

- `SessionStart` `startup` → `retrofit_watch.py pending`: numa sessão interativa com fila, uma
  linha só para o humano (`systemMessage`, fora do contexto) com a contagem e o comando.
- `retrofit_watch.py queue` lista a fila em JSON (com `transcript_exists`); `queue --done <id>`
  tira a entrada depois da retro. `/retrofit-watch:retrofit-watch pendentes` faz a retro da fila,
  pela nova seção 8 do `criteria.md` (ler só o atrito do transcript, nunca ele inteiro).
- `"unattended": "off"` no `~/.claude/retrofit-watch.json` volta ao silêncio da 0.2.0.
- 7 testes novos (42 no total). A passada de sabotagem degradou 11 peças do código novo, cada uma
  com a âncora conferida antes, e as 11 foram pegas.

### Como reverter

`"unattended": "off"` desliga a fila sem reverter o código; `git revert` deste commit volta tudo.

## [0.2.0] — 2026-10-01

### Added

- **Modo `kit`: o hook passa a vigiar o kit `sdd`.** Na sessão da QUO-152, uma
  PLAN inteira com o `/sdd-plan` e o `sdd-planner`, mais o `sdd approve` e o `sdd run`, deixaram
  o estado da sessão com `"skills": {}`. O `/sdd-plan` é comando sem `:`, o subagente chega como
  `Agent` com `subagent_type`, e o CLI é Bash comum. Nada disso era reconhecido, e o atrito real
  do kit (o approve que só comitou o `00-missao.md`, o `sdd status` que travou) só virou achado
  porque alguém pediu.
- Um kit é reconhecido pelo **binário no `PATH`**: o `realpath` aponta o repo, e o `origin` tem
  de ser nosso, a mesma régua do modo lean. Contam como trabalho do kit o comando `/<kit>-*`, o
  subagente `<kit>-*` e o binário chamado no Bash (início do comando ou depois de `;&|(`, para
  `grep sdd arquivo` não contar). `"kits"` no `~/.claude/retrofit-watch.json` muda a lista; o
  padrão é `["sdd"]`.
- A lição de kit vai para o **`TODO.md` do repo do kit**, no formato e com a catraca dele, para
  o `sdd kaizen` triar. O `/retrofit-skill` não é oferecido. `Edit`/`Write` nesse `TODO.md`
  encerra a retro do kit na sessão. A seção 7 do `criteria.md` diz como registrar.
- As fases headless do `sdd run` continuam caladas: a retro precisa de alguém para responder.
- 5 testes novos (35 no total). Oito sabotagens do código novo, uma por peça, foram todas pegas.

## [0.1.1] — 2026-09-30

### Fixed

- **Pitfall contornado sem erro de ferramenta não disparava a retro.** No E2E com a cópia
  instalada, a skill de teste apontava para um arquivo inexistente. O Claude verificou antes de
  ler, achou o arquivo certo por `find` e terminou com trabalho = 4 e atrito = 0: nenhum
  `is_error`, abaixo do limiar de 5. O pitfall mais comum (instrução errada, contornada com
  elegância) passava em branco. Agora o texto do assistente que narra o desvio, com a skill
  vigiada ativa, conta como atrito: `não existe`, `em vez de`, `not in the expected location`,
  `instead of` e afins (`DEVIATION_RE`). Com a mudança, o mesmo prompt produziu a retro com a
  lição e a oferta do `/retrofit-skill`.
- 2 testes novos (narração de desvio conta; narração comum não conta), 30 no total. A mutação
  que remove o sinal é pega pelo teste novo.

### Como reverter

`git revert` deste commit. O limiar volta a depender só de erro de ferramenta, interrupção e
correção do usuário.

## [0.1.0] — 2026-09-30

Primeira versão. Um Stop hook percebe quando uma skill nossa trabalhou na sessão e pede ao
Claude a retro dela, com evidência, oferecendo o `/retrofit-skill`.

### Por que existe

Até aqui, a melhoria das skills dependia de o usuário lembrar, no fim de cada sessão, de pedir a
análise e depois o retrofit. Quando ele não pedia, o pitfall da sessão se perdia. Com o hook, a
retro é puxada pelo processo, no turno em que a evidência ainda está no contexto. O retrofit
continua exigindo confirmação.

### Added

- `hooks/hooks.json`:
  - `Stop` → `retrofit_watch.py stop`;
  - `SessionStart` (`resume|fork`) → `retrofit_watch.py baseline`, para que o histórico copiado
    de um fork não dispare.
- `skills/retrofit-watch/scripts/retrofit_watch.py` (stdlib, com git):
  - **detecção:** lê o transcript por offset e reconhece a carga de skill pela entrada
    `isMeta` `Base directory for this skill:`, tanto na chamada pelo Skill tool quanto no
    `/skill` digitado; o plugin só de comandos é reconhecido pelo nome;
  - **classificação:** full (marketplace, com o argumento igual ao **nome do plugin**) × lean
    (skill rastreada no git de um repo de um dono da lista) × ignora
    (terceiros, `skills-lock.json`, `.agents/skills`, `~/.hermes`, fora do git);
  - **disparo:** adia quando o turno espera o usuário; teto de 2 retros por skill por sessão;
    fica calado em sessão desassistida e na continuação do próprio Stop;
  - **segurança:** nunca grava texto do assistente e nunca derruba a sessão.
- `skills/retrofit-watch/SKILL.md`: como o hook decide, o procedimento da retro e o uso sob
  demanda (`/retrofit-watch:retrofit-watch <skill>`).
- `skills/retrofit-watch/references/criteria.md`: sinais, filtro de evidência, triagem
  skill × projeto × terceiro, auto-audit de segredos e formato do bloco. Adaptado da
  `self-learning` (kulaxyz, MIT) e do loop "Lições" de um agente de propostas de
  um projeto interno.
- `skills/retrofit-watch/tests/test_retrofit_watch.py`: 28 testes com HOME fixture, repos git e
  transcripts sintéticos no formato real. Nove mutações do script (teto, filtro `isMeta`,
  adiamento, guarda de `stop_hook_active`, `.agents`, lock, gate de sessão desassistida,
  supressão pós-retrofit, adiamento em pergunta) são pegas pelo teste certo.

### Decisões

- **`additionalContext` no Stop, e não `decision: "block"`:** a doc indica essa forma quando o
  hook está funcionando como projetado e dá orientação. Aparece como "Stop hook feedback", e o
  `block` apareceria como "hook error" a cada retro.
- **Uma leitura do transcript, e não `PostToolUse(Skill)` + `UserPromptExpansion` +
  `PostToolUseFailure`:** o transcript cobre os dois caminhos de invocação, traz o path e dá o
  atrito sem um processo extra por chamada.
- **Pitfall sem solução entra na retro,** marcado "sem correção verificada", e a proposta é
  investigar antes do retrofit. O E2E mostrou o motivo: com o filtro antigo, que exigia "o que
  resolveu", uma skill que apontava para um arquivo inexistente saiu como "sem lições novas".
  O caso mais grave era justamente o que ficava de fora.
- **Gate de sessão desassistida por `CLAUDE_CODE_SESSION_ATTENDED`:** vale `1` na sessão
  interativa e `0` no `claude -p`, com fallback em `CLAUDE_CODE_ENTRYPOINT` (`cli` ×
  `sdk-cli`). As duas foram observadas na 2.1.283 e não são documentadas.

### Como reverter

Desabilite o plugin, ou use `RETROFIT_WATCH=off` para desligar sem desinstalar. `git revert` do
commit remove o plugin. O estado fica em `${CLAUDE_PLUGIN_DATA}` e sai no uninstall.
