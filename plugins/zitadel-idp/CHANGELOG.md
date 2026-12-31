# Changelog — zitadel-idp

## [0.28.7] — 2026-12-31

### Added

- **O escopo para chamar a API do próprio Zitadel com o token da pessoa** (`token-validation.md` §"Calling Zitadel's own
  API as the signed-in user", com a linha do `/auth/v1` em `api-cheatsheet.md` e o Quirk 63 em `quirks.md` apontando para
  lá). **O quê**: trocar a própria senha ou a própria foto pelo app exige `urn:zitadel:iam:org:project:id:zitadel:aud`, de
  preferência num token à parte. **Por quê**: a skill listava essas rotas sem dizer que token usar. Sintoma que teria
  evitado: `401` com um token que o backend do app aceita, e que em `/auth/v1` vem como `AUTH-7fs1e`, sem citar o `aud`.

Medido em 2026-12-31 num Zitadel v4.15.0 descartável, com token opaco e JWT.

## [0.28.6] — 2026-12-30

### Fixed

- **O `sub` não serve de nome** (Quirk 11 no `SKILL.md` e em `quirks.md`; tabela, código e armadilhas de
  `token-validation.md`; código de `troubleshooting.md`). **O quê**: a cadeia de reserva do nome terminava em `sub`; agora
  termina em `null`. A falta do nome segue sem virar 401. **Por quê**: o access token do Zitadel não traz nome, então a
  reserva era o caso comum, e o número da conta ia para a tela e para o registro de auditoria como nome da pessoa.

### Added

- **Receita "Showing the author's name in an audit trail"** (`token-validation.md`). **O quê**: uma tabela `sub` → nome,
  juntada na leitura e preenchida pelo userinfo sem o pedido esperar, com o `sub` da resposta comparado ao do token.
  **Por quê**: um texto desaconselhava o userinfo e o outro o indicava, e nenhum dizia como. O padrão foi provado só com
  provedor simulado, e a receita diz isso.

## [0.28.5] — 2026-12-30

### Added

- **A renovação recusada com `invalid_scope`** (receita em `spa-recipes.md`, linha em `token-validation.md`, rota no
  `SKILL.md`). **O quê**: `urn:zitadel:iam:org:project:roles` é nome de claim; o login o aceita calado, e a renovação que o
  repete leva 400. **Por quê**: dois produtos estavam assim, e nenhum teste via, porque todos simulavam o provedor. Só o
  login real em staging mostrou. Os papéis vêm sem esse escopo.

## [0.28.4] — 2026-12-30

### Fixed

- **Reusar o refresh token não revoga a sessão** (Quirk 37, no `SKILL.md`, em `quirks.md`, `spa-recipes.md` e
  `troubleshooting.md`). **O quê**: a skill dizia que o Zitadel revoga a sessão inteira quando o mesmo refresh token é
  usado duas vezes. Medido num v4.15.0 descartável: a segunda troca é recusada (`RefreshTokenInvalid`), e os tokens da
  primeira continuam valendo. **Por quê**: a frase mandava procurar no IdP uma queda que quem faz é a SPA, ao ler a
  recusa como sessão encerrada. As três camadas da receita seguem certas; o motivo delas mudou.

## [0.28.3] — 2026-12-30

### Fixed

- **O prazo do token é da instância, não do app** (`token-validation.md` §"Common pitfalls"). **O quê**: a skill mandava
  aumentar um `accessTokenLifetime` "on the OIDC app (max 24h)", campo que não existe no app. **Por quê**: quem seguia a
  linha procurava o campo no app errado, e quem o achava na instância não sabia que a mudança atinge todos os apps.

### Added

- **Receita "Token lifetimes (instance-wide)"** (`api-cheatsheet.md`, com rota no `SKILL.md`): leitura e escrita em
  `/admin/v1/settings/oidc`, os quatro prazos obrigatórios (`INST-10sxks`), o no-op (`COMMAND-0pk2nu`) e o que conferir em
  cada app antes de encurtar. Medido em 2026-12-30 num Zitadel v4.15.0 descartável.
- **Receita "Renew without unmounting the screen"** (`spa-recipes.md`): o `signinSilent` liga o `isLoading`, a guarda de
  rota desmonta a página e o formulário aberto se perde. Achado em dois produtos que copiavam o mesmo invólucro.

## [0.28.2] — 2026-12-29

### Fixed

- **Como liberar a conta bloqueada pelo lockout** (Quirk 58, no `SKILL.md` e em `quirks.md`). **O quê**: quem libera é o
  `UserService/UnlockUser`; o `SetPassword` do administrador responde `200` e a conta segue `USER_STATE_LOCKED`. Em conta
  não bloqueada, o `UnlockUser` responde `400 COMMAND-olb9vb0oca`. **Por quê**: o quirk descrevia o bloqueio e não dizia
  a saída, e a saída intuitiva parece ter dado certo. Sintoma que teria evitado: senha trocada com `200` e a pessoa
  ainda recusada com `SESSION-Gj4ko`.
- **O ID do no-op não é sempre `COMMAND-1m88i`** (Quirk 20, `api-cheatsheet.md` e `api-v1-to-v2-mapping.md` §5). **O quê**:
  duas frases estendiam o `COMMAND-1m88i` às policies e a todo `Update*`. A lockout policy da instância responde
  `INSTANCE-0psjF`. Entrou a receita dela em `api-cheatsheet.md` §"Instance lockout policy": leitura e escrita em caminhos
  diferentes, e o `PUT` que apaga o `maxOtpAttempts` omitido. Os IDs das policies de login e de complexidade de senha
  foram lidos no código da v4.15.0, não medidos. **Por quê**: um bootstrap que só trata `COMMAND-1m88i` para na
  segunda corrida.

Medido em 2026-12-29 num Zitadel v4.15.0 descartável.

## [0.28.1] — 2026-12-22

### Fixed

