// Pages must be styled and fit in each engine, also when separate requests fail and in engines without
// cascade layers. A production report of an unstyled phone page is the reason for the last two.
import { expect, test } from '@playwright/test';
import { docsPages } from '../src/lib/links.mjs';

const routes = ['./', ...docsPages.map((d) => `./docs/${d.slug}/`), './brand/'];
const look = (page) => page.evaluate(() => {
  const css = (selector, property) => getComputedStyle(document.querySelector(selector))[property];
  const links = [...document.querySelectorAll('header nav[aria-label="Site"] a')].filter((a) => a.offsetParent);
  return {
    font: css('body', 'fontFamily'), background: css('body', 'backgroundColor'),
    navRows: new Set(links.map((a) => Math.round(a.getBoundingClientRect().top))).size,
    navBullets: css('header nav[aria-label="Site"] ul', 'listStyleType'),
    overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
  };
});
const backgrounds = { dark: 'rgb(11, 16, 23)', light: 'rgb(248, 250, 252)' };

async function styled(page, scheme) {
  const found = await look(page);
  expect(found.font).toContain('Inter');
  expect([found.background, await page.evaluate(() => getComputedStyle(document.documentElement).backgroundColor)]).toContain(backgrounds[scheme]);
  expect(found.navRows).toBe(1);
  expect(found.navBullets).toBe('none');
  expect(found.overflow).toBe(0);
}

for (const scheme of ['dark', 'light']) {
  test.describe(`${scheme} theme`, () => {
    test.use({ colorScheme: scheme, reducedMotion: 'reduce' });

    test('every page is styled and fits, with a cold and a warm cache', async ({ page }) => {
      const problems = [];
      page.on('pageerror', (error) => problems.push(error.message));
      page.on('response', (response) => { if (response.status() >= 400) problems.push(`${response.status()} ${response.url()}`); });
      // Each load settles first: leaving a page cancels its search module import, which engines report as an error.
      for (const route of routes) {
        await page.goto(route, { waitUntil: 'networkidle' });
        await styled(page, scheme);
      }
      await page.goto('./', { waitUntil: 'networkidle' });
      await page.reload({ waitUntil: 'networkidle' });
      await styled(page, scheme);
      // Primary controls are large enough to touch.
      for (const control of [page.locator('.home .button.primary'), page.getByRole('tab', { name: 'Intent' }), page.getByRole('button', { name: 'Next stage' })]) {
        expect((await control.boundingBox()).height).toBeGreaterThanOrEqual(page.viewportSize().width < 900 ? 44 : 24);
      }
      expect(problems).toEqual([]);
    });

    test('ecosystem logos load, carry equal weight and lead to their evidence', async ({ page }) => {
      await page.goto('./', { waitUntil: 'networkidle' });
      const logos = page.locator('.ecosystem .mark img:visible');
      await expect(logos).toHaveCount(4);
      for (const logo of await logos.all()) {
        await logo.scrollIntoViewIfNeeded();
        await expect.poll(() => logo.evaluate((img) => img.naturalWidth)).toBeGreaterThan(0);
        const box = await logo.boundingBox();
        expect([Math.round(box.width), Math.round(box.height)]).toEqual([40, 40].map((n) => Math.round(n * (page.viewportSize().width >= 2400 ? 1.25 : page.viewportSize().width >= 1920 ? 1.125 : 1))));
      }
      const tiles = await page.locator('.ecosystem .foundations a').evaluateAll((all) => all.map((a) => { const b = a.getBoundingClientRect(); return [Math.round(b.width), Math.round(b.height)]; }));
      expect(new Set(tiles.map(([width]) => width)).size).toBe(1);
      expect(new Set(tiles.map(([, height]) => height)).size).toBeLessThanOrEqual(2);
      // Links in the providers line and the credits are separate from the cards, which are links as a whole.
      const card = page.locator('.ecosystem .agents li').first();
      await card.scrollIntoViewIfNeeded();
      await card.click({ position: { x: 12, y: 12 } });
      await expect(page).toHaveURL(/docs\/compatibility\/#claude-code$/);
      await expect(page.locator('#claude-code')).toBeInViewport();
    });

    test('pages stay styled when every stylesheet, script and font request fails', async ({ page }) => {
      await page.route(/\.(css|js|woff2)(\?.*)?$/, (route) => route.abort('connectionreset'));
      for (const route of ['./', './docs/installation/']) {
        await page.goto(route, { waitUntil: 'load' });
        await styled(page, scheme);
      }
    });

    test('pages stay readable and navigable without cascade layers', async ({ page }) => {
      // Reproduces an older engine: it does not know CSSLayerBlockRule and drops every @layer block.
      await page.addInitScript(() => { delete window.CSSLayerBlockRule; });
      await page.route((url) => url.pathname.endsWith('/'), async (route) => {
        const response = await route.fetch();
        await route.fulfill({ response, body: (await response.text()).replace(/(<style[^>]*>)([\s\S]*?)(<\/style>)/g, (all, open, css, close) => open + withoutLayers(css) + close) });
      });
      for (const route of ['./', './docs/installation/']) {
        await page.goto(route, { waitUntil: 'load' });
        await expect(page.locator('html')).toHaveClass(/no-layers/);
        await styled(page, scheme);
        await expect(page.getByRole('link', { name: 'Skip to content' })).not.toBeInViewport();
        await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
        if (route === './') {
          // Small print stays small and the logo tiles stay above the line that follows them.
          const ecosystem = await page.evaluate(() => ({
            note: parseFloat(getComputedStyle(document.querySelector('.ecosystem .note')).fontSize), body: parseFloat(getComputedStyle(document.body).fontSize),
            tiles: Math.max(...[...document.querySelectorAll('.ecosystem .foundations a')].map((a) => a.getBoundingClientRect().bottom)),
            next: document.querySelector('.ecosystem .providers').getBoundingClientRect().top,
          }));
          expect(ecosystem.note).toBeLessThan(ecosystem.body);
          expect(ecosystem.tiles).toBeLessThanOrEqual(ecosystem.next);
        }
      }
    });
  });
}

/** CSS with every `@layer name { … }` block removed. */
function withoutLayers(css) {
  let out = '';
  let from = 0;
  for (const match of css.matchAll(/@layer [^;{}]*\{/g)) {
    if (match.index < from) continue;
    let depth = 1;
    let end = match.index + match[0].length;
    while (depth && end < css.length) {
      if (css[end] === '{') depth += 1;
      else if (css[end] === '}') depth -= 1;
      end += 1;
    }
    out += css.slice(from, match.index);
    from = end;
  }
  return out + css.slice(from);
}
