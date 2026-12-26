/**
 * Lê o elemento que o teste já localizou. O chamador controla a página,
 * a sessão e o estado. Retorna medidas, sem texto, HTML ou URLs da tela.
 */
export async function measure(locator, timeout = 5000) {
  if (!Number.isSafeInteger(timeout) || timeout < 1 || timeout > 2147483647) {
    throw new RangeError('Informe um prazo positivo em milissegundos.');
  }
  await locator.waitFor({ state: 'visible', timeout });
  return locator.evaluate(async (element, limit) => {
    const doc = element.ownerDocument;
    const win = doc.defaultView;
    const images = element.matches('img') ? [element] : [...element.querySelectorAll('img')];
    const ready = images.filter(img => img.currentSrc && img.getClientRects().length)
      .map(img => img.decode());
    ready.push(doc.fonts.ready);
    // A geometria depende dos filhos e dos contêineres, sem incluir irmãos.
    for (let node = element; node; node = node.parentElement) {
      for (const animation of node.getAnimations({ subtree: node === element })) {
        if (animation.playState === 'running' &&
            Number.isFinite(animation.effect?.getComputedTiming().endTime)) {
          ready.push(animation.finished);
        }
      }
    }
    let timer;
    try {
      await Promise.race([
        Promise.all(ready),
        new Promise((_, reject) => {
          timer = win.setTimeout(() => reject(new Error('Tempo de estabilização excedido.')), limit);
        }),
      ]);
    } finally {
      win.clearTimeout(timer);
    }
    const rect = element.getBoundingClientRect();
    const css = win.getComputedStyle(element);
    if (!element.isConnected || !rect.width || !rect.height || css.visibility !== 'visible') {
      throw new Error('O alvo mudou ou ficou oculto durante a leitura.');
    }
    const keys = [
      'display', 'gap', 'padding', 'margin', 'minHeight', 'maxWidth',
      'fontFamily', 'fontSize', 'fontWeight', 'lineHeight', 'letterSpacing',
      'color', 'backgroundColor', 'borderRadius', 'borderWidth', 'borderColor',
      'boxShadow', 'outlineWidth', 'outlineColor', 'outlineOffset', 'opacity',
      'transitionDuration', 'overflowX', 'overflowY', 'whiteSpace',
    ];
    return {
      viewport: { width: win.innerWidth, height: win.innerHeight, dpr: win.devicePixelRatio },
      box: { x: rect.x, y: rect.y, width: rect.width, height: rect.height },
      style: Object.fromEntries(keys.map(key => [key, css[key]])),
      disabled: element.matches(':disabled, [aria-disabled="true"]'),
      pageOverflow: doc.documentElement.scrollWidth > doc.documentElement.clientWidth,
      contentOverflow: element.scrollWidth > element.clientWidth,
    };
  }, timeout, { timeout });
}