- **`AddHumanUser` não lê `organizationId`** (Quirks 5 e 27, o segundo também no `SKILL.md`, em `quirks.md`, `api-cheatsheet.md` §"Seed an
  admin user", `api-v1-to-v2-mapping.md` §3 e §4, `role-migration.md` e `troubleshooting.md`). **O quê**: a skill mandava
  pôr `organizationId` no corpo do `AddHumanUser`. O campo certo é `organization.orgId`, ou o header `x-zitadel-orgid`.
  A frase "o header é ignorado na v2" também caiu, porque esta chamada o obedece. **Por quê**: com o nome errado a API
  responde `200` e cria a conta na org do PAT. Num lote real, duas contas nasceram na org errada e tiveram de ser
  apagadas e refeitas. Medido em v4.15.0 nas oito combinações de chamada e campo, com releitura do `resourceOwner`. O
  `CreateUser` exige `organizationId` e responde `400` sem ele. Sintoma que teria evitado: conta criada com `200`
  que não aparece na busca da org certa.

## [0.28.0] — 2026-12-18

### Added

- **Quirk 64: o papel mínimo da conta técnica que só lê grants** (`quirks.md`, índice do `SKILL.md` e a subseção
  "Read-only PAT: a backend that only reads grants" em `api-cheatsheet.md` §"User grants"). **O quê**: um backend
  que resolve os papéis de projeto de outro usuário (Quirks 8 e 55) precisa de uma machine user com PAT, e basta
  fazê-la membro do **projeto** com `PROJECT_OWNER_VIEWER`. A prova do alcance não escreve nada:
  `POST /auth/v1/permissions/zitadel/me/_search` lista `user.grant.read`, `user.read` e `user.global.read` com o
  sufixo `:<projectId>` e nenhum `*.write`; a busca de grants com a org dona do projeto responde `200`; e um `PUT` do
  grant existente com os mesmos `roleKeys` responde `403 AUTH-5mWD2`. **Por quê**: a skill não nomeava papel mínimo,
  e o caminho natural era `ORG_OWNER` ou `IAM_OWNER` (Quirk 57), o que dá a uma busca só de leitura um PAT que cria,
  altera e apaga grants e usuários. Medido em 2026-12-18 numa instância v4 de desenvolvimento. A resposta com
  permissão de escrita é o no-op do grant, `COMMAND-Rs8fy` (`Errors.UserGrant.NotChanged`), e não o `COMMAND-1m88i`
  do Quirk 14, porque o ID do no-op muda por endpoint (Quirk 20): lido em `internal/command/user_grant.go` do Zitadel,
  não medido. Sintoma que
  teria evitado: um PAT de dono da org guardado no `.env` de um backend que só precisava ler.

## [0.27.1] — 2026-12-07

### Fixed

- **`PUT …/oidc_config` substitui a configuração inteira** (Quirk 14 no `SKILL.md` e em `quirks.md`, as duas receitas
  de `troubleshooting.md` e a nota do silent-renew em `api-cheatsheet.md`). **O quê**: a linha do Quirk 14 só falava do
  `COMMAND-1m88i`; agora diz que o PUT não é atualização parcial. As receitas trocam o `...rest` e a lista de campos
  pela sequência GET → mudar só as URIs dentro do `oidcConfig` inteiro → PUT → reler e comparar. **Por quê**: ao
  acrescentar um redirect com o corpo montado de uma lista de campos escolhida à mão, o PUT respondeu `200` e a
  releitura mostrou o `loginVersion: {loginV1: {}}` apagado, o que tira o app do Login UI v1. Reproduzido numa
  instância descartável v4.15.0: o PUT com o `oidcConfig` inteiro do GET, campos só de leitura incluídos, preservou o
  campo. Sintoma que teria evitado: o app que sai do Login UI v1 sem erro nenhum, depois de uma troca de redirect.

## [0.27.0] — 2026-11-25

### Added

- **`scripts/close-public-registration.sh`: fecha as duas chaves do registro público e prova** (Quirk 62, tabela de
  tarefas do `SKILL.md`, `troubleshooting.md` §"Self-registration…"). É a versão genérica do script que fechou o
  registro numa produção e num staging v4.15.0 em 2026-11-25:
  - grava a restrição `disallowPublicOrgRegistration` e o `allowRegister=false`, com os 17 campos da política lidos
    do `GET`;
  - só lê sem `--apply`, e com `--remove-orgs-prefix` apaga a org de teste cujas contas são todas `@example.com` e
    que não tem projeto;
  - pede `IDP` e `PAT_FILE`, sem default, e manda o PAT por um cabeçalho `0600`, nunca por argumento.

  Duas falhas do script de origem, corrigidas aqui:
  - **A segunda corrida reprovava a prova**, que exigia o `allowRegister` como campo mudado mesmo quando ele já
    estava desligado. Medido no staging já fechado: o de origem saiu 1, e este saiu 0, sem escrita.
  - **Uma org com política própria e `allowRegister: true` passava como fechada.** A prova agora relê a política
    de cada org, e reprova nesse caso. Medido num IdP falso: rc 1 com a org aberta, rc 0 com a herança.

  Testado também: `shellcheck` 0, `--help` 0, e três usos inválidos com rc 2. Sintoma que teria evitado: um
  fechamento que parece feito e deixa uma porta aberta, ou um script de segurança que reprova quando tudo está
  certo e ensina a ignorar o vermelho.
- Smoke do Codex refeito na 0.27.0 (codex-cli 0.172.0, `CODEX_HOME` descartável): instalação, descoberta e leitura
  do `SKILL.md` e do script novo pelo cache, sem executá-lo. A linha do `compatibility.md` passa a 16 arquivos.

## [0.26.0] — 2026-11-25

### Added

- **Quirk 63: desativar o usuário de máquina mata os PATs dele de vez** (`quirks.md`, índice do `SKILL.md`,
  `api-cheatsheet.md` §"Provision real accounts by script", passo 1). Na v4.15.0, o handler de tokens apaga os
  tokens do usuário de `auth.tokens` no `UserDeactivated`, `UserLocked` e `UserRemoved`, e não tem caso para o
  `UserReactivated` (`internal/auth/repository/eventsourcing/handler/token.go:233-241`). O PAT segue em
  `projections.personal_access_tokens3`, que é o que o Console lista. Medido em 2026-11-25 numa produção v4.15.0:
  depois de reativar a conta, o PAT antigo deu `401 Errors.Token.Invalid (AUTH-7fs1e)`, e um PAT novo funcionou.
  O passo 1 dizia que reativar "brings the power back": corrigido. Sintoma que teria evitado: uma rodada parada
  num `401`, com o PAT ainda listado no Console e a conta já reativada.
- **A conta que já existe e nunca entrou** (`api-cheatsheet.md`, passo 3). O censo conta os logins em
  `eventstore.events2` pelo `creator` do evento: a prova do passo 4 pela Session API grava o mesmo
  `user.human.password.check.succeeded` de um login, com o usuário de máquina como creator, e o login pelo Login v1
  grava `LOGIN`. A senha temporária vai por `POST /v2/users/{userId}/password` com `changeRequired: true`, e a coluna
  `resets` impede uma segunda senha por cima da que a pessoa já recebeu. Medido em 2026-11-25, só lendo, numa
  produção v4.15.0. Sintomas que teria evitado: a conta nunca usada lida como "entrou uma vez", e um login de
  verdade no primeiro minuto jogado fora por uma janela de tempo.

### Changed

- **Quirk 62: o registro de organização é uma segunda chave, e o fechamento foi medido.** O
  `/ui/login/register/org` lê só a restrição `disallowPublicOrgRegistration` (`register_org_handler.go:41-49`
  responde `404`, `:60-68` responde `409`), e nunca o `allowRegister`. Medido em 2026-11-25 numa produção v4.15.0,
  depois que um robô usou as duas páginas e deixou duas orgs `TestOrg<hex>` e doze contas "Test Worker" em estado
  `6`: as duas escritas deram `200`, só o `allowRegister` mudou dos 17 campos, a página de org passou a `404`, e o
  login seguiu funcionando. A página de pessoa fechada ainda responde `200`, porque o `renderError` desenha o erro
  com esse status (`register_handler.go:58-59`): a prova é o corpo. A frase "Neither change was run" saiu, porque
  as duas mudanças rodaram. O `troubleshooting.md` §"Self-registration…" ganhou a mesma nota. Sintoma que teria
  evitado: o `allowRegister` fechado e a porta de org, a que o robô usou, aberta.
- Smoke do Codex: segue o da 0.20.0 (nenhum arquivo novo, e a contagem de recursos não mudou).
- Dívida que fica: a linha 345 do README da loja ainda diz "54 quirks" (fora deste retrofit).

## [0.25.1] — 2026-11-19

### Changed

- **A conta presa do auto-cadastro se apaga, e o e-mail volta a ficar livre** (Quirk 62, `troubleshooting.md`
  §"Self-registration…" e o passo 3 de `api-cheatsheet.md` §"Provision real accounts by script"). Os três lugares
  diziam que isso "não foi medido". Medido em 2026-11-19 num staging v4.15.0, numa conta de 01/10 na org padrão,
  estado `6`, sem e-mail verificado: antes, só lendo, 0 linhas em `projections.user_grants5` e em
  `projections.sessions8`, e `change_date` igual à `creation_date`. Com o PAT de um membro da instância,
  `DELETE /v2/users/{userId}` respondeu `200`, e o `GET`, `404`. A conta nova, com o mesmo username (o e-mail),
  nasceu na org do projeto, e a senha guardada passou na Session API. Sintoma que teria evitado: a pessoa sem
  acesso, porque ninguém sabia se apagar era seguro, ou uma segunda conta com o mesmo e-mail (Quirk 54).
- **O PAT do provisionamento sai de um arquivo de cabeçalho, e não de argumento** (`api-cheatsheet.md`, passo 1).
  O passo já gravava o token num arquivo `0600`, mas as receitas o mandavam por `curl -H "Authorization: Bearer
  $PAT"`, que o põe na lista de processos e em toda transcrição que registra o comando. Agora: `-H @arquivo`,
  `0600`, apagado no fim, com o `tr` que tira a quebra de linha da colagem. As receitas que já passam
  `-H "Authorization: Bearer $PAT"` ficam como estão (dívida, fora deste retrofit).
- Smoke do Codex: segue o da 0.20.0 (nenhum arquivo novo, e a contagem de recursos não mudou).

## [0.25.0] — 2026-11-19

### Added

- **Quirk 62: o auto-cadastro vem ligado, e sem SMTP prende a pessoa e põe a conta onde o PAT de uma org não vê**
  (`references/quirks.md`; linha 62 no índice do `SKILL.md`; seção nova "Self-registration: the code never
  arrives…" em "SMTP / invitation errors", no `troubleshooting.md`). O `AllowRegister: true` é o default da
  instância (`cmd/defaults.yaml:1150` na `v4.15.0`), e o Login v1 cria a conta na org padrão da instância quando o
  pedido não nomeia org (`determineResourceOwner`, `register_handler.go:44-49`). Medido em 2026-11-19 numa produção
  v4.15.0, só lendo as projeções: nenhuma configuração de SMTP, uma única política de login (a padrão, com
  `allow_register=true`) e três contas em estado 6, sem e-mail verificado, sem grant, na org criada com a
  instância. Uma das pessoas escreveu que "o código de confirmação nunca chega". A skill já tinha o beco sem saída
  do SMTP na criação pelo Console (quirk 35) e a cegueira do PAT de org (quirk 57), mas não o caminho pelo
  autoatendimento, nem o aviso de que ligar o SMTP com o cadastro aberto dá conta verificada a qualquer um (isso
  está marcado como **dedução**). Também do código, e **não executado**: o `PUT /admin/v1/policies/login` copia
  todos os campos do corpo (`login_policy_converter.go:11-31`), então um corpo só com `allowRegister` desliga o
  login por senha. O que fazer com as contas presas não foi medido.
- As três consultas do diagnóstico rodaram como estão no texto num IdP de dev v4.15.0 (rc 0, nenhuma conta
  presa, `ZITADEL` como org padrão). Na produção, rodaram os mesmos joins, sem a coluna `default_org`.

### Changed

- Quirk 35: uma frase depois de "configure SMTP" manda decidir o auto-cadastro antes (quirk 62).
- `api-cheatsheet.md`, "Provision real accounts by script", passo 3: um item sobre a conta do auto-cadastro, que
  só o PAT de membro da instância acha (quirk 57) e que papel nenhum destrava.

### Debt

- O smoke do Codex (`docs/codex/smokes.json`) segue na 0.20.0.
- A seção de detalhes do README (linha 349) ainda diz "54 documented quirks". A tabela, na linha 170, está em 62.

## [0.24.0] — 2026-11-18

### Added

- **Quirk 60: um lote com o e-mail deduzido do nome cria a segunda conta de quem já tinha uma com outra
  grafia** (`references/quirks.md`; linha 60 no índice do `SKILL.md`; um item no passo 3 de "Provision real
  accounts by script", no `api-cheatsheet.md`). A busca por e-mail exato responde "não existe", o lote cria a
  conta com os papéis e nada falha. A quirk 54 também não dispara, porque os e-mails diferem. A pessoa segue
  entrando com a conta antiga, sem papel, e o app que liga uma função a um e-mail aponta para a conta que
  ninguém usa. Medido em 2026-11-18 numa produção v4.15.0, só lendo: de oito endereços deduzidos do nome para o
  lote de 2026-11-10, um duplicou uma conta de 2026-08-09 que diferia numa letra, e outro não era o endereço que
  a pessoa usa. Quem achou os dois foi o censo pelas projeções com regex no radical do nome, e não a busca exata. A
  correção depois do fato (papéis por união na conta antiga, o app apontando para ela, a nova desativada) está
  marcada como **não medida**.
- **Quirk 61: a descoberta do sufixo das projeções pode devolver duas gerações, e a mais velha está
  congelada** (`references/quirks.md`; linha 61 no índice; a consulta do `projections.current_states` na receita
  "who holds which role", no `troubleshooting.md`). Medido em 2026-11-18 na mesma produção: `users13`,
  `instance_features2` e `smtp_configs5` pararam em 2026-05-07, ao lado de `users14`, `instance_features5` e
  `smtp_configs6`, atualizadas no dia. A `users13` tinha 2 linhas e a `users14`, 20. A consulta nova foi rodada
  como está no texto e devolveu `user_grants5` e `users14` do dia e a `users13` de 2026-05-07.

### Debt

- O smoke do Codex (`docs/codex/smokes.json`) segue na 0.20.0, de antes deste retrofit e dos dois anteriores.

## [0.23.0] — 2026-11-10

### Added

- **Quirk 59: o "Add Human User" do Console, com senha inicial, não oferece exigir a troca, e a conta nasce com
  `passwordChangeRequired: false`** (`references/quirks.md`; linha 59 no índice do `SKILL.md`; ponteiro na tabela de
  provisionamento). A opção de senha inicial só mostra Senha e Confirmar Senha. A pessoa fica, para sempre, com uma
  senha que o administrador escolheu e conhece, ao contrário do caminho da API com `password.changeRequired: true`.
  O Console manda a criação por Connect binário, então a captura da requisição não mostra o campo: lê-se a conta
  depois. Medido em 2026-11-10 na v4.15.0: no dev, numa conta descartável apagada depois, o `GET /v2/users/{id}`
  veio sem `passwordChangeRequired`; na produção, uma conta criada à mão no mesmo dia tinha
  `password_change_required = f` na projeção. Forçar a troca depois numa conta assim não foi medido.

### Changed

- **Quirk 53: o idioma não definido aparece como `und` na API v2 e NULL na projeção**, a mesma tag raiz que o claim
  emite como `null`. A lição veio de um erro desta sessão: lido como idioma real, o `und` de três contas de produção
  levou à conclusão de que a SPA as mostraria em inglês, e a projeção e o `spa-recipes.md` desfizeram isso.
- **`api-cheatsheet.md`, "Provision real accounts by script", passo 1:** o `IAM_OWNER` da conta de serviço, que
  estava "não medido", foi dado pelo Console (página de administradores da instância,
  `/ui/console/instance/members`) e provado em produção: a sondagem de orgs viu 2, o lote criou 4 contas e somou
  papel a outras 2. A página só abre para membro da instância, e no dev quem não é caiu no início do Console, sem
  erro. Quem tem papel de instância se lê sem PAT na `projections.instance_members4`. No fim do lote, desativar em
  vez de apagar: o PAT da própria conta respondeu `200` ao `POST /v2/users/{id}/deactivate`, e `401` na chamada
  seguinte; a projeção passou ao estado `2`, e a conta segue membro da instância, inativa.

Gate da auditoria: nenhum `NOVO`. Os INFO de antes (D1, F4) seguem iguais. O smoke do Codex
(`docs/codex/smokes.json`) segue na 0.20.0, atrás desde antes desta versão.

## [0.22.0] — 2026-11-10

### Added

- **O audience e a org dona do projeto, lidos sem PAT** (`references/troubleshooting.md`, §"The bootstrap logs
  `reuse` for everything", parágrafo "The audience and the org that owns the project"; ponteiro na Quirk 47 e na
  linha "no PAT needed" da tabela do `SKILL.md`). O `projectId` é o audience (Quirks 13 e 47) e o `resource_owner` é
  a org que um script de contas precisa (Quirk 55). Os dois são colunas da `projections.projects4`, e num ambiente
  novo ninguém ainda tem PAT para a API. Medido em 2026-11-10 em duas instâncias v4.15.0, com a comparação feita só
  por veredito, sem imprimir valor. No staging, o `AUTH_AUDIENCE` de um backend com login funcionando era o `id` do
  projeto. Na produção, o audience de outro app, com logins reais, também era. O padrão que isso evita: o audience
  de produção ficar "a medir" até alguém conseguir um PAT.

### Fixed

- **Quirk 7: o `orgId` só é numérico quando o Zitadel o gera** (`references/quirks.md`, Gotcha 7 do `SKILL.md` e a
  definição em `references/tenant-org-mapping.md`). A Quirk dizia "numeric like `100000000000000001`". Uma org ou um
  projeto criados por v2 com id determinístico (Quirk 26) ficam com o id que o bootstrap declarou. Medido em
  2026-11-10: na produção (`projections.projects4`) e no dev (`bootstrap.json`), a org e o projeto têm forma de
  UUIDv7 (`019dfeb2-…`), e o `clientId` segue numérico (Quirk 29). O padrão que isso evita: uma validação de org id
  como número, copiada da skill, reprovar um id legítimo. Os exemplos que só contrastam o `orgId` com o `tenantId`
  ficaram como estavam.
- **O PAT do FirstInstance fica legível por todo usuário do host** (`references/docker-compose-bootstrap.md`, §2, e
  uma frase na Quirk 2). O `admin.pat` é o PAT `IAM_OWNER`. Medido em 2026-11-10, num dev v4.15.0, com `stat`: o
  arquivo é `0644`, do uid `1000` (o processo do container), com `ctime` igual ao `mtime` do FirstInstance, ou seja,
  sem `chmod` depois; e o diretório é `0777`, do conserto do próprio §2. A mitigação (`chmod 600` e `chown` sem o
  `0777`) entra marcada como **não verificada**, com o custo dela: o script do host que lê o PAT como outro usuário
  deixa de lê-lo. O `0777` do passo de CI (Quirk 38) não mudou: lá o runner é efêmero e de um usuário só, e esse caso
  não foi medido.

### Notas

- **Gates:** a auditoria da `skill-quality-audit` dá 0 erros e 0 avisos antes e depois, e o `audit_gate.py` não
  acusa `NOVO` nem `SUMIU`. O `validate-versions.py` passa (o único aviso é do `ticket`), e o
  `check_release_sync.py` confere a versão nos quatro lugares e a description em 487 caracteres.
- **Dívida pré-existente que este retrofit não toca:**
  - o smoke Codex em `docs/codex/smokes.json` segue na 0.20.0;
  - o `README.md` segue com "50 gotchas" e "54 documented quirks";
  - os 3 FAILs do `test_codex_distribution` (`bwrap: setting up uid map: Permission denied`) repetem no base
    `c3087b1`, medido com `unittest discover -s tests -p 'test_codex_distribution.py'`, e os outros 77 testes passam.
- **Como reverter:** `git revert` do commit que traz esta entrada.

## [0.21.0] — 2026-11-09

### Added

- **Quirk 57: o PAT de um membro de org só enxerga as orgs dele, e a busca de usuários do v2 diz isso
  com um `200` vazio** (`references/quirks.md`, uma linha no índice do `SKILL.md` e a receita nova em
  `references/api-cheatsheet.md`). Um script que procura por e-mail antes de criar lê o vazio como "a
  conta não existe". Se o username da conta existente é o e-mail, a criação esbarra em `409 User already
  exists (V3-DKcYh)`. Se não é, como na conta criada pelo Console (Quirk 33), a criação passa, e duas
  contas ficam com o mesmo e-mail verificado (Quirk 54). A sonda é o `POST /admin/v1/orgs/_search`, que
  responde `403 AUTH-5mWD2` ao PAT de org.
- **Quirk 58: a senha errada pela Session API conta para a política de lockout**, e a conta bloqueada
  recusa até a senha certa, com `Errors.User.NotActive (SESSION-Gj4ko)`, que parece conta desativada.
  Com a política padrão, ninguém é bloqueado. Fica dito: prove só a senha que acabou de definir.
- **Receita "Provision real accounts by script"** (`references/api-cheatsheet.md`, mais uma linha na
  tabela de tarefas do `SKILL.md`). Ela cobre, em ordem:
  - o PAT de membro da instância, e o usuário de máquina com PAT curto quando nenhum PAT de admin
    está ao alcance;
  - a senha gerada pela política lida da instância, e conferida antes do envio;
  - a busca antes de criar, e a união no grant da conta que já existe;
  - a criação, a senha gravada, o grant, a prova do valor gravado e a releitura.
- **Session API** (`references/api-cheatsheet.md` §Prove a user's password): a prova funciona com a
  troca obrigatória pendente, e não a consome. A senha errada responde `400 COMMAND-3M0fs`.

### Changed

- **Quirk 39:** cada classe tem o seu código de erro. Sem símbolo, o código medido é `COMMA-ZDLwA`, e
  não o `COMMAND-VoaRj` da maiúscula. Case o `400` e o `Password must contain`, nunca um id só.
- **Quirk 56:** um ponto de dado depois de outra escrita. Logo depois do `AddHumanUser`, o
  `GET /v2/users/{id}` já trouxe os valores novos. Depois de um `PUT` de perfil, segue não medido.

- **Por quê:** em 09/11/2026, um projeto escreveu um script de contas para um IdP de produção que
  também atende outros apps. Ele precisava achar as contas que já existem, não duplicar e-mail e provar
  a senha temporária sem bloquear ninguém. Também precisava de um PAT, e o do bootstrap só existia
  como segredo do CI.
- **Evidência:** sondas no IdP de dev (v4.15.0) em 09/11/2026, com contas descartáveis, apagadas e
  relidas com `404`:
  - o PAT de `ORG_OWNER` achou 1 conta na própria org e 0 na outra, que o admin acha;
  - o `orgs/_search` respondeu `403`, e a criação duplicou o e-mail no caso do username truncado;
  - duas senhas erradas sob `maxPasswordAttempts: 2` deixaram a conta `USER_STATE_LOCKED`, e a política
    voltou à padrão (`isDefault: true` relido).
- **Não medido:** o menor papel de instância que basta, e a chamada que torna o usuário de máquina
  membro da instância.
- **Dívida pré-existente que este retrofit não toca:** o smoke Codex em `docs/codex/smokes.json` está
  na 0.20.0. O `README.md` ainda diz "50 gotchas" na tabela de plataformas e "54 documented quirks" no
  detalhe do plugin.
- **Como reverter:** `git revert` do commit que traz esta entrada.

## [0.20.4] — 2026-11-05

### Apelidos de projeto saem do texto

Os apelidos de projeto da limpeza anterior saem do texto, também nas entradas antigas deste arquivo.
Onde a frase dependia do nome, ficou um termo genérico. As medições continuam valendo. O comportamento não muda.

## [0.20.3] — 2026-11-04

### Dados da empresa saem do texto

Nome da empresa, repositórios privados, hosts, e-mails, chaves de ticket, IDs de instância e marca da
instalação de origem viram substitutos fixos (`Acme`, `acme.example`, `QUO-…`), também nas
entradas antigas deste arquivo. As medições continuam valendo, sem identificar a origem. O comportamento não muda.

## [0.20.2] — 2026-10-27

### Fixed

- **As leituras da Quirk 24 não imprimem mais o masterkey** (`references/docker-compose-bootstrap.md`
  §Quirk 24, a entrada 24 de `references/quirks.md`, `references/troubleshooting.md` §Console
  `Failed to fetch` e a linha 24 do índice do `SKILL.md`). Com `--masterkey`, a chave fica nos args do
  processo e em `Args`, `Config.Cmd` e `Config.Env` do `docker inspect`, e três receitas da própria
  skill despejavam um desses campos inteiro: o `{{json .Args}}` do diagnóstico do `--tlsMode` (duas
  vezes) e o `range .Config.Env` que conferia os 32 chars. Agora a flag sai por `grep -o`, o
  comprimento por `awk` e a carga por `ps -o comm`. O exemplo de valor que ilustrava a leitura do
  `Config.Env` saiu junto, porque a receita nova imprime `32`; o `xxd`, que também imprimiria o valor,
  deu lugar ao comprimento. Com `--masterkeyFile`, a seção agora pede tirar a env também.
- **A consulta "quem tem qual papel" traz o e-mail** (`references/troubleshooting.md` §"The bootstrap
  logs `reuse` for everything" e a linha da tabela de tarefas do `SKILL.md`): `users14_humans` entra na
  descoberta (`(_humans)?`) e num `left join`, com `email`, `is_email_verified` e `state`, e o filtro
  passa a ser o prefixo do papel, porque um projeto pode guardar os papéis de vários apps. O
  `change_date` da consulta anterior continua.
- **Por quê:** na promoção da 0.4.4 de um projeto a staging, em 26/10/2026, o login novo
  passou a recusar e-mail fora do domínio da empresa, e era preciso conferir antes o domínio de toda
  conta com papel `portal.*`. A consulta da skill não trazia o e-mail, e o filtro por `project_id`
  traria também os grants de `inventory.*` e `quote.*`. No mesmo dia, um `ps -eo …,args` de diagnóstico
  de carga no host despejou o masterkey do IdP de staging na transcrição do agente.
- **Evidência:** relido em 27/10/2026 no IdP de staging (`v4.15.0`), só por contagem e comprimento.
  `--masterkey` aparece 1× em `Args`, 1× em `Config.Cmd` e 1× nos args do processo, e a
  `ZITADEL_MASTERKEY` tem 32 chars no `Config.Env`, igual ao valor do `Args`. O `grep -o` devolve
  `"--tlsMode","external"`, e o `ps -o comm` mostra `zitadel` sem args. A consulta nova devolve 7
  linhas: 7 com o domínio no nome e no e-mail, 7 verificadas, todas com `state` 1. O projeto delas tem
  18 grants, e o único usuário de máquina da instância não tem linha em `users14_humans`. O significado
  de `state` foi lido em `internal/domain/user.go` e `internal/query/projection/user.go`, na tag
  `v4.15.0`.
- **Versão:** o `metadata.version` do `SKILL.md` ficou em 0.20.0 na 0.20.1, e volta a bater com o
  `plugin.json`.
- **Dívida pré-existente que a auditoria aponta e este retrofit não toca:** INFO F4 e INFO D1, como
  na 0.20.0. O `README.md` ainda diz "50 gotchas" na tabela de plataformas e "54 documented quirks"
  na de skills, contra 56 no índice.
- **Como reverter:** `git revert` do commit que traz esta entrada.

## [0.20.1] — 2026-10-22

Distribuição individual no catálogo Codex após instalação isolada, descoberta e smoke seguro de entrada dos workflows. Conteúdo canônico compartilhado com Claude Code/Cursor. Requisitos e limites em `docs/codex/compatibility.md` na raiz do marketplace.

## [0.20.0] - 2026-10-15

### Added

- **Quirk 55: a busca de grants do v1 responde pela org do header, e o grant de um usuário num projeto
  mora na org dona do projeto** (`references/quirks.md`, uma linha no índice do `SKILL.md` e um parágrafo
  em `references/api-cheatsheet.md` §User grants). Com a org do próprio usuário no `x-zitadel-orgid`, a
  busca devolve `200` com `result` vazio, que se lê como "sem grant", e a união vira um POST de grant
  novo em vez do PUT no que existe. O conserto é achar antes a org do projeto (orgs → projects → roles,
  Quirk 49) e usá-la na busca e na escrita.
- **Quirk 56 (aviso): logo depois de uma escrita, a busca de usuários do v2 pode devolver o valor de
  antes.** Um `PUT …/profile` respondeu `200`, o `POST /v2/users` no mesmo script ainda leu o idioma
  antigo e uma nova leitura, cerca de um minuto depois, leu o novo. Fica dito o que não foi medido: se o
  `GET /v2/users/{id}` lê sem esse atraso.
- **Receita "Change an existing user's language"** (`references/api-cheatsheet.md`, mais uma linha na
  tabela de tarefas do `SKILL.md`): ler o perfil e gravá-lo inteiro com `PUT
  /management/v1/users/{userId}/profile`, trocando só o `preferredLanguage` (código curto, Quirk 22). A
  Quirk 53 dizia que dar outro idioma a alguém é mudança de dado no IdP, mas não dizia como fazer.
- **Por quê:** na promoção da 0.4.0 de um projeto a staging, em 15/10/2026, foi preciso
  conceder um papel a duas contas e trocar o idioma de uma terceira pela API do IdP de staging. A
  primeira sonda leu "nenhum grant" para uma conta que tinha oito papéis, porque o header levava a org
  do usuário; e a releitura do idioma, logo depois do `200`, mostrou o valor antigo.
- **Evidência:** chamadas reais contra o IdP de staging em 15/10/2026, com o PAT de IAM_OWNER usado
  de dentro do host. Os dois grants (união com os papéis existentes) e a troca de idioma foram relidos;
  o e2e seguinte, que clica rótulos no idioma novo, passou com a conta.
- **Dívida pré-existente que a auditoria aponta e este retrofit não toca:** INFO F4 (sem evals de
  gatilho) e INFO D1 (afirmações factuais sem sensor ou data). A linha de plataformas do `README.md`
  ainda diz "50 gotchas".
- **Como reverter:** `git revert` do commit que traz esta entrada.

## [0.19.0] - 2026-10-14

### Added

- **Quirk 54: o e-mail é atributo, não identidade** (`references/quirks.md`, uma linha no índice do
  `SKILL.md` e um aviso na linha `email` da tabela de claims de `references/token-validation.md`). No
  v4.15.0, duas contas podem ter o mesmo e-mail na instância e na mesma organização, verificado ou não:
  a única restrição de unicidade de usuário é a do username, e os eventos de troca e de verificação de
  e-mail não registram nenhuma. A verificação muda o login, não a unicidade (dois e-mails verificados
  iguais derrubam o login por e-mail das duas contas). O uso defensável do claim é exigir
  `email_verified`, que volta a `false` quando a própria pessoa troca o e-mail, e preferir `sub`.
- **Por quê:** no grill da 0.4.0 de um projeto, em 14/10/2026, a atribuição área → gerente
  foi decidida pelo e-mail que o `userinfo` devolve, e a skill não dizia se o Zitadel garante e-mail
  único. Um consumidor que autoriza pelo claim `email` como se ele fosse identidade dá a permissão a
  quem conseguir uma conta com aquele endereço.
- **Evidência:** leitura do código na tag `v4.15.0` (commit `a56d4bf`), com os caminhos conferidos por
  `gh api repos/zitadel/zitadel/contents/<path>?ref=v4.15.0` e as linhas centrais relidas pelo raw do
  GitHub, mais a documentação oficial. Nada rodou contra servidor. O quirk lista o que não foi
  confirmado: a Login v2, o campo de self-service na Console, as configurações de cada instância, e a
  regra "login por e-mail só entre verificados", que vem do código e não da documentação.
- **Como reverter:** `git revert` do commit que traz esta entrada.

## [0.18.1] - 2026-10-05

### Added

- **Ler quem tem cada papel sem PAT** (`references/troubleshooting.md`, seção do quirk 51). A seção já
  provava pela projeção `project_roles<N>` que um papel existe. Faltava a outra metade do estado: quem
  o tem. A resposta por API é a busca global de grants (quirk 8), que também pede PAT, e num host em que
  o deploy apaga o `.env` depois de cada run não há PAT para usar. A receita nova lê
  `projections.user_grants<N>` em JOIN com `projections.users<N>`, só leitura, com os sufixos
  descobertos no `information_schema`.
- **Por quê:** numa instância de produção v4.15.0, em 05/10/2026, a matriz de permissões gerada a partir
  do catálogo YAML mostrava a coluna `quote.consultor`, e o papel não existia na instância. Um relatório
  renderizado do YAML imprime colunas para papéis **declarados**, e só a projeção diz quais a instância
  tem. A linha de roteamento do `SKILL.md` passa a citar o caso.

## [0.18.0] - 2026-09-28

### Changed

- **Progressive disclosure do `SKILL.md`, pela spec e pelas boas práticas do agentskills.io.**
  A auditoria `skill-quality-audit` v0.2.0 apontou 0 erros e 14 avisos: C1 (corpo com 63.445
  chars, mais de 3x o orçamento de ~20.000), B2 (dois scripts do projeto do usuário citados como se
  fossem da skill), C2 (seis references encadeando irmãs pelo caminho `references/`) e C3 (seis
  references com mais de 300 linhas sem sumário). Depois: 0 erros e 0 avisos.
- **O catálogo de quirks saiu do `SKILL.md` inteiro e sem edição** para o novo
  `references/quirks.md`. Os números 1 a 53 foram mantidos, porque as outras references citam
  "Quirk N". No `SKILL.md` ficou a seção "Gotchas — the quirk index", com uma linha por quirk, e o
  fluxo padrão: casar o sintoma no índice e ler a entrada completa em `quirks.md`, ou
  `troubleshooting.md` quando nada casa.
- **A tabela de roteamento cobre todas as references**, `quirks.md` incluída, e diz quando ler cada
  uma. Os `assets/` e o `scripts/reset-zitadel.sh` também são roteados com a condição de uso.
- **Cadeias entre references cortadas (C2):** `api-cheatsheet.md`, `api-v1-to-v2-mapping.md`,
  `docker-compose-bootstrap.md`, `migration-v2-to-v4.md`, `token-validation.md` e
  `troubleshooting.md` citam as irmãs só pelo nome do arquivo. As seções "Going further" e "Where
  to go next" avisam que o `SKILL.md` roteia cada uma direto.
- **Sumário com âncoras (C3)** no início de `api-cheatsheet.md`, `api-v1-to-v2-mapping.md`,
  `docker-compose-bootstrap.md`, `spa-recipes.md`, `token-validation.md` e `troubleshooting.md`.
- **Scripts do projeto do usuário (B2):** o `load-bootstrap.sh` de `api-cheatsheet.md` é descrito
  como um script do seu projeto, que a skill não traz. O passo de CI de
  `docker-compose-bootstrap.md` chama `"$GITHUB_WORKSPACE/packages/idp/scripts/bootstrap-zitadel.ts"`
  (o `working-directory` segue `packages/idp`), com um comentário dizendo que o arquivo é do projeto e que o template da skill é
  `assets/bootstrap-zitadel.ts`. O comportamento do passo é o mesmo.
- `SKILL.md`: 198 linhas / 63.445 chars → 147 linhas / 16.206 chars. `metadata.version` do
  `SKILL.md` acompanha o plugin (0.18.0).

**Como reverter:** `git revert` do commit que traz esta entrada.

## [0.17.0] - 2026-09-27

### Added

- **Quirk 53: o idioma do usuário chega ao app como o claim OIDC `locale`**, e a receita de SPA
  que o usa (`spa-recipes.md` §"Recipe — UI language from the IdP"). O `preferredLanguage` do
  usuário humano vira `locale` no escopo `profile`. No id_token ele só aparece se o app OIDC tiver
  `idTokenUserinfoAssertion: true`, vem `null` quando não há idioma e não viaja no access token.
  Medido ponta a ponta no v4.15.0: um spec Playwright logado com um usuário `en` viu
  `<html lang="en">`. A receita traz o resolvedor por subtag primária e os três limites: próximo
  login, telas antes do login e o idioma como dado da conta.
- **Prova de senha sem navegador** (`api-cheatsheet.md` §"Prove a user's password without a
  browser"): `SessionService/CreateSession` com `checks.user` e `checks.password`, seguido de
  `DeleteSession`, com os corpos montados por `jq --arg`. Valida uma conta de teste antes da suíte,
  em vez de descobrir o erro num timeout de login do e2e.
- Nota da variante Connect de `AddHumanUser` e do `CreateAuthorization` com usuário em outra org,
  ambos medidos.

### Fixed

- **O headline do Quirk 5 contradizia a própria skill.** Ele afirmava que o payload de usuário
  humano exige `firstName`/`lastName` e recusa `givenName`/`familyName`. Isso vale só para a v1; o
  `api-v1-to-v2-mapping.md` e a nota do §"Seed an admin user" já diziam o contrário para a v2.
  Medido em 2026-09-27: `UserService/AddHumanUser` com o formato v2 criou o usuário numa chamada.
- **O exemplo de seed em v2 usava `preferredLanguage: "pt-BR"`**, que a v2 recusa (Quirk 22). Virou
  `pt`.
- `metadata.version` do `SKILL.md` estava em 0.14.0 enquanto o plugin estava em 0.16.1; agora os
  dois dizem 0.17.0.

## [0.16.1] - 2026-09-22

### Fixed

- **O snippet de CORS do Quirk 42 (`troubleshooting.md`) omitia `PUT` na
  `Access-Control-Allow-Methods`** — e ele é copiado ao pé da letra. Num repo real a cópia virou
  um backend que registrava `PUT` na rota de edição e nunca o anunciava no preflight: dava para
  criar e submeter, jamais para salvar uma edição. O snippet agora traz `PUT`, mas a correção que
  importa é a nota ao lado: **a lista de métodos é uma duplicata da tabela de rotas e vai
  divergir.** Derive-a do router ou guarde a igualdade com um teste; a skill `cors` cobre o caso
  inteiro em `casos-limite.md` §1a, inclusive por que a sonda usual de preflight não o pega.

## [0.16.0] - 2026-09-18

### Added

- **Quirk 52 — todo quirk de papel desta skill termina no MESMO laço de `401`, e todos
  assumem que o leitor que recusa o token é o build que você está lendo.** Os Quirks 41,
  46 e 48 explicam como a claim acaba carregando um papel que o app não conhece; o
  **sintoma** que eles compartilham não tinha nome, e ele não menciona papel nem
  permissão: a tela de login aceita a credencial, o navegador chega ao callback e **volta
  direto para o IdP**, em laço. A causa é que a API responde `401` para papel não
  reconhecido, e o SPA é construído para reagir a `401` re-autenticando — uma falha de
  **autorização** reportada como falha de **autenticação**.
- **Entrada nova em `troubleshooting.md`** — "One account loops back to the login screen
  while the others log in fine": triagem do mais barato para o mais caro, começando pelo
  fato que custa zero (**outra conta, com outro papel, entra normalmente**, o que elimina
  instância, JWKS, audience, redirect URIs e Login UI de uma vez) e terminando no passo
  que as outras entradas assumem — provar que o processo que atende a porta roda o código
  que você está lendo.
- Linha na tabela de roteamento do `SKILL.md`.

### Changed

- A entrada "Backend rejects JWT 401 even though `iss`/`aud`/`exp`/signature are correct"
  ganha a segunda causa, mais sem graça e mais difícil de ver: **dois arquivos de env no
  mesmo repo discordando da audience**, onde quem vence depende de como o processo foi
  iniciado. Medido: `.env` e `.env.local` diferindo **apenas** nessa chave, de modo que o
  backend autenticava iniciado de um jeito e respondia `401 jwt_invalido` do outro, sem
  mudança de configuração e sem nada nos logs nomeando arquivo algum.

### Notes

- **Raciocinar por timestamp não substitui medir**, e neste caso enganou ativamente: o
  processo filho era **mais novo** que o commit que acrescentou o papel e mesmo assim não
  o tinha. O que decide é comportamental — `touch` num arquivo-fonte e ver se o PID muda
  (dev), ou ler a tag da imagem que o container roda de fato (prod). Compare o artefato,
  nunca a intenção.
- **Corolário de desenho**: papel não reconhecido é *autenticado e sem permissão*, então
  `403` é o status honesto. Devolver `401` é o que fabrica o laço — e é o seu contrato
  fazendo isso, não o Zitadel.

## [0.15.0] - 2026-09-18

### Added

- **Quirk 51 — um bootstrap idempotente não consegue dizer que teve sucesso.** `reuse`,
  `ALREADY_EXISTS` e `no changes` são impressos tanto quando a declaração foi satisfeita
  quanto quando o script está lendo uma **declaração obsoleta**, e o sinal de que algo
  faltou é um **negativo**: a ausência de linhas `created`, que ninguém repara. Medido em
  2026-09-18: quatro passos verdes de CD, zero papéis criados, `zitadel-config.yaml`
  `COPY`ado numa imagem de 13/jun que o deploy de 18/set não reconstruiu. Família do
  Quirk 30 uma camada abaixo — o 30 avisa que o arquivo de **saída** só é atualizado
  quando o bootstrap roda; este é a **entrada** envelhecendo do mesmo jeito.
- **Entrada nova em `troubleshooting.md`** — "The bootstrap logs `reuse` for everything
  and you cannot tell success from a no-op": como provar contra a instância pelo caminho
  que **não pede credencial** (a projeção `projections.project_roles<N>` no Postgres, em
  vez do `roles/_search` REST v1 do Quirk 49, que exige PAT). O `creation_date` é o que
  torna a consulta decisiva: papéis datados do nascimento da instância, num deploy que
  deveria acrescentar dois, dizem que o bootstrap **aplicou uma lista velha**, não que
  falhou.
- Linha na tabela de roteamento do `SKILL.md` para essa entrada.

### Changed

- A entrada do `ERR_MODULE_NOT_FOUND` / YAML `COPY`ado ganha a metade que faltava: além do
  caminho **errado** (cópia legada), o caminho **certo com conteúdo velho** — o caso em que
  o service tem `build:` com tag fixa e o Docker não reconstrói.

### Notes

- Dois detalhes medidos que entraram escritos: o sufixo numérico da projeção muda entre
  releases (`project_roles4` na v4.15.0) e deve ser descoberto pelo `information_schema`
  — um palpite errado falha com `relation does not exist`, que se lê como banco quebrado;
  e o módulo `shell` do Ansible **templa `{{ }}`**, então `--format '{{.Names}}'` estoura ali.
- O conserto recomendado não é a consulta e sim o **gate**: asserção derivada da própria
  declaração (cada `roles[].key` do YAML tem de aparecer na saída do bootstrap), que pega
  também o caso do input velho — o que a consulta à instância não pega, porque depois de
  alguém consertar à mão uma rodada defasada e uma correta deixam a mesma instância.

## [0.14.0] - 2026-09-18

### Added

- **Quirk 49 — `ListProjectRoles` não tem equivalente em Connect/v2.** Medido contra
  v4.15.0: `/zitadel.management.v1.ManagementService/ListProjectRoles` responde
  `404 {"code":5}`; a leitura de roles do projeto continua REST v1
  (`POST /management/v1/projects/{id}/roles/_search`), com o projeto no path e a org
  no header. **O que motivou registrar**: o 404 em si é barato — caro é que uma guarda
  construída sobre essa leitura (*"recuse role que não existe no projeto"*) passa a
  recusar **tudo**, pela causa errada, imprimindo a mesma mensagem de quando funciona.
  Só apareceu ao exercitar a guarda com uma role que **existe**. Deixa a regra geral:
  guarda se testa nos dois caminhos, contra instância viva.
- **Quirk 50 — campo de config aceito pelo schema e nunca lido pelo bootstrap.**
  `seedUser.roles` era validado desde sempre e nunca consumido; a fonte real era
  `ZITADEL_SEED_USER_ROLE`, que o compose de produção definia e o de staging não —
  staging nascia sem nenhuma role do segundo produto, **sem erro nenhum**. Campo ausente
  é uma pergunta que alguém faz; campo que parseia limpo é uma **resposta**, e ela está
  errada. Fix registrado é precedência `env > YAML > default` (env definida-mas-vazia
  **não** é escolha), log da origem que venceu, e um `superRefine` pareado que recusa
  role do seed user ausente de `applications[].roles[].key`. Família dos quirks 41 e 46,
  uma camada acima: eles são sobre o grant que não reconcilia, este é sobre a
  **declaração** que nunca chegou ao código.
- **`references/role-migration.md`** — reference nova, para a OPERAÇÃO de uma migração de
  papel entre ambientes. O quirk 48 (v0.13.x) deixou o rename descrito pelas chamadas de
  API, e `api-cheatsheet.md §"Renaming a project role"` continua dono delas; o que faltava
  é o resto: declarar a role no YAML **antes** de criá-la por API (criar por Console é
  runtime, e some no `--reset-zitadel` sem nada acusar), transformar o passo 2 numa
  **ferramenta** idempotente em vez de um `PUT` por usuário — dry-run por default, recusa
  de role inexistente antes de qualquer escrita, e `depois ⊇ antes` conferido imediatamente
  antes de cada `PUT` —, e manter uma tabela datada de estado por ambiente, provada lendo
  o grant **de volta** da API e não pela saída da ferramenta. Separação por progressive
  disclosure: o cheatsheet responde "qual chamada?", este responde "como executo isto três
  vezes sem quebrar um ambiente?".

### Changed

- Quirk 48 e a seção do rename no `api-cheatsheet.md` ganham ponteiro cruzado para o
  reference novo.
- `metadata.version` do `SKILL.md` estava em `0.12.0` enquanto o `plugin.json` já ia em
  `0.13.1` — sincronizado em `0.14.0`.

## [0.13.1] — 2026-09-18

Correção do próprio quirk 48, um dia depois: a revisão de PR da QUO-133 refutou a afirmação com que
ele foi escrito.

- **O alias liberta a ordem de CONCEDER, nunca a de RETIRAR.** O 0.13.0 dizia que, com o alias no
  claim, *"the app ships whenever it is ready and the IdP migrates on its own schedule"* — e a
  receita afirmava que os passos 3–4 custavam "a re-check instead of an outage". Falso para o passo
  3: o alias mora no build **novo**, então retirar a chave velha antes de ele estar servindo naquele
  ambiente deixa o usuário só com uma chave que o binário em produção nunca ouviu falar. Mesmo
  `401 role_nao_reconhecida`, agora mirado em quem o operador acabou de tocar.
- **O agravante é a forma da API**: como `roleKeys` substitui, conceder o novo e retirar o velho são
  a mesma chamada, e o natural é escrever um `PUT` só com o conjunto final — que é exatamente a
  interrupção. A receita ganhou o aviso de não colapsar os passos 2 e 3, uma tabela de "seguro antes
  do deploy?" por passo, e a saída para quem precisa rebaixar cedo (manter a chave legada na união).
- Medido: o runbook de migração de um projeto, escrito a partir da versão sem ressalva, nasceu com
  o passo destrutivo antes do deploy e **afirmando** "sem ordem obrigatória"; quem pegou foi o
  revisor do PR #172, não o autor. A lição que viaja: perigo de ordenação que a API aceita nas duas
  direções não tem sensor — só a prosa.
- `description` não foi tocada (482/500 chars).

## [0.13.0] — 2026-09-18

Lição do rename `quote.cotador` → `quote.consultor` num projeto (QUO-133).

- **Quirk 48 — a chave de um project role é imutável.** `UpdateProjectRole` só mexe em
  `displayName`/`group`; renomear é remover e recriar. O quirk descreve a migração de quatro passos
  (criar → conceder a união → tirar a chave velha → apagar o papel por último) e as duas armadilhas
  que a tornam pior do que parece: o bootstrap declarativo é **aditivo**, então o papel velho é
  recriado em toda instância nova até alguém apagar declaração e papel; e a ordem vira dependência
  entre dois repositórios quando o IdP é declarado fora do repo da app, cujo modo de falha é
  `401 role_nao_reconhecida` para todos ao mesmo tempo.
- **A receita nova em `api-cheatsheet.md §"Renaming a project role"`** traz o runbook reversível-
  primeiro e o **alias na borda do claim** — aceitar as duas chaves e normalizar para a nova —, que é
  o que desacopla o deploy da app da migração do IdP. Com as duas exigências que custaram caro: data
  de remoção do alias, e um caso negativo ao lado dele (um alias escrito como "qualquer desconhecida
  → a nova" passa em todo teste positivo e promove em silêncio o papel de outro produto).
- Vizinho dos quirks 41 e 46 e **distinto** deles: aqueles são sobre reconciliação de *grants*; este
  é sobre o ciclo de vida do *papel*.
- Medido em 2026-09-18: as duas chaves coexistiram num projeto real (`roles/_search` devolvendo
  ambas) e a suíte de navegador da app passou com uma conta de fato re-concedida à chave nova.
- `description` **não** foi tocada — está em 482 de 500 chars, e o guia manda enxugar em vez de somar.

## [0.12.0] — 2026-09-03

Prompt audit (`/claude-api prompt-audit`, modelo-alvo Claude Fable 5.1); relatório completo fora do repo.

- **Dados de uma instalação num plugin distribuído**: o e-mail do operador (3 lugares), o IP de LAN,
  os domínios do IdP e o e-mail de uma pessoa viram `admin@example.com`, `<lan-ip>`,
  `acme.idp.example.com`, `jane.doe@…`.
- **Description**: "47 documented quirks" → "a numbered quirk catalogue" — o número cresce a cada
  retrofit e envelhece na superfície de trigger (Grupo 2 do guia).
- **A lista-gatilho dos quirks volta a ser gatilho**: 38–42, 44 e 45 carregavam receitas inteiras
  (YAML, bash, TypeScript) dentro do `SKILL.md`; cada um vira um parágrafo que diz o sintoma, o
  diagnóstico e onde está a receita. As receitas de 38–42 já existiam nas references; **44 e 45
  ganham seção nova** em `docker-compose-bootstrap.md` e `troubleshooting.md`, porque só existiam
  no corpo.
- "Source of truth" deixa de apontar para `docs/zitadel-reference.md` e
  `packages/idp/scripts/bootstrap-zitadel.ts` (arquivos de outro projeto) e aponta para os assets
  da própria skill; `branding.md` diz o que o asset **não** cobre em vez de mandar ler um repo
  alheio. "save 1-3 hours" e "the same eight gotchas" (contagem morta) saem.
- `SKILL.md` ganha `metadata.version`.

## [0.11.1] — 2026-08-26

Higiene de `description`, sem mudança de comportamento: o texto tinha **670 chars**,
acima do cap de 500 do `CLAUDE.md`. A `description` é a superfície de triggering — é só
por ela que o Claude decide invocar a skill —, e descrição longa demais dilui o sinal e
pode ser **cortada em silêncio** na lista `/skills`, piorando justamente o que ela deveria
melhorar.

### Changed

- **Description encurtada de 670 para 476 chars**, espelhada nos três arquivos
  (`SKILL.md`, `plugin.json`, `marketplace.json`). Encurtada **em vez de somada**: o que
  saiu foi as checagens pré-cutover sem credencial (authorize probe, SPA bundle grep), instâncias prod+staging e migração de usuários — detalhe que continua no corpo da skill, onde é útil de fato.
  Os sinais de disparo (o que a skill faz + os diferenciais que a distinguem das vizinhas)
  foram preservados.

## [0.11.0] — 2026-08-08

Lições de um cutover de produção real (segundo Zitadel, aplicação nova no mesmo IdP).
Quirks **44–47**; a headline passa de "forty-three" para "forty-seven".

### Added

- **Quirk 44 — provar `client_id` + `redirect_uri` SEM credencial.** **O quê**: montar a
  URL do `authorization_endpoint` com PKCE S256 e conferir que a resposta é `302` para
  `/ui/login/login?authRequestID=…`. **Por quê**: toda verificação de client que a skill
  tinha exige PAT (`GetApplication`, Console), o que as torna inúteis no único momento em
  que mais se precisa delas — o check pré-cutover num ambiente novo, onde ninguém logou
  ainda e nenhum PAT foi cunhado para aquela instância. O Zitadel valida o client e casa o
  redirect **antes** de renderizar qualquer coisa, então o redirect para o login é a prova.
  Usa o vetor de teste da RFC 7636 como `code_challenge` (o fluxo nunca é completado, logo
  não precisa de verifier).
- **Quirk 45 — conferir a config OIDC no bundle SERVIDO.** **O quê**: baixar o
  `/assets/index-*.js` do host público e grepar authority, `client_id`, redirect e API
  base. **Por quê**: a skill já dizia 2× que `VITE_*` é build-time, mas "o secret está
  setado" e "o bundle contém o valor" são afirmações diferentes — build anterior ao
  secret, layer cacheada, rebuild que não houve, ou tag que resolveu para o build de outro
  ambiente produzem um bundle divergente, e o sintoma é só "o login não completa". Grepar
  o bundle **servido** (não o de dentro do container) também pega container stale ainda
  registrado no upstream pool do proxy. Fecha o par com o 44: o 45 prova que o SPA *pede*
  os valores certos, o 44 que o IdP os *aceita*.
- **Quirk 46 — `ZITADEL_SEED_USER_ROLE` como LISTA quando duas apps dividem o Zitadel.**
  **O quê**: cravar só a role da app nova faz a app antiga perder o admin. **Por quê**: o
  `CreateAuthorization` grava a lista **literal**, enquanto o `UpdateAuthorization` faz
  **união** — então numa instância existente tudo parece certo e o defeito fica dormente
  até alguém recriar o Zitadel do zero, que é exatamente quando não se quer descobri-lo.
  Distinto do quirk 41, que é o problema adjacente numa instância viva.
- **Quirk 47 + `references/multi-instance-and-user-migration.md`** (novo). **O quê**: o que
  precisa divergir entre duas instâncias (issuer, JWKS, `projectId`/audience, `clientId`,
  PAT — e o que **pode** coincidir: o `applicationId`, que é seu handle e não do OAuth), e
  a assimetria da migração de usuários. **Por quê**: token de uma instância validado
  contra a outra dá `JWSSignatureVerificationFailed`, que se lê como problema de rotação de
  chave (quirks 12/13/36) e manda a investigação para o lugar errado. E a migração é
  lopsided: `AddHumanUser` aceita `hashedPassword`, mas **não existe API que devolva o hash
  da origem** — ele vive no eventstore e ler de lá depende de esquema interno que a própria
  migração v2.66→v4 reescreve. Caminho de baixo risco: recriar contas com
  `changeRequired: true`, lembrando que **grants não viajam com o usuário**.

### Changed

- **`token-validation.md` ganha a contraparte POSITIVA do quirk 36.** Tudo que existia era
  diagnóstico de falha, executado depois da tempestade começar. O storm é tardio por
  construção (TTL do JWKS ~600s), e é isso que torna um smoke verde em T+30s irrelevante
  para essa falha — a nova seção dá os dois sinais conferidos **depois** da janela, com o
  aviso de que um `/health/ready` que devolve `jwks: ok` de um valor cacheado que nunca
  revalida mente durante o storm inteiro.
- **Quirk 30**: corolário de três ambientes (`ids.staging` ao lado de dev/prod torna o
  footgun do default silencioso pior — dois de três ambientes ficam errados) e o registro
  explícito de que o `clientId` numérico **não é recuperável do YAML**; ele existe só no
  log do bootstrap e no arquivo de saída, que passa a ser artefato, não linha de log.
- **`keywords` de `plugin.json` e `marketplace.json` sincronizados** — estavam divergentes
  **antes** deste retrofit (51 vs 57 entradas).
- `description` reescrita mantendo a ordem de grandeza (643 → 670 chars): troca
  `smoke-e2e CI`, `Login UI v1/v2` e `console Failed to fetch` dos triggers por
  *pre-cutover check*, *client_id mismatch* e *user migration* — o traço novo precisava de
  superfície de disparo, e a description não podia crescer para isso.

## [0.10.0] — 2026-07-15

### Added

- Quirk 43 — o Console admin do próprio Zitadel mostra "[unknown] Failed to fetch" quando o
  `environment.json` gerado traz `api: http://` enquanto `issuer: https://` (mixed content na
  página HTTPS). O `issuer` vem da config de instância persistida (fica https); o `api` é
  computado por-request e só sai https quando o binário confia no `X-Forwarded-Proto` do proxy,
  i.e. sob `--tlsMode external` — é o sintoma facing-Console do triad incompleto do quirk 15.
  Armadilha composta: `docker start`/`restart` revive os `Args`/env de **criação** do container
  (não relê o compose), então um container criado do compose base (`--tlsMode disabled`) fica
  quebrado mesmo depois de adicionar o override; a cura é `up -d --force-recreate`, nunca
  `docker start`. Nova entry em `troubleshooting.md §Reverse proxy / TLS` + bullet de pitfall
  no `docker-compose-bootstrap.md §7`.
- Descrição do plugin/marketplace/SKILL.md **enxugada e espelhada** (~660 chars, padrão
  `Triggers —`): os paredões append-only das versões anteriores diluíam o sinal de triggering;
  o detalhe versionado permanece no README + neste CHANGELOG.

## [0.9.0] — 2026-05-18

### Added

- Primeiro smoke real-browser do loop SPA↔backend↔Zitadel (T150) expôs dois
  pitfalls novos. Quirk 41 — o bootstrap idempotente cria os grants do usuário inicial mas
  NÃO reconcilia os já existentes quando o YAML evolui (um usuário seed pré-existente fica
  com os `roleKeys` do dia-0 e o JWT sai sem o novo papel; um usuário novo pelo mesmo
  bootstrap funciona — a assimetria é o diagnóstico); cura é search-then-PUT (padrão do
  quirk 8). Quirk 42 — a SPA no navegador → Express precisa de CORS, senão todo preflight
  `OPTIONS` cai no `authJwt` e retorna 401 (mimetiza a família 401-storm; `curl` com Bearer
  passa porque não dispara preflight, e testes MSW/supertest não emitem preflight real);
  cura é um middleware CORS mínimo como PRIMEIRO middleware, encurtando `OPTIONS` com 204.
- `spa-recipes.md` — receita "E2E browser tests (Playwright) contra Zitadel self-signed"
  (`ignoreHTTPSErrors`, fill condicional de username em `login_hint`, caveat de
  `storageState` + `InMemoryWebStorage`).

## [0.8.0] — 2026-05-08

### Added

- Três quirks de smoke-e2e em CI (PR #10). Quirk 38 — bind mount
  de `ZITADEL_FIRSTINSTANCE_PATPATH` com EACCES no runner GHA (uid 1000 vs 1001 + 0755)
  cascateia num `unique_constraints_pkey` enganoso; cura é `mkdir -p && chmod 0777` ANTES
  do `docker compose up`. Quirk 39 — a política de senha padrão exige as 4 classes de
  caractere; `openssl rand -hex` é lowercase-only e falha no AddHumanUser (use prefixo
  estruturado `Aa1!` + cauda alfanumérica). Quirk 40 — `zitadel-login` (Login UI v2)
  precisa de ~90s+ pro primeiro healthcheck em runners pequenos, estourando `up --wait`
  da stack inteira; cura é escopar o `--wait` a `zitadel-db zitadel-init zitadel`.
- Checklist "Smoke-e2e plumbing for GHA".
