# Conferência visual

Use a ferramenta disponível no projeto. Preserve o ambiente, os testes existentes e as sessões do usuário. Trabalhe com dados fictícios ou conteúdo autorizado. Não registre URLs privadas, conteúdo da conta, credenciais, HTML integral ou dados da tela nos exemplos distribuídos.

## Escolha o que comparar

- Fixe rota, perfil, idioma, tema, dados, escala e largura. Para uma página responsiva, prove uma largura comum, uma estreita e os dois lados de uma quebra que mude a composição. Em aplicativo nativo, use o inspetor e as classes de tamanho da plataforma.
- Compare o controle em repouso e em um estado que mude sua função. Por exemplo, navegue pelo teclado até o campo, provoque um erro com dados fictícios e confira se texto, foco e correção continuam visíveis. Inspecione uma linha longa, uma lista vazia e o retorno à tela anterior quando fizerem parte da tarefa.
- Para capturas do estado final, aguarde o conteúdo correto, a carga das fontes, a decodificação das imagens relevantes e o fim das transições finitas. Use um prazo. Se um recurso falhar, identifique o que faltou. Uma espera fixa não demonstra estabilidade.
- Fixe o mesmo instante ao estudar uma animação. Confira a preferência por movimento reduzido. Em listas atualizáveis, simule uma mudança e repita a consulta na mesma sessão para distinguir o estado inicial do atualizado.
- Verifique a tela além da largura do documento. Uma linha pode cortar texto dentro de um contêiner com overflow oculto e ainda caber na página. Confira o rótulo completo, inclusive em controles desabilitados ou agrupados.

## Medir com Playwright quando já estiver disponível

O módulo `scripts/measure.mjs` pertence à raiz desta skill. Importe-o pelo caminho resolvido da instalação, em um teste local ou ensaio descartável. Não grave o caminho da sua máquina no projeto. O módulo recebe um Locator do Playwright para JavaScript, usa o navegador já aberto e devolve medidas em memória. Ele não inicia servidor, não navega e não salva capturas.

Exemplo dentro de um teste existente. Resolva `moduleUrl` para a URL local do módulo e escolha o nome acessível usado no produto.

```js
const { measure } = await import(moduleUrl);
const action = page.getByRole('button', { name: 'Confirmar', exact: true });
await expect(action).toBeEnabled();
const resting = await measure(action);
await action.hover();
const hovered = await measure(action);
```

A leitura exige um alvo único e visível. O prazo opcional em milissegundos limita cada espera. O resultado contém `viewport`, `box`, `style`, `disabled`, `pageOverflow` e `contentOverflow`. O estilo computado mostra o valor resolvido naquele contexto. Consulte a regra vencedora no código para identificar a variável, a unidade original e a razão da diferença. Para identificar a fonte que desenhou os glifos, use o painel de fontes renderizadas do navegador. Um nome na pilha CSS pode estar ausente do dispositivo.

A medição isolada não prova acessibilidade. Examine visualmente a composição, o fundo efetivo sob o texto, as camadas transparentes, recortes e a navegação. Em projetos sem Playwright, faça o mesmo pelo inspetor ou pelos testes visuais disponíveis. Ao terminar, feche no `finally` somente os recursos de navegador criados para o ensaio.

## Exemplo de decisão que outra pessoa consegue usar

Em um aplicativo fictício, o tema global declara uma ação azul. A área de reservas muda a mesma variável para verde. Lista e detalhe usam a variante primária da mesma ação. A descrição útil indica o componente, a variante e o contêiner que ativa a cor. Uma tela de reembolso dentro dessa área pode reutilizar os três. O verde só se torna regra geral se houver evidência fora da área. Se o guia disser que todas as ações devem ser azuis, registre a divergência e preserve a diretriz até a decisão do responsável.

## Referências

- [MDN, getComputedStyle](https://developer.mozilla.org/en-US/docs/Web/API/Window/getComputedStyle) — limites da leitura de estilos resolvidos.
- [Playwright, comparações visuais](https://playwright.dev/docs/test-snapshots) — condições reproduzíveis para comparar capturas.
- [W3C, refluxo](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html) e [contraste](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) — critérios para identificar problemas no padrão existente.
