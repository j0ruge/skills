// Execute a partir de um projeto que já tenha Playwright. A página é sintética.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
import { test } from 'node:test';
import { measure } from '../skills/design-from-code/scripts/measure.mjs';

const local = createRequire(resolve('package.json'));
const { chromium } = local('playwright');

test('mede a instância visível e respeita a cascata, o estado e a largura', async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
  try {
    const page = await browser.newPage({ offline: true, viewport: { width: 621, height: 560 } });
    await page.setContent(`
      <style>
        :root { --accent: blue }
        main { --accent: #17634a }
        button { background-color: var(--accent); min-height:42px; font:16px sans-serif }
        button:focus-visible { outline: 3px solid teal }
        @media (max-width:620px) { button { min-height:48px } }
        .old { border-radius:999px }
      </style>
      <main><button>Texto privado</button><input value="Dado privado"></main>
      <button hidden>Oculto</button>`);
    const button = page.getByRole('button');
    const wide = await measure(button);
    assert.equal(wide.viewport.width, 621);
    assert.equal(wide.style.minHeight, '42px');
    assert.equal(wide.style.backgroundColor, 'rgb(23, 99, 74)');
    assert.notEqual(wide.style.borderRadius, '999px');
    assert.equal(wide.pageOverflow, false);
    assert.equal(JSON.stringify(wide).includes('Texto privado'), false);
    assert.equal(JSON.stringify(await measure(page.locator('input'))).includes('Dado privado'), false);
    await page.setViewportSize({ width: 620, height: 560 });
    await page.keyboard.press('Tab');
    const narrow = await measure(button);
    assert.equal(narrow.style.minHeight, '48px');
    assert.equal(narrow.style.outlineWidth, '3px');
    assert.equal(narrow.box.height, 48);
    await button.evaluate(el => { el.style.width = '900px'; el.disabled = true; });
    const overflowing = await measure(button);
    assert.equal(overflowing.pageOverflow, true);
    assert.equal(overflowing.disabled, true);
    await assert.rejects(measure(page.locator('button')));
    await assert.rejects(measure(page.locator('[hidden]'), 250));
    await assert.rejects(measure(button, 0), RangeError);
    // Um filho animado ainda pode mudar a largura de um contêiner parado.
    await page.evaluate(() => {
      const section = document.createElement('section');
      section.style.display = 'inline-block';
      const span = document.createElement('span');
      span.style.cssText = 'display:block;width:120px;height:30px';
      section.append(span);
      document.body.append(section);
      span.animate([{width:'50px'}, {width:'120px'}], {duration:400});
    });
    assert.equal((await measure(page.locator('section'))).box.width, 120);
    await button.evaluate(el => el.animate([{opacity:0},{opacity:1}], {duration:10000}).play());
    await assert.rejects(measure(button, 200), /[Tt]empo|[Tt]imeout/);
    await page.close();
  } finally {
    await browser.close();
  }
});
