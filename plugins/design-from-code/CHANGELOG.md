# design-from-code

## [0.1.0] — 2026-12-25

### Criação inicial

- A contagem de estilos no repositório pode tratar exemplos antigos como padrão. O guia parte das telas usadas e identifica quem produz o estilo em cada contexto.
- O modelo separa comportamento observado, decisões vigentes e propostas. A atualização protege metadados e escolhas anteriores, inclusive quando o produto mudou.
- A medição opcional com Playwright aproveita uma página aberta pelo teste. O ensaio local cobre tema herdado, mudança de largura, foco, alvo ambíguo, conteúdo fora do espaço e espera limitada.
- Para reverter, localize o commit com `git log -1 --format=%H --diff-filter=A -- plugins/design-from-code/skills/design-from-code/SKILL.md` e reverta o conjunto de publicação. Os guias de projetos consumidores permanecem independentes.
