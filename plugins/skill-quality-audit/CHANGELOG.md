# Changelog — skill-quality-audit

## [0.10.1] — 2026-12-24

A skill skill-quality-audit 0.8.1 usa separadores consistentes no Windows ao conferir scripts e arquivos ignorados pelo Git. Evita a interrupção por KeyError e o falso aviso B6.

## [0.10.0] — 2026-12-17

### `skill-quality-audit` 0.8.0: probe focado de procedimento documentado

A verificação final ganha um procedimento para mudança em exemplo de comando ou procedimento:
executar o bloco documentado exato em condições seguras, com script de asserção temporário no
rascunho da sessão, e tratar a falha antes do alvo como falha do verificador. A fase 4 passa a
reler o texto novo contra o `platforms` do plugin, porque o texto do probe nasceu preso a um
harness (`dir=<scratch do Hermes>`) num plugin `claude-code`, `cursor` e `codex`, com o auditor
em 0 erro e 0 aviso. Detalhe no CHANGELOG próprio da skill. Nenhum script mudou.

## [0.9.1] — 2026-10-22

Distribuição individual no catálogo Codex após instalação isolada, descoberta e smoke seguro de entrada dos workflows. Conteúdo canônico compartilhado com Claude Code/Cursor. O auditor reconhece Codex com conjunto próprio vazio de campos extras; a interseção não aceita campos exclusivos de outros hosts. Requisitos e limites em `docs/codex/compatibility.md` na raiz do marketplace.

## [0.9.0] — 2026-10-20

### `skill-quality-audit` 0.7.0: campo de topo aceito quando toda plataforma do plugin o lê

A `release` 2.0.0, que vai ao Claude Code e ao Cursor, usa `disable-model-invocation` no topo. Os
dois leem esse campo, mas ela saía com ERRO G2 e AVISO A4, porque só o plugin `["claude-code"]`
aceitava campos do Claude Code. Agora o aceito é a interseção das listas de cada plataforma do
`plugin.json` (`TOP_FIELDS_BY_PLATFORM`, com a do Cursor tirada da doc dele em 2026-10-20). Para
Claude Code + Cursor, isso dá `disable-model-invocation` e `paths`; o `argument-hint` segue AVISO
ali, porque o Cursor o ignora. O `scripts/validate-versions.py` do marketplace usa a mesma regra.
Três testes novos (54), dois RED antes do código, e quatro sabotagens vermelhas. Nas 31 skills do
marketplace, a única diferença entre o script antigo e o novo é a `release`, que sai sem erro.

## [0.8.0] — 2026-10-18

### `skill-quality-audit` 0.6.0: C2 de contrato de subagente vira INFO

A tabela *Erros comuns* da `skill-quality-audit` já mandava manter o C2 de reference que é contrato
de subagente, mas o script seguia dando AVISO: na `codereview`, os 3 C2 eram as citações
`{SKILL_DIR}/references/...` que os agentes leem por caminho absoluto. Agora a citação pela raiz da
skill (`RE_ROOT_REF`: `{SKILL_DIR}/`, `${CLAUDE_SKILL_DIR}/`, `$SKILL_DIR/`) é INFO "contrato de
subagente", e o arquivo também citado na forma relativa segue AVISO. Quatro testes novos (51 no
total), dois RED antes do código e três sabotagens vermelhas. Nas 30 skills do marketplace, a única
diferença entre o script antigo e o novo são esses 3 C2. O CHANGELOG próprio da skill ganha as
entradas 0.5.0 e 0.4.1, que só existiam aqui (o `metadata.version` divergia do primeiro cabeçalho).

## [0.7.1] — 2026-10-15

### `skill-claim-check` 0.5.1: precedência do CHANGELOG da skill

A regra da 0.5.0 não dizia o que fazer quando a skill não tem CHANGELOG próprio (embora o B5 aceite
o do plugin), nem como tratar divergência entre os dois. Agora define o primeiro cabeçalho do
CHANGELOG próprio como fonte canônica de `metadata.version`, a subseção nomeada no CHANGELOG do
plugin como fallback quando o arquivo próprio falta, e a divergência como achado. A versão do
plugin continua independente. A dívida de changelog da `skill-quality-audit` irmã permanece fora
deste retrofit.

## [0.7.0] — 2026-10-15

### `skill-claim-check` 0.5.0: sensor para a versão de skill sem CLI

