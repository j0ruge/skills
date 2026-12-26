# Compatibilidade Codex

Inventário dos 35 plugins: 31 auditados em 2026-10-22; `windows-games-linux` entrou em 2026-10-23 sem avaliação Codex (`not_checked`), `prompt-cache-audit` entrou em 2026-11-17 como `unsupported`, e `handoff` entrou em 2026-12-02 com smoke em CLI 0.173.0. O `env-docs-sync`, que entrou em 2026-10-27, saiu em 2026-12-17: passou a ser distribuído num marketplace privado, junto da CLI de KB de que depende. `design-from-code` foi validado no Linux em 25/dez/2026. Apenas `supported` entra no catálogo.
Os smokes cobrem instalação, descoberta, leitura no cache e entrada de cada workflow;
operações integrais de domínio e dependências autenticadas não fazem parte do smoke.
A cobertura original foi medida no Ubuntu 24.04. No Windows x64 com CLI
0.180.0 foram conferidos git-housekeeping, windows-disk-cleanup e os dois
retrofits. Desktop e macOS continuam `not_checked`.
Versão mínima ainda não estabelecida. Veja [verification.md](verification.md).

| Plugin | Estado | Workflows canônicos | Recursos | Requisitos e motivo |
|---|---|---|---|---|
| ansible-docker-backup-restore | `supported` | `skills/ansible-docker-backup-restore/SKILL.md` | 11 arquivos de scripts/referências/templates/assets | Ansible, Docker, SSH; Bash/Linux no alvo. Operações exigem inventário e acesso próprios. |
| cicd | `supported` | `skills/cicd/SKILL.md` | 15 arquivos de scripts/referências/templates/assets | Git, gh autenticado, Docker conforme a stack. Sensores/CI reais são do projeto consumidor. |
| codereview | `partial` | `skills/coderabbit-pr/SKILL.md`<br>`skills/codereview/SKILL.md` | 17 arquivos de scripts/referências/templates/assets | Git, Python; gh para PR; roteamento de modelos/agentes. As duas entradas carregam, mas o corpo exige Agent/model sonnet; equivalência completa não comprovada. |
| cors | `supported` | `skills/cors/SKILL.md` | 4 arquivos de scripts/referências/templates/assets | Browser/DevTools para diagnóstico; stack HTTP para correções. Entrada segura pede mensagem literal do Console; não faz chamadas de rede. |
| criar-prd | `supported` | `commands/criar-prd.md` | 1 arquivos de scripts/referências/templates/assets | Leitura/escrita de Markdown; pesquisa web condicional. Adaptador preserva template do projeto e fallback em assets/. |
| criar-task | `supported` | `commands/criar-task.md` | 2 arquivos de scripts/referências/templates/assets | PRD e Tech Spec locais. Dois templates empacotados; aprovação antes de gerar arquivos. |
| criar-techspec | `supported` | `commands/criar-techspec.md` | 1 arquivos de scripts/referências/templates/assets | PRD local aprovado; leitura do repo. Template empacotado; não exige acesso externo no smoke. |
| ddd | `supported` | `skills/ddd/SKILL.md` | 19 arquivos de scripts/referências/templates/assets | Leitura de código/documentos; ferramentas de agente do host quando disponíveis. Referências Agent descrevem delegação; smoke cobre entrada e leitura, sem acionar delegação. |
| deploy | `supported` | `skills/staging/SKILL.md` | 5 arquivos de scripts/referências/templates/assets | Git, gh ou acesso ao host, pipeline do projeto. Skill publicada como deploy:staging; smoke não promove ambientes. |
| design-from-code | `supported` | `skills/design-from-code/SKILL.md` | 3 arquivos de scripts/referências/templates/assets | Leitura do projeto e Markdown. A medição opcional usa um Locator do Playwright para JavaScript. [Ensaio](verification.md#design-from-code). |
| dev-script | `supported` | `skills/dev-script/SKILL.md` | 9 arquivos de scripts/referências/templates/assets | Bash/PowerShell e ferramentas da stack do consumidor. Gera scripts para os sistemas do projeto; smoke não executa os scripts gerados. |
| dotnet-wpf | `partial` | `skills/dotnet-desktop-setup/SKILL.md`<br>`skills/dotnet-wpf-design/SKILL.md`<br>`skills/dotnet-wpf-e2e-testing/SKILL.md`<br>`skills/dotnet-wpf-mvvm/SKILL.md` | 28 arquivos de scripts/referências/templates/assets | Windows, .NET, ferramentas WPF/FlaUI. Agrupamento preservado: setup exige regras, hooks e configuração Claude; três skills isoladas não autorizam publicar o pacote inteiro. |
| executar-task | `supported` | `commands/executar-task.md` | 0 arquivos de scripts/referências/templates/assets | Projeto com tarefas e ferramentas da stack. Testes e convenções dependem do projeto consumidor. |
| git-housekeeping | `supported` | `skills/git-housekeeping/SKILL.md` | 8 arquivos de scripts/referências/templates/assets | Python 3, Git, psutil para detectar processos no Windows, gh opcional para comprovar squash. Planejamento/análise são separados da aplicação autorizada. |
| handoff | `supported` | `skills/handoff/SKILL.md` | Licença MIT e `agents/openai.yaml` | Ubuntu 24.04, Codex CLI 0.173.0. Em perfil isolado, instalou a 0.1.2, descobriu `handoff:handoff`, conferiu os arquivos no cache e executou a skill explicitamente. Um cenário sintético gerou um Markdown temporário e exibiu seu caminho absoluto sozinho em um bloco copiável. A política de invocação explícita está em `agents/openai.yaml`. |
| hook-builder | `supported` | `skills/hook-builder/SKILL.md` | 29 arquivos de scripts/referências/templates/assets | Python 3 (stdlib); Claude Code e/ou Codex CLI, conforme o host do hook. Contrato Codex conferido no código da tag rust-v0.164.0 e em probe com `codex exec` (`references/codex.md`); smoke de 2026-10-27 no codex-cli 0.164.0: instalação, descoberta `hook-builder:hook-builder`, leitura de `references/codex.md` pelo cache e fixtures Codex no `hook_test.py`. Em 2026-12-24, o CLI 0.180.0 carregou a versão 0.3.0 com a orientação sobre `statusMessage`. |
| html-presentation | `supported` | `skills/html-presentation/SKILL.md` | 8 arquivos de scripts/referências/templates/assets | Python, navegador/Playwright, ferramentas de PDF conforme a origem. Reviewer deck-reviewer é específico do Claude; no Codex use revisor nativo de contexto independente conforme references/review.md. |
| kaizen-software | `supported` | `skills/kaizen-software/SKILL.md` | 5 arquivos de scripts/referências/templates/assets | Leitura/escrita de Markdown e ferramentas do projeto. Referências e templates PDCA locais; sem dependência de runtime Claude. |
| n8n-ops | `supported` | `skills/n8n-ops/SKILL.md` | 4 arquivos de scripts/referências/templates/assets | n8n, ferramentas do projeto, API/autenticação quando usada. MCP é opcional; o alvo precisa de URL/credenciais próprias. |
| pdf-generation | `supported` | `skills/pdf-generation/SKILL.md` | 3 arquivos de scripts/referências/templates/assets | Biblioteca PDF escolhida por stack; navegador quando necessário. Comparação de bibliotecas é recurso empacotado; geração/exportação integral não testada. |
| prompt-cache-audit | `unsupported` | `skills/prompt-cache-audit/SKILL.md` | 2 arquivos de scripts/referências/templates/assets | Python 3. O script lê os transcritos locais do Claude Code (`~/.claude/projects`), que o Codex não grava. |
| release | `supported` | `skills/release/SKILL.md` | 0 arquivos de scripts/referências/templates/assets | Git e gh autenticado; versão informada explicitamente. Somente $release:release; agents/openai.yaml impede ativação implícita no Codex. |
| retrofit-skill | `supported` | `codex-skills/retrofit-skill/SKILL.md` | 4 arquivos de scripts/referências/templates/assets | Fluxo manual com clone editável, Python, Git e auditor irmão. |
| retrofit-watch | `supported` | `skills/retrofit-watch/SKILL.md` | 7 arquivos de scripts/referências/templates/assets | Revisão manual e aviso Stop local no Codex. Requer Python e confiança no hook. |
| skill-quality-audit | `supported` | `skills/skill-claim-check/SKILL.md`<br>`skills/skill-quality-audit/SKILL.md`<br>`skills/skill-refactoring/SKILL.md`<br>`skills/skill-self-containment/SKILL.md` | 15 arquivos de scripts/referências/templates/assets | Python 3; validadores externos opcionais. As quatro skills usam diretórios irmãos. A versão 0.10.1 foi verificada no Windows. |
| statusline | `unsupported` | `commands/setup.md` | 0 arquivos de scripts/referências/templates/assets | Runtime e status-line API do Claude Code. Comando setup escreve configurações e script exclusivos do Claude. |
| ticket | `supported` | `skills/ticket/SKILL.md` | 7 arquivos de scripts/referências/templates/assets | Requer acli, Git e Jira. Configure as variáveis JIRA_BASE_URL, JIRA_EMAIL e JIRA_API_TOKEN para consultas REST. O conector Atlassian é opcional para reler `fixVersions` conforme a referência de campos da skill. Sem credenciais no pacote. O Codex ignora o campo `argument-hint`, que atende ao Claude. |
| todo-to-github-issues | `supported` | `skills/todo-to-github-issues/SKILL.md` | 12 arquivos de scripts/referências/templates/assets | Python, Git, gh autenticado e kit sdd instalado. O kit externo é dependência declarada; scripts empacotados são conferidos sem criar issues. Smoke de 2026-11-15 no codex-cli 0.167.1, num `CODEX_HOME` descartável: instalação da 2.9.8, descoberta `todo-to-github-issues:todo-to-github-issues` e leitura do `SKILL.md` e do `assets/trigger-evals.json` pelo cache. |
| ts-library | `supported` | `skills/ts-library/SKILL.md` | 6 arquivos de scripts/referências/templates/assets | Node/gerenciador do projeto, TypeScript, Git. Ferramentas da biblioteca dependem do projeto consumidor. |
| unlovable | `supported` | `skills/unlovable/SKILL.md` | 0 arquivos de scripts/referências/templates/assets | Node e ferramentas React/Vite do projeto. Workflow específico para migrar projetos Lovable. |
| whisper-preprocess | `supported` | `skills/whisper-preprocess/SKILL.md` | 2 arquivos de scripts/referências/templates/assets | Python, ffmpeg, Whisper e modelos locais; hardware adequado. Dependências e processamento de áudio não executados pelo smoke. |
| windows-disk-cleanup | `supported` | `skills/windows-disk-cleanup/SKILL.md` | 19 arquivos de scripts/referências/templates/assets | Windows, PowerShell, ferramentas de disco; Bash/WSL conforme o caso. Histórico opcional com -History no PowerShell 7. |
| windows-games-linux | `not_checked` | `skills/windows-games-linux/SKILL.md` | 6 arquivos de scripts/referências/templates/assets | Linux com Lutris/umu/Proton ou Wine, bash e python3; pkexec ou sudo para instalar pacotes. Lança jogos na tela do usuário. Não avaliado no Codex nesta publicação. |
| wsl-windows-onboarding | `supported` | `skills/wsl-windows-onboarding/SKILL.md` | 7 arquivos de scripts/referências/templates/assets | Windows/WSL2, PowerShell, Bash, rsync, ferramentas do guia. O alvo é WSL/Claude; smoke de leitura no Linux não prova operações Windows. |
| zitadel-idp | `supported` | `skills/zitadel-idp/SKILL.md` | 16 arquivos de scripts/referências/templates/assets | Zitadel, Docker, curl/jq, credenciais do projeto. Versões/APIs exigem conferência nas referências; nenhum acesso ao IdP no smoke. Smoke de 2026-11-25 no codex-cli 0.172.0: instalação, descoberta `zitadel-idp:zitadel-idp` e leitura do `SKILL.md` e de `scripts/close-public-registration.sh` pelo cache, sem executar o script. |

`$plugin:skill` é o nome qualificado mostrado pelo host. Instalações avulsas em
`~/.agents/skills` ou outros marketplaces podem oferecer nomes semelhantes; confira
a origem em `/skills` e remova duplicatas pela instalação que as criou.
Comandos adaptados não recebem a cópia automática `source-command-*` porque o
manifesto derivado fixa `commands: []`.

O campo `platforms` dos manifestos é uma declaração deste repositório. A filtragem
real vem do catálogo Codex próprio, cuja precedência foi provada no CLI.
Campos de frontmatter exclusivos de Claude/Cursor geram `A4 AVISO` no auditor local
e avisos em `validate-versions.py`. Com o validador externo disponível
(`--external auto`, via skills-ref/agentskills/uvx), release, ticket e handoff recebem
`G2 ERRO` e o auditor retorna 1 por esses campos fora da spec. Esse limite de
portabilidade é explícito: Codex não os herda, e a regra de interseção não foi
relaxada. As políticas explícitas de release e handoff são verificadas no pacote Codex.

As skills ddd, pdf-generation e release usam o texto da mensagem de invocação
quando `$ARGUMENTS` permanece literal; os hosts que substituem o bloco continuam
usando essa substituição. Comandos derivados já traduzem o placeholder.

Nenhuma credencial é distribuída; os requisitos citam apenas nomes de variáveis.

## Retrofit-watch no Codex

Instale `retrofit-watch` e `retrofit-skill` pelo marketplace. Abra uma sessão
nova e confira o Stop em `/hooks`. Revise o comando antes de confiar nele.
Se houver uma instalação manual, guarde uma cópia e desative apenas a entrada
antiga e as duas skills locais depois de confirmar a descoberta pelo plugin.

O hook usa Python 3.13 pelo launcher py no Windows e python3 (3.9+) nos demais
sistemas. Ele lê até os últimos 8 MiB da transcrição em CODEX_HOME/sessions
e procura o início do turno e referências a skills da loja em cache.
Sem evidência suficiente fica em silêncio. O aviso sugere
`$retrofit-watch:retrofit-watch <plugin>`. Para aplicar uma lição use
`$retrofit-skill:retrofit-skill <plugin>` em um clone editável.
O hook do Claude continua em `hooks/hooks.json`.
