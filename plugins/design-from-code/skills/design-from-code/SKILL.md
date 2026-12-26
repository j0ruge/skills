---
name: design-from-code
description: "Gera ou atualiza DESIGN.md a partir da interface existente. Rastreia componentes e estilos até as telas em uso, confronta o código com o navegador e orienta a próxima tela sem redesenhar o produto. Triggers — DESIGN.md, extrair design, identidade visual, guia de interface, manter o estilo, design system."
license: MIT
metadata:
  version: "0.1.0"
---

# Da interface existente ao DESIGN.md

O guia deve permitir que outra pessoa acrescente uma tela reconhecível como parte do produto e saiba onde encontrar cada componente. Extraia a linguagem visual da aplicação em uso. Em projetos novos sem interface de referência, peça a referência ou esclareça que o trabalho é de criação.

## Encontre o ponto de partida

- Leia as instruções do repositório, o contexto do produto, se existir, e os guias próximos do aplicativo. Em monorepos, identifique o pacote, a rota, a plataforma e o tema solicitados. Resolva a dúvida com o usuário somente se houver alvos plausíveis com linguagens diferentes.
- Se já houver um guia canônico, atualize-o no lugar. Preserve o formato, idioma, frontmatter, decisões, exemplos válidos e edições locais. Respeite arquivos gerados e edite a fonte que os produz. Sem guia, use a raiz do aplicativo ou a convenção de documentação local.
- Se o pedido for só analisar, devolva os achados no chat. Criar o guia deixa o código da aplicação intacto. Implemente uma tela, publique ou altere configurações apenas quando o pedido incluir essas ações.

## Reconstrua uma jornada real

1. Escolha uma tarefa frequente e outra tela que permita testar a generalização, como lista e edição. Registre o perfil, o estado e a revisão de referência. Se só houver uma tela, limite as conclusões a ela.
2. Siga o caminho **rota → tela → componente → variante → estilo efetivo**. Examine o layout herdado, tema ativo, tokens, estilos globais, sobrescritas locais, bibliotecas e breakpoints. Confirme os imports. Um estilo frequente em exemplos, artefatos gerados ou uma página abandonada precisa de evidência de uso antes de virar padrão.
3. Para cada decisão de alto impacto, registre o papel, a fonte relativa ao guia, o símbolo ou seletor, a condição e o valor observado. Conserve unidades, nomes de tokens e regras de herança. Um valor computado em pixels isolado perde informação sobre unidades relativas. Identifique exceções que valem só em um fluxo.
4. Quando puder renderizar, siga [a conferência no navegador](references/verification.md). Há um [medidor opcional](scripts/measure.mjs) para projetos com Playwright. Sem navegador, registre o que o código declara e as verificações pendentes. Não atribua uma captura, fonte renderizada ou conformidade a uma inspeção estática.

## Escreva para quem vai implementar

Use [o modelo de DESIGN.md](assets/design-template.md) como roteiro. Adapte a ordem e descarte seções sem utilidade. Priorize as escolhas que realmente distinguem o produto.

- Relacione cores a ações, superfícies, texto e estados. Descreva hierarquia tipográfica, ritmo, largura útil, densidade, formas, iconografia, ativos e movimento na medida em que orientem a implementação.
- Mostre como usar os componentes reais. Inclua variantes, propriedades relevantes, foco, teclado, mensagens, estados vazios e erros. Explique como a composição muda com a largura, textos longos, permissões e tema.
- Separe **observado**, **decisão registrada** e **proposta**. Compare também frontmatter, tabelas e exemplos do próprio guia. Se houver divergência, mostre as duas versões com escopo e evidência. Preserve a decisão aprovada até esclarecer o conflito. Para falhas de contraste, corte ou foco, descreva o problema e uma alternativa mensurável.
- Quando houver uma tela futura, descreva a tarefa, o componente ou página de referência, a ordem de leitura, as ações, estados e adaptação ao celular. Indique o que pode ser reutilizado e o menor elemento que falta. Mantenha ideias futuras fora do inventário atual.

## Prove que o guia serve

Faça um ensaio com uma tela diferente da usada para extrair as regras. Tente localizar no guia como montar o cabeçalho, uma ação e um estado difícil. Confronte as escolhas com as fontes. Confira os links, o diff, o conteúdo anterior e a ausência de dados privados. Rodar de novo sobre a mesma revisão deve preservar o conteúdo válido, sem duplicar seções nem renovar datas por rotina.

Entregue o caminho do guia, as telas verificadas, uma decisão demonstrada e as lacunas relevantes. Se já estiver correto, explique a evidência e evite reescrever o arquivo.