O D1 lista `metadata.version` como candidato a claim, e uma skill sem CLI não tem `--version` para
consultar. A tabela de cheiros ganhou a linha: comparar o `metadata.version` com o cabeçalho mais
recente do `CHANGELOG.md` da própria skill; a versão do plugin pai é independente (`plugin.json` e
CHANGELOG do plugin). Descrição inalterada.

## [0.6.0] — 2026-10-05

### `skill-refactoring` 0.6.0: prova antes de remover, caracteres e leitura fria

A passada da `skill-refactoring` na `ticket` (1.9.1, 05/10/2026) funcionou na escolha entre
extrair e comprimir, e tropeçou em oito pontos da própria skill:

- **Limiares contraditórios.** "Quando usar" dizia +500 linhas ou +20K chars; a tabela de
  armadilhas, re-comprimir acima de 15K ou 400 linhas; o C1 do auditor avisa acima de 20000
  caracteres e informa acima de 400 linhas. Agora a skill usa os do C1, e a linha dos 15K (sem
  sensor nenhum) foi fundida neles.
- **Caracteres, não bytes.** O `wc -c` conta bytes: a `ticket` tinha 20.478 bytes e 19.950
  caracteres, e pareceu acima do teto. Os Passos 1 e 6 medem com o `len()` do Python, como o C1.
- **Prova antes de remover.** O critério que funcionou, "só sai o que a reference já tem por
  extenso", vinha do CHANGELOG da `ticket`, não da skill. Agora é o Passo 2, com
  `scripts/repetidos.py` (blocos INTEIRO ou COBERTO, frases repetidas numa reference ou no
  próprio `SKILL.md`). Validado na `ticket` 1.9.0: os 3 blocos da passada; na 1.9.1, nada.
- **O `>` do Passo 2 sobrescrevia** uma reference que já existisse.
- **Ponteiros.** Nada mandava consertar quem apontava para o trecho movido; a passada de 01/10 da
  `ticket` deixou um ponteiro morto no `templates.md`. O Passo 2 manda o `grep` de volta.
- **O molde do Passo 4 é de skill de operação.** O "máximo 5 lições" cortaria 3 das 8
  armadilhas de uma skill de fluxo como a `ticket`.
- **O Passo 5 punha as lições num seção nova do `SKILL.md`**, crescendo o arquivo que a passada
  encolhe. Elas vão ao CHANGELOG.
- **Leitura fria.** A verificação era só estrutural, embora a própria armadilha da skill mostre
  um agente perdendo contexto com tudo verde. O Passo 6 roda um agente sem contexto sobre
  perguntas que dependem do conteúdo movido (`references/leitura-fria.md`); na `ticket` ele
  achou o ponteiro morto.

`tests/test_repetidos.py`: 7 testes. O do bloco indentado veio do caso real: com as fixtures
sem indentação os testes passavam, e na `ticket` (blocos dentro de itens de lista) o script não
achava nada.

## [0.5.0] — 2026-10-04

### `skill-quality-audit` 0.5.0: campo de topo do Claude Code é custo aceito em plugin só `claude-code`

O `ticket` saía com ERRO G2 e AVISO A4 pelo `argument-hint` no topo do frontmatter, e a correção
que o aviso sugeria ("mover para metadata") pioraria a skill: a doc do Claude Code
(code.claude.com/docs/en/skills, "Frontmatter reference") diz que o `argument-hint` é a dica do
autocomplete e que `metadata` é para ferramenta própria — o Claude Code não age sobre o conteúdo.
Movido, o `/ticket` perde a dica `start (open) | split | close | status`. O custo de mantê-lo é o
upload para claude.ai/API falhar, que não alcança um plugin declarado só para o Claude Code.

- **A4:** `CLAUDE_CODE_TOP_FIELDS` (os 14 campos da tabela da doc fora da spec) vira INFO "custo
  aceito" quando o `<plugin>/.claude-plugin/plugin.json` declara `platforms: ["claude-code"]`.
  Sem manifesto, ou com outra plataforma (`cursor`), segue AVISO.
- **G2:** reprovação do `skills-ref` cuja **toda** linha de erro é `Unexpected fields` com campos
  aceitos vira INFO. Antes nem os campos do Hermes (`platforms`), já INFO no A4, escapavam do ERRO.
  Outro erro na saída, ou um campo fora da lista, mantém o ERRO.
