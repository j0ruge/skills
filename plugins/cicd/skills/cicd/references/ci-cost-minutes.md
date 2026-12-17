# Custo de minutos do GitHub Actions — medir antes de cortar

Referência para quando a **cota de Actions** é a restrição, não a corretude do pipeline. O resto da
skill trata de pipeline quebrado; aqui o pipeline funciona e o problema é o que ele cobra.

Tema unificador: **o custo não é proporcional ao tempo de execução** — ele é proporcional ao número
de jobs em runner hospedado, e boa parte do trabalho pode migrar para capacidade que a organização
já paga e mantém ociosa.

> **Quando ler este arquivo (sintomas-chave por seção):** a restricao e a **cota de minutos**, nao um pipeline quebrado — "estamos no limite do Actions", "como economizar", "rodar CI so em producao". Tema: o custo **nao** e proporcional ao tempo de execucao. Sintomas-chave: (§1) otimizaram a duracao dos jobs e a fatura nao cedeu — o GitHub arredonda **cada JOB para cima ao minuto**, entao job de 51s custa 1 min e paralelizar em dois jobs ADICIONA um minuto; (§2) `/actions/runs/<id>/timing` reportando `billable.UBUNTU.total_ms: 0` com `run_duration_ms` de minutos — numero enganoso que faz concluir "nao gastamos nada"; medir por `/actions/runs/<id>/jobs` com `runner_group_name` (`GitHub Actions`=cobrado, `Default`=self-hosted/gratis), e lembrar que `gh api /repos/.../actions/runners` **nao lista runner de organizacao** (lista vazia nao prova ausencia — confirme pelo `runner_name` de um deploy que concluiu); (§3) o mesmo SHA testado tres vezes (PR → push develop → tag) e `paths-ignore` que so paga no `push` (em `pull_request` o filtro avalia o diff inteiro do PR, entao so pula um PR 100% documentacao); (§4) o que PARECE economia e nao e — a composite action da licao 43 cura *drift*, o job continua rodando e a economia e zero; e `cache: 'yarn'` configurado nao garante cache quente (entradas expiram em 7 dias; confira `/actions/cache/usage`). Complementa a licao 7 (lint local antes do push), que e a mesma ideia vista pelo lado do desperdicio.

---

## Sumário