- **Seis testes novos** (`TestCamposClaudeCodeNoTopo`), três RED antes do código; três sabotagens
  (ignorar `platforms`, aceitar com outra linha de erro, não checar o subconjunto) deixam testes
  vermelhos. Caso real: `ticket` 1.8.0 passou de 1 ERRO + 1 AVISO para 0 + 0 com o `skills-ref`
  0.1.1 de verdade.
- `scripts/validate-versions.py` do marketplace aplica a mesma regra ao warning do check 7 (lista
  duplicada lá; o comentário pede para manter as duas iguais). Sondado: com `cursor` no `platforms`
  do `ticket` o warning volta.
- `references/checks.md` (A4, G2) e a tabela de erros comuns do `SKILL.md`.

## [0.4.1] — 2026-10-04

### `skill-quality-audit` 0.4.1: o B5 acha o CHANGELOG do plugin

O B5 só olhava `<skill>/CHANGELOG.md`. Toda skill de plugin de marketplace (`<plugin>/skills/<skill>/`)
saía com `CHANGELOG.md ausente`, ERRO sem `--no-changelog-required` e INFO com ela, embora o CHANGELOG
versionado do plugin estivesse em `<plugin>/CHANGELOG.md`. O falso positivo apareceu na auditoria da
`coderabbit-pr` (plugin `codereview`), e o único jeito de calá-lo pela skill era um segundo CHANGELOG
dentro dela, que partiria o histórico em dois.

- **Agora o B5 aceita o CHANGELOG do plugin** quando `<plugin>/.claude-plugin/plugin.json` existe ao
  lado dele, e diz o caminho num OK. Sem o manifesto, um CHANGELOG solto dois níveis acima não conta.
- **Três testes novos** em `tests/test_audit_skill_quality.py`: o caso do plugin (RED antes:
  `[ERRO] B5 CHANGELOG.md ausente`) e dois controles negativos (sem manifesto; plugin sem CHANGELOG).
  Sabotagem: tirar a exigência do manifesto deixa o primeiro controle vermelho, e tirar a do arquivo
  deixa o segundo. A condição `d.parent.name == "skills"` do primeiro rascunho saiu: nenhum probe a
  distinguia, e skill em outro subdiretório do plugin continua sendo do plugin.
- `references/checks.md`: a linha do B5 diz as duas origens.

## [0.4.0] — 2026-09-29

Entrada no marketplace. O plugin reúne a família de auditoria de skills, que vivia no harness
Hermes do autor: `skill-quality-audit` (porta de entrada) e as irmãs `skill-self-containment`,
`skill-claim-check` e `skill-refactoring`. Esta cópia passa a ser a oficial; o Hermes a lê por
`skills.external_dirs`.

### Por que um plugin só

As quatro vêm juntas porque se ajudam: a porta de entrada fixa a ordem das fases (estrutura,
claims, progressive disclosure, integração, verificação final) e cada irmã decide uma fase. O
`--family` do auditor acha as irmãs como pastas vizinhas; em plugins separados, cada uma iria
para um diretório diferente e as irmãs sairiam como SKIP. No Cursor, o `install.py` copia as
quatro para `skills/` lado a lado quando as quatro são marcadas, e a família continua se achando.

### Changed

- Descrições no padrão do marketplace: função e gatilho nos primeiros 60 chars (o que o índice do
  Hermes mostra), linha `Triggers —`, até 350 chars. A da `skill-claim-check` tinha 677 e abria
  com "Use SEMPRE".
- As irmãs mandavam rodar um gate estrutural que ficava no harness de origem, fora da skill. O
  gate passa a ser a auditoria simples da `skill-quality-audit`, que vem no mesmo plugin.
- E1 (vínculo da família): sem bloco `metadata`, que o instalador do Cursor remove, vínculo
  ausente vira INFO em vez de AVISO, e `--family --strict` deixa de reprovar a instalação do
  Cursor.

### Added

- Evals de gatilho (`assets/trigger-evals.json`) nas três irmãs, com quase-acertos entre elas.
- Seções "Erros comuns" na `skill-claim-check` e "Relação com outras skills" nas três irmãs, que
  dizem como as quatro se acham e em que ponto cada uma ajuda.
- Testes `TestFamiliaNoPlugin` (38 no total).

### Changed (exemplos)

- Casos reais contados pelo mecanismo, com exemplos generalizados; a reference do estudo de caso
  da `skill-refactoring` passou a se chamar `estudo-de-caso-monitoramento.md`.

Histórico anterior de cada skill: `skills/<skill>/CHANGELOG.md`.