- [1. O modelo de custo (as três regras que decidem tudo)](#1-o-modelo-de-custo-as-três-regras-que-decidem-tudo)
- [2. Como medir — e a armadilha que invalida a medição](#2-como-medir--e-a-armadilha-que-invalida-a-medição)
- [3. Alavancas, por retorno sobre risco](#3-alavancas-por-retorno-sobre-risco)
  - [(a) Mover jobs cobrados para o self-hosted ocioso — maior economia](#a-mover-jobs-cobrados-para-o-self-hosted-ocioso--maior-economia)
  - [(b) `paths-ignore` — no `push`, onde ele paga](#b-paths-ignore--no-push-onde-ele-paga)
  - [(c) O mesmo commit testado três vezes](#c-o-mesmo-commit-testado-três-vezes)
  - [(d) Fundir jobs pequenos](#d-fundir-jobs-pequenos)
  - [(e) Gate local de pre-push](#e-gate-local-de-pre-push)
- [4. O que NÃO economiza (e parece que sim)](#4-o-que-não-economiza-e-parece-que-sim)
- [5. Quando a cota acaba de verdade — o job que não parece bloqueio](#5-quando-a-cota-acaba-de-verdade--o-job-que-não-parece-bloqueio)
  - [Assinatura](#assinatura)
  - [Onde a mensagem realmente está](#onde-a-mensagem-realmente-está)
  - [O que continua funcionando](#o-que-continua-funcionando)
  - [O sósia: workflow inválido produz quase a mesma assinatura](#o-sósia-workflow-inválido-produz-quase-a-mesma-assinatura)
  - [Diagnóstico em uma linha](#diagnóstico-em-uma-linha)
  - [5a. Deploy manual enquanto o bloqueio dura — e os dois falsos verdes do caminho](#5a-deploy-manual-enquanto-o-bloqueio-dura--e-os-dois-falsos-verdes-do-caminho)
  - [5b. Sair do Actions de vez: os secrets do environment não se leem](#5b-sair-do-actions-de-vez-os-secrets-do-environment-não-se-leem)
- [6. Checklist rápido](#6-checklist-rápido)

## 1. O modelo de custo (as três regras que decidem tudo)

| Regra | Consequência prática |
| ----- | -------------------- |
| Repositório **privado** consome a cota; **público** é gratuito | Um repo que virou privado passa a cobrar sem nenhuma mudança no workflow |
| O GitHub arredonda **cada JOB para cima, ao minuto** | Um job de 51s custa **1 minuto cheio**; dois jobs de 20s custam 2 minutos |
| Runner **self-hosted não consome cota** | Jobs movidos para lá custam **zero**, qualquer que seja a duração |

**Corolário não óbvio:** a **contagem de jobs** é uma alavanca de custo independente da duração.
Dividir um job em dois (por clareza, por paralelismo) adiciona um minuto faturado mesmo que o
trabalho total seja idêntico. O instinto de "paralelizar para ficar mais rápido" **aumenta a conta**
— compra wall-clock com minutos.

Multiplicadores por SO: Linux **1x**, Windows **2x**, macOS **10x**. Se há job em macOS, ele domina
a conta sozinho e é o primeiro lugar a olhar.

---

## 2. Como medir — e a armadilha que invalida a medição

**A armadilha:** o endpoint de timing pode reportar zero faturável para uma execução que
claramente rodou.

```console
$ gh api /repos/<owner>/<repo>/actions/runs/<id>/timing
{"billable":{"UBUNTU":{"total_ms":0,"jobs":2,"job_runs":[...]}},"run_duration_ms":322000}
```

`total_ms: 0` com `run_duration_ms: 322000` (5m22s) e `jobs: 2`. Quem confia nesse número conclui
"não estamos gastando nada" e para de investigar — exatamente a conclusão errada.

**Medição confiável — por job, com o grupo do runner:**

```bash
ID=$(gh run list --limit 1 --workflow="CD Staging" --json databaseId -q '.[0].databaseId')
gh api "/repos/<owner>/<repo>/actions/runs/$ID/jobs" \
  -q '.jobs[] | [.name, .runner_group_name, (((.completed_at|fromdate)-(.started_at|fromdate))|tostring)+"s"] | @tsv'
```

```text
CI                GitHub Actions   90s     ← hospedado  → COBRADO (2 min)
Build & Push      GitHub Actions   83s     ← hospedado  → COBRADO (2 min)
Deploy Staging    Default          47s     ← self-hosted → grátis
```

**`runner_group_name` é a chave de isolamento**: `GitHub Actions` = runner hospedado (cobrado);
`Default` (ou grupo próprio) = self-hosted (grátis). Some as durações dos hospedados **arredondando
cada uma para cima** — é isso que aparece na fatura.

**Billing de organização:** `GET /orgs/<org>/settings/billing/actions` responde **410 Gone**
(endpoint movido) e a rota atual exige escopo `admin:org`. Sem ser admin da org, a medição por job
acima é o caminho — e é suficiente para priorizar.

**Runners disponíveis:** `gh api /repos/<o>/<r>/actions/runners` lista **só os de repositório**.
Um runner de **organização** não aparece ali, e concluir "não existe runner" a partir dessa lista
vazia é erro comum — confirme pelo `runner_name` de um deploy que concluiu:

```bash
gh api "/repos/<o>/<r>/actions/runs/$ID/jobs" -q '.jobs[] | select(.runner_group_name=="Default") | .runner_name'
```

---

## 3. Alavancas, por retorno sobre risco

### (a) Mover jobs cobrados para o self-hosted ocioso — maior economia

Em muitos setups o self-hosted só executa o job `deploy` (dezenas de segundos por dia) enquanto
`build-and-push` e o gate de CI queimam minutos no hospedado. Não há nada nesses jobs que exija
runner hospedado.

```yaml
build-and-push:
  runs-on: [self-hosted, staging]    # era: ubuntu-latest
```

⚠️ **A migração custa mais do que trocar o `runs-on`.** O runner hospedado é uma imagem curada
com toolchain pré-instalada e uma topologia de rede específica; o self-hosted não é nada disso.
Numa migração real medida, o job levou **cinco execuções** para ficar verde — e o que quebrou não
foi o que se esperava. **`self-hosted-job-migration.md` (roteado pelo SKILL.md) é o runbook dessa parte**; o
resumo, na ordem de risco medida:

| # | Verificar | Sintoma |
| - | --------- | ------- |
| 1 | **Toolchain que o hospedado dá de graça** (`yarn`, `pnpm`, `jq`, `ss`, `ip`) | `setup-node` com `cache: 'yarn'` morre com `Unable to locate executable file: yarn` — a action invoca o binário para montar a chave do cache |
| 2 | **Como o job alcança um `services:` container** | `P1001` / `Connection refused` **com o container `healthy`** — se o runner for conteinerizado, `127.0.0.1` é o loopback dele, não o host onde `-p` publicou |
| 3 | **Versão do runner**, se pensar em `container:` | `exec: "/__e/node24/bin/node": no such file` — o `checkout` nem executa |
| 4 | Step de **limpeza de workspace** replicado | `fatal: missing blob object` no `checkout` (ver `troubleshooting-shared.md`) |
| 5 | Docker disponível para `services:` | raro na prática: no host que já faz deploy, `Initialize containers` costuma passar de primeira |
| 6 | **Um runner executa um job por vez** | jobs antes paralelos serializam; com `needs:` encadeado o wall-clock muda pouco |

O **build da imagem passa a usar CPU/disco do host de deploy**. Em compensação o cache de camadas
fica quente e o `docker push` sai da rede do runner hospedado.

Uma nota operacional que vale por si: **"movido para self-hosted" não é "funciona em
self-hosted".** Um workflow cujo `runs-on` foi trocado e que ainda não executou carrega
configuração não testada — se você migrar `ci.yml` e o job `ci` do `cd-staging.yml`, corrija os dois
em paralelo, senão o merge redescobre cada armadilha uma por vez.

Rollout: **staging primeiro**, observar um deploy real, só então produção.

### (b) `paths-ignore` — no `push`, onde ele paga

A lição 57 cobre `on.push.paths-ignore` para não redeployar em commit de documentação. O filtro
também existe em `pull_request`, mas com outra semântica — e é ela que decide onde ele paga:

```yaml
on:
  pull_request:
    branches: [develop, main]
    paths-ignore: ['**/*.md', 'docs/**', 'specs/**', '.claude/**']
  push:
    branches: [develop]
    paths-ignore: ['**/*.md', 'docs/**', 'specs/**', '.claude/**']
```

🔴 **A economia em `pull_request` é bem menor do que parece.** O filtro tem semânticas
diferentes por evento:

| Evento | O que o filtro avalia |
| ------ | --------------------- |
| `push` | os arquivos **daquele push** — um commit só de docs pula, mesmo num branch cheio de código |
| `pull_request` | o diff **INTEIRO** do PR (`base...head`), não o último push |

Ou seja: num PR que toca código, **todo** commit posterior dispara o CI, inclusive um que mexa só em
`.md`. Medido: um commit tocando apenas `.claude/**` e `docs/**` disparou o run completo num PR de
148 arquivos. O filtro em `pull_request` só pula um PR cujos arquivos sejam **todos** documentação —
raro. A alavanca real está no `push` (não redeployar por commit de doc), e é lá que ela paga.

Em repositório com documentação viva (ADRs, notas, specs, artefatos de QA) metade dos commits pode
ser só `.md`, o que torna o ganho no `push` significativo mesmo assim.

Não aplique em workflow disparado por **tag** (`on.push.tags`): filtro de path com tag tem semântica
confusa e o deploy de release não deve ser pulável.

#### O outro lado da moeda: `paths-ignore` também pula o push que não altera arquivo nenhum

🔴 **É assim que uma branch de ambiente nasce sem deploy.** Criar `staging` apontando para um commit
que já existe é um push com **zero arquivos alterados**. O filtro pula quando *todos* os arquivos do
push casam com a lista — com nenhum arquivo, a condição é **vacuamente verdadeira** e o workflow não
dispara. Nada falha, nada fica vermelho: o `gh run list` continua mostrando os runs antigos, e o
silêncio se parece exatamente com "deploy ok".

Reproduz num `cd-staging.yml` que acabou de migrar de `branches: [develop]` para `branches: [staging]`:
a branch criada com `git push origin origin/develop:refs/heads/staging`, merge correto, runner
self-hosted **online** — e nenhum run aparece.

Dois agravantes que fecham a saída:

- **Commit vazio não resolve.** `git commit --allow-empty` também não altera arquivo, então cai na
  mesma condição.
- **A [documentação oficial do GitHub][gh-events] não cobre o caso.** Ela documenta o filtro para
  pushes comuns e o *fail-open* de pushes gigantes, mas não diz o que acontece quando o diff é
  vazio. Não adianta procurar: confirme empiricamente com `gh run list --workflow=<wf> -L 3`.

O conserto é uma válvula permanente — e o detalhe de ordem é o que decide se ela existe quando você
precisa dela:

```yaml
on:
  push:
    branches: [staging]
    paths-ignore: ['**/*.md', 'docs/**', 'specs/**', '.claude/**']
  # Push com ZERO arquivos alterados (criar a branch, commit vazio) casa
  # vacuamente com o paths-ignore acima e NAO dispara. Este e o unico caminho:
  #   gh workflow run cd-staging.yml --ref staging
  workflow_dispatch:
```

⚠️ **`workflow_dispatch` precisa já estar no commit para onde a branch aponta** — o GitHub lê o
workflow do ref, então adicioná-lo *depois* de cortar a branch não dá botão nenhum para apertar.
Ordem correta: somar o `workflow_dispatch` na branch de origem, mesclar, e só então cortar a branch
de ambiente. Sem ele, a única saída é empurrar um commit que altere um arquivo fora do
`paths-ignore` — o que suja o histórico da branch de ambiente com conteúdo que não veio da promoção.

[gh-events]: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows

### (c) O mesmo commit testado três vezes

Blueprint comum: `ci.yml` no PR, job `ci` no `cd-staging.yml` (push em `develop`) e outro job `ci`
no `cd-production.yml` (tag). O mesmo SHA passa pelo mesmo lint/test **três vezes**.

Ordem de preferência:

1. **Mover os jobs de CI do CD para self-hosted** (alavanca *a*) — mantém os três gates e zera o
   custo dos dois últimos. Preferível, porque o gate de CD é o que protege contra push direto no
   branch protegido (lição 44).
2. Se o self-hosted não puder rodá-los, **remover o job `ci` do `cd-staging.yml`** (o `develop` só
   recebe PR mergeado) e **manter** o do `cd-production.yml` como último portão antes da tag.

### (d) Fundir jobs pequenos

Por causa do arredondamento, dois jobs de menos de um minuto custam 2 minutos. Fundir `lint` e
`test` num job só economiza ~1 minuto por execução. Custo: perde o paralelismo e o sinal
vermelho/verde separado — e, se o time usa **required checks** por nome de job, fundir **quebra a
branch protection** até os nomes serem reconfigurados.

### (e) Gate local de pre-push

Falha de lint/formatação descoberta no CI custa o run inteiro. Rodar `lint`, `format --check` e
typecheck antes do push elimina essas execuções. É a alavanca de maior retorno por esforço quando o
histórico mostra várias execuções seguidas falhando no mesmo passo barato.

🔴 **Gate local verde não impede o run: o push no head de um PR aberto dispara o CI inteiro.** Com
`on.pull_request` no `ci.yml`, cada push no branch que é head de um PR aberto para um branch do
gatilho gera um `pull_request` `synchronize`. Conta também o `gh pr merge` de um PR filho cuja base é
esse branch: o merge é um push nele. Medido num repo privado com jobs em `ubuntu-latest`: o merge do
filho e, depois, um commit de correção dispararam dois runs, ~21 min e ~13 min cobrados (o segundo
cancelado com `gh run cancel`), com o gate local já verde. Medido em 17/12/2026, somando os jobs
de `/actions/runs/<id>/jobs` com o arredondamento ao minuto do §1.

A prevenção, pela página *Skipping workflow runs* da documentação do GitHub, ainda **não medida** num
push:

- `[skip ci]`, `[ci skip]`, `[no ci]`, `[skip actions]` ou `[actions skip]` na mensagem do commit do
  push, ou do commit HEAD do PR, pula os workflows de `push` e `pull_request`. Não pula
  `pull_request_target`. Alternativa: o trailer `skip-checks: true`, no fim da mensagem.
- O marcador vai só nos commits empurrados para o branch do PR. O merge no branch protegido entra
  por merge commit, com a mensagem padrão e sem o marcador: num squash ou rebase, a mensagem do
  commit marcado vira a do branch de destino e pula o gatilho `push:` que roda o gate no merge
  (lição 44).
- O commit de merge do `gh pr merge` é escrito pelo GitHub. Para ele levar a instrução, passe-a em
  `--subject` ou `--body`. Esse commit é novo: o gate local não o testou, então rode o gate nele antes
  de pular o CI.
- Pela mesma doc, o check de um workflow pulado fica `Pending`, e um PR que exige esse check fica
  bloqueado até um commit sem a instrução. Confira na branch protection do alvo antes de adotar.

---

## 4. O que NÃO economiza (e parece que sim)

- **Composite action para deduplicar o gate de CI (lição 43).** Ela resolve *drift* entre `ci.yml` e
  o re-gate do CD — os passos deixam de divergir. Mas **o job continua existindo e rodando**: a
  economia é zero. Deduplicar *código* de workflow e deduplicar *execução* são coisas diferentes; só
  a segunda aparece na fatura.
- **`cache: 'yarn'` / `cache: 'npm'` configurado.** Configurar não garante cache quente: entradas do
  Actions Cache **expiram após 7 dias sem acesso**. Em repositório de baixo tráfego, todo run começa
  frio mesmo com o `cache:` correto. Confirme antes de contar com ele:

  ```bash
  gh api /repos/<o>/<r>/actions/cache/usage \
    -q '"\(.active_caches_count) entradas, \(.active_caches_size_in_bytes/1048576|floor) MB"'
  ```

  `0 entradas` significa que todo `install` está baixando tudo, sempre.
- **`cancel-in-progress`.** Vale ter (evita runs supersedidos), mas só corta desperdício de pushes
  em rajada — não muda o custo do caminho feliz.
- **Reduzir a duração de um job que já roda em menos de um minuto.** O arredondamento come a
  otimização inteira: de 51s para 20s continua custando 1 minuto.

---

## 5. Quando a cota acaba de verdade — o job que não parece bloqueio

Tudo acima é sobre gastar menos. Esta seção é sobre o dia em que a conta fecha: pagamento recusado,
ou spending limit atingido. **O sintoma não se parece com cobrança** e custa uma investigação
inteira se você não o reconhece.

### Assinatura

Um job em runner **hospedado** aparece assim:

| Campo | Valor |
| ----- | ----- |
| `conclusion` | `failure` |
| `steps` | **lista vazia** |
| `runner_name` | **vazio** |
| duração | ~3 segundos |
| log do job | **não existe** — `gh run view --log-failed` responde `log not found` |

Três jobs "falhando" ao mesmo tempo, em ~3s, num commit que passava ontem, tem essa cara — e a
leitura instintiva é "quebrou o build". Não quebrou: **o job nunca iniciou**.

### Onde a mensagem realmente está

O log não existe porque nada rodou. A explicação vive nas **annotations do check-run**, que nenhum
comando de log alcança:

```bash
gh api /repos/<owner>/<repo>/check-runs/<job_id>/annotations \
  -q '.[] | [.annotation_level, .message] | @tsv'
```

```
failure   The job was not started because recent account payments have failed or your
          spending limit needs to be increased. Please check the 'Billing & plans'
          section in your settings.
```

A mensagem é ambígua de propósito — cobre pagamento recusado **e** limite de gasto, que têm curas
diferentes. Só a página de billing da conta distingue.

### O que continua funcionando

**Runners self-hosted não passam pela cota**, então jobs neles seguem rodando. Isso torna a
alavanca §3a mais do que economia: com o hospedado bloqueado, mover o gate de CI para self-hosted é
o que faz o gate **existir**. Um `ci.yml` em `ubuntu-latest` sob bloqueio não reprova nada — ele
simplesmente não roda, e o PR fica sem rede de segurança sem que ninguém perceba.

⚠️ **Ordem de rollout sob bloqueio:** migre e observe **staging** primeiro. E não esqueça o
`cd-production.yml` — se ele ficar em `ubuntu-latest`, o bloqueio só aparece no dia da tag de
release, que é o pior momento possível para descobrir.

### O sósia: workflow inválido produz quase a mesma assinatura

Medido em 15/09/2026. Um YAML que o GitHub **não consegue parsear** também gera run vermelho com
zero jobs e `log not found` — e a leitura instintiva, para quem conhece a seção acima, passa a ser
"conta bloqueada". Foi o que aconteceu: a primeira hipótese foi billing, e estava errada.

O que separa os dois é o **`.name` do run**, que a assinatura acima não usa:

| Sinal | Cota esgotada | Workflow inválido |
| ----- | ------------- | ----------------- |
| `.name` do run | nome legível do workflow (`CD Staging`) | **o caminho do arquivo** (`.github/workflows/cd-staging.yml`) |
| `.jobs` | existem, com `runner_name` vazio | **lista vazia — nenhum job** |
| onde está a causa | annotations do check-run | `actionlint` local, aponta linha e coluna |
| cura | billing | corrigir o YAML |

O GitHub usa o caminho como nome porque não conseguiu ler o `name:` de dentro do arquivo. É um
sintoma barato e inequívoco, e é o primeiro a consultar.

⚠️ **Um workflow inválido não é um CI vermelho — é um deploy que não acontece.** Ele não dispara
nem nos gatilhos que deveria: o push na branch de deploy não gera run, o merge aparece concluído e
o ambiente segue servindo a imagem antiga. Vermelho alguém vê; silêncio, não.

### Diagnóstico em uma linha

Comece pelo `.name` do **run**, não pelos jobs — o one-liner antigo não conseguia distinguir os
dois casos:

```bash
gh api "/repos/<o>/<r>/actions/runs/<id>" -q '[.name, .path, .conclusion] | @tsv'
# `.name` == `.path`  -> workflow INVALIDO (rode `actionlint`)
# `.name` legivel     -> siga para os jobs:
gh api "/repos/<o>/<r>/actions/runs/<id>/jobs" \
  -q '.jobs[] | [.name, (.runner_name // "VAZIO"), (.steps|length), .conclusion] | @tsv'
```

`VAZIO` + `0` steps = bloqueio de conta. `runner_name` preenchido = falha real, vá ler o log.

🔴 **Saída vazia do segundo comando não é "não deu para medir" — é o próprio sinal.** Ele itera
`.jobs[]`, e no workflow inválido essa lista é vazia: o `jq` não imprime linha nenhuma, nem
`VAZIO`, nem `0`. Um sensor que emudece onde deveria acusar é indistinguível de um que não rodou.

### 5a. Deploy manual enquanto o bloqueio dura — e os dois falsos verdes do caminho

Com o CD morto pelo bloqueio, a promoção precisa sair da máquina do operador. A receita que
funcionou, espelhando o job `deploy` em vez de improvisar:

1. **Gate local** com os mesmos passos das composite actions de CI, e o resultado publicado como
   status de commit (`gh api -X POST repos/<o>/<r>/statuses/<sha> -f context=local/ci …`), que não é
   Actions e não passa pela cota. O sha precisa já estar no GitHub: antes do push, a API responde
   `HTTP 422: No commit found for SHA`, que não é falha do gate nem do token. A ordem é gate no sha,
   push e status, relido em `gh api repos/<o>/<r>/commits/<sha>/statuses`. Medido em 2026-11-09, num
   repositório privado sem Actions: o POST antes do push deu 422, e o mesmo POST depois deu `success`.
2. **Build e push local com as tags do pipeline** (`sha-<short>` + móvel). O token do `gh`
   normalmente **não** tem `write:packages`: `gh auth refresh -h github.com -s write:packages` é
   interativo, então quem roda é o humano. Os `build-args` saem do workflow, e um `VITE_*` que
   é secret (client ID OIDC) pode ser lido do **bundle servido**, porque já é público lá. Grave em
   arquivo sem imprimir.
3. **Deploy dentro do container do runner**, no workspace do CD, onde o compose e o contexto de
   `docker login` são os mesmos. O `.env` que o CD gera a partir dos secrets **não persiste** entre
   runs. Reconstrua-o a partir dos containers vivos (`docker inspect --format '{{range
   .Config.Env}}{{println .}}{{end}}'`), imprimindo só nome e comprimento de cada chave, e confira
   que a senha do banco casa com a embutida no `DATABASE_URL` vivo antes de subir.
4. **Prove pelo container**, nunca pelo exit code do script: `Created` e `Config.Image` mudaram, e
   o bundle servido por HTTPS mudou de hash.

Por que o passo 4 é regra, e não zelo: **os dois falsos verdes desta receita foram medidos.**

- **`docker compose run` sem `-T` consome o stdin.** Um script passado por `bash -s < deploy.sh`
  chega até o `compose run … prisma migrate deploy`, que lê o **resto do script** como entrada. O
  bash chega ao EOF e sai **0** logo depois da migration, sem ter feito `up`. O container seguia
  com o `Created` do dia anterior. Rode o script por arquivo (`docker cp` + `bash /tmp/x.sh
  </dev/null`) e use `run -T … </dev/null`.
- **O ansible ad-hoc ignora `stdin=` em forma livre.** Com `-a "cmd='…' stdin=…"`, o valor não
  chega e o `docker login --password-stdin` não loga nada. O `config.json` do runner mantém o
  `mtime` antigo, e o pull responde `denied`. Em JSON chega:
  `-a '{"cmd":"…","stdin":"{{ lookup(\"pipe\",\"gh auth token\") }}"}'`. Prove a entrega com
  `"cmd":"wc -c"` (conta os bytes, sem imprimir o token). O `lookup` roda **localmente**, então o
  valor nunca aparece no comando da transcrição.
- **E a `lookup('file')` de um JSON não entrega JSON.** O Jinja do ansible interpreta o conteúdo e
  passa um dict Python, com aspas simples, e o `json.load` do outro lado morre com `Expecting
  property name enclosed in double quotes`. Para entrada estruturada (lista de contas com senha, por
  exemplo), grave o arquivo em **base64** (`… | base64 -w0 > entrada.b64`, com `umask 077`) e
  decodifique no script. O Jinja não mexe numa string base64.

Quando o pipeline voltar, o branch de ambiente precisa refletir o que está servindo: promova por PR
com merge commit mesmo sabendo que o run vai morrer em 3 s, e diga isso no corpo do PR.

### 5b. Sair do Actions de vez: os secrets do environment não se leem

Quando a decisão é **não voltar** ao Actions (deploy por script da estação ou por um agente no
host), o primeiro bloqueio é dos segredos: a API devolve o **nome** de cada secret do environment,
nunca o valor (`gh api repos/<o>/<r>/environments/<env>/secrets` traz `name` e datas, e não há rota
que devolva `value`). O GitHub só os entrega a um job, e se você não vai rodar job, as únicas cópias são
as que estão **em uso** — os containers no ar.

1. **Capture dos containers no ar**, sem imprimir: `docker exec <c> printenv <VAR>` direto para um
   arquivo `0600`, e para senha embutida numa URL, extraia por `sed` no próprio host.
2. **Prove cada senha antes de guardá-la**, por TCP: `psql -h 127.0.0.1 -U <papel> -c 'select current_user'`
   dentro do container do banco. O socket local costuma ser `trust` e aceita senha errada;
   `-h 127.0.0.1` força a autenticação. Medido em 2026-10-13: as duas senhas responderam,
   cada uma pelo papel certo.
3. **Guarde num arquivo root-only no host** (`0600`, fora da cópia do compose, montado `:ro` no
   executor) e mantenha uma cópia cifrada fora do host (vault do Ansible, cofre de senhas). O
   executor relê o arquivo a cada uso: rotacionar é trocar uma linha.
4. **Edite por chave, nunca reescreva o arquivo.** Duas origens (o vault para os segredos da
   aplicação, um prompt para o token do executor) e uma receita que reescreve o arquivo inteiro
   apagam a linha da outra, calada. Medido em 2026-10-13, numa revisão: repetir o `copy` do
   runbook apagaria o `GITHUB_TOKEN` do agente, e o laço seguiria `healthy` (lição 116). Use
   `lineinfile` por `regexp: '^NOME='`, ou `sed -i` por chave.

O token do executor merece escopo próprio: o PAT clássico que o runner usava (`repo` em **todos**
os repositórios do dono) fica ao alcance de todo `postinstall` que o gate roda. Prefira
fine-grained, só do repositório, com `Contents: read` e `Commit statuses: write`.

## 6. Checklist rápido

- [ ] O repositório é privado? (se público, não há o que economizar)
- [ ] Medi por job com `runner_group_name`, sem confiar em `billable.total_ms`?
- [ ] Há runner self-hosted ocioso que poderia rodar `build`/`ci`?
- [ ] `paths-ignore` está no gatilho de **push** (onde ele paga)? Em `pull_request` ele só pula um PR 100% documentação — ver §3b
- [ ] O mesmo SHA roda CI mais de uma vez? Quantas?
- [ ] Há job em macOS/Windows (multiplicador 10x/2x)?
- [ ] O cache tem entradas ativas, ou está expirando entre execuções?
- [ ] Falhas repetidas de lint/format no histórico sugerem gate local ausente?
- [ ] Vou dar push (ou `gh pr merge` de um PR filho) no head de um PR aberto com o gate local já verde nesse commit? `[skip ci]` só nos commits do branch do PR, merge no branch protegido por merge commit sem o marcador, conferindo os checks obrigatórios (§3e)
- [ ] Antes de migrar um job para self-hosted, passei o pré-voo de `self-hosted-job-migration.md`?
- [ ] Se um job "falhou" em ~3s sem steps e sem runner: conferi as **annotations** antes de culpar o código? (§5)
