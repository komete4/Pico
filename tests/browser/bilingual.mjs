#!/usr/bin/env node
// Real loopback browser acceptance only; no script is added to the product. MIT.
import assert from 'node:assert/strict';
import {mkdir, readFile, writeFile} from 'node:fs/promises';
import {createRequire} from 'node:module';
import path from 'node:path';
import {parseArgs} from 'node:util';
import {fileURLToPath} from 'node:url';
import {chromium} from 'playwright';

const require = createRequire(import.meta.url);
const root = fileURLToPath(new URL('../../', import.meta.url));
const {values} = parseArgs({options: {
  url: {type: 'string'}, routes: {type: 'string'}, output: {type: 'string'},
  executable: {type: 'string'}, mode: {type: 'string', default: 'query'},
  owner: {type: 'string'}, color: {type: 'string', default: 'both'}, inventory: {type: 'string'},
}});
assert(values.url, 'Pass --url for the isolated bilingual site');
const base = new URL(values.url);
assert(['http:', 'https:'].includes(base.protocol)
  && ['127.0.0.1', 'localhost', '[::1]'].includes(base.hostname)
  && !base.username && !base.password, 'Use an HTTP(S) loopback URL without credentials');
assert(base.pathname === '/' && !base.search && !base.hash, 'Use a root-domain preview URL');
assert(['query', 'rewrite'].includes(values.mode));
assert(['light', 'dark', 'both'].includes(values.color));
const contract = JSON.parse(await readFile(values.routes ?? path.join(root, 'docs/revival/i18n-routes.json'), 'utf8'));
assert.deepEqual(contract.languages, ['en', 'es']);
const output = path.resolve(values.output ?? path.join(root, 'artifacts/bilingual-browser'));
await mkdir(output, {recursive: true});
const routeId = id => id === 'index' ? '' : id.replace(/\/index$/, '');
const pageUrl = id => {
  const route = routeId(id);
  return new URL(route ? (values.mode === 'query' ? '?' : '') + route : '', base).href;
};
const sameUrl = (left, right) => decodeURIComponent(left.split('#', 1)[0]) === decodeURIComponent(right.split('#', 1)[0]);
const locales = new Map(contract.routes.flatMap(entry => contract.languages.map(lang => [routeId(entry[lang]), lang])));
locales.set('en/404', 'en');
if (values.owner) locales.set(routeId(values.owner), 'es');
const identify = address => {
  const url = new URL(address);
  return decodeURIComponent(url.search ? url.search.slice(1).split('&', 1)[0] : url.pathname).replace(/^\/+|\/+$/g, '').replace(/\/index$/, '');
};
const entries = contract.routes.flatMap(pair => contract.languages.map(language => ({
  id: pair[language], language, status: pair.http_status,
  other: pair[language === 'en' ? 'es' : 'en'],
})));
entries.push({id: 'en/404', language: 'en', status: 404});
for (const [id, language] of [['missing-bilingual-page', 'en'], ['en/missing-bilingual-page', 'en'], ['es/missing-bilingual-page', 'es']]) {
  entries.push({id, language, status: 404});
}
if (values.owner) entries.push({id: values.owner, language: 'es', status: 200, other: 'index', fallback: true});
if (values.inventory) {
  const inventory = JSON.parse(await readFile(values.inventory, 'utf8'));
  for (const [id, meta] of Object.entries(inventory.pages)) {
    const language = meta.Language ?? contract.unmarked_owner_content_language;
    assert(contract.languages.includes(language), `Inventory language for ${id}`);
    if (!locales.has(routeId(id))) locales.set(routeId(id), language);
    if (entries.some(entry => entry.id === id)) continue;
    const otherLanguage = language === 'en' ? 'es' : 'en';
    const translated = meta.Translations?.[otherLanguage];
    entries.push({id, language, status: id.split('/').at(-1) === '404' ? 404 : 200,
      other: translated ?? (language === 'es' ? 'index' : 'es'), fallback: !translated});
  }
}
const profiles = [
  {name: 'desktop', width: 1440, height: 1000},
  {name: 'mobile', width: 390, height: 844},
  {name: 'compact', width: 320, height: 800},
];
const report = {status: 'running', url: base.href, mode: values.mode,
  javascriptEnabled: false, cases: [], failures: [], human_usability_completed: false,
  versions: {node: process.version, playwright: require('playwright/package.json').version},
  limits: ['CSS viewports at deviceScaleFactor 1; not actual browser zoom',
    'No human usability, assistive-technology or production-server acceptance']};
let browser;
try {
  browser = await chromium.launch({headless: true, ...(values.executable ? {executablePath: values.executable} : {})});
  report.versions.chromium = browser.version();
  for (const colorScheme of values.color === 'both' ? ['light', 'dark'] : [values.color]) {
    for (const profile of profiles) {
      const context = await browser.newContext({javaScriptEnabled: false, viewport: {width: profile.width, height: profile.height},
        colorScheme, reducedMotion: 'reduce', deviceScaleFactor: 1});
      try {
        for (const entry of entries) {
          const id = `${colorScheme}-${profile.name}-${entry.language}-${entry.id.replaceAll('/', '-')}`;
          const result = {id, entry, profile, colorScheme, externalRequests: []};
          report.cases.push(result);
          const page = await context.newPage();
          page.setDefaultTimeout(8000);
          await page.route('**/*', async route => {
            const address = new URL(route.request().url());
            if (['http:', 'https:'].includes(address.protocol) && address.origin !== base.origin) {
              result.externalRequests.push(address.href);
              await route.abort('blockedbyclient');
            } else await route.continue();
          });
          try {
            const url = pageUrl(entry.id);
            assert.equal((await page.goto(url, {waitUntil: 'load'})).status(), entry.status);
            await page.evaluate(() => document.fonts.ready);
            assert.equal(await page.locator('html').getAttribute('lang'), entry.language);
            assert.equal(await page.locator('main h1').count(), 1, 'One content h1');
            assert.equal(await page.locator('script').count(), 0, 'No product JavaScript');
            const dimensions = await page.evaluate(() => ({width: document.documentElement.clientWidth,
              scrollWidth: Math.max(document.body.scrollWidth, document.documentElement.scrollWidth)}));
            result.dimensions = dimensions;
            assert(dimensions.scrollWidth <= dimensions.width + 1, 'No horizontal document overflow');
            const languageSwitch = page.locator('nav.language-switch');
            assert.equal(await languageSwitch.count(), 1, 'One language-switch landmark');
            assert(await languageSwitch.getAttribute('aria-label'), 'Language switch has an accessible name');
            const active = languageSwitch.locator('span[aria-current="true"]');
            assert.equal(await active.count(), 1);
            assert.equal(await active.getAttribute('lang'), entry.language);
            assert((await active.textContent()).trim(), 'Current language is visibly named');
            if (entry.status === 404) {
              assert.equal(await page.locator('link[rel="canonical"]').count(), 0);
              assert.equal(await page.locator('link[rel="alternate"][hreflang]').count(), 0);
              assert((await page.locator('meta[name="robots"]').getAttribute('content')).includes('noindex'));
              assert.equal(await page.locator('nav a[aria-current="page"]').count(), 0);
            } else {
              const canonical = page.locator('link[rel="canonical"]');
              assert.equal(await canonical.count(), 1);
              assert(sameUrl(await canonical.getAttribute('href'), url), 'Self canonical follows the routed page');
              const current = page.locator('nav a[aria-current="page"]');
              assert(await current.count() > 0, 'Navigation identifies the current page');
              for (const link of await current.all()) {
                assert(sameUrl(await link.getAttribute('href'), url), 'Current marker points at this unit');
                assert(await link.isVisible(), 'Current page remains visible in the open directory');
              }
              const other = entry.language === 'en' ? 'es' : 'en';
              const switchLink = languageSwitch.locator(`a[hreflang="${other}"]`);
              assert.equal(await switchLink.count(), 1);
              assert(sameUrl(await switchLink.getAttribute('href'), pageUrl(entry.other)), 'Switch retains the translated unit');
              if (entry.fallback) {
                assert(/\b(home|inicio)\b/i.test(await switchLink.textContent()), 'Unpaired switch visibly names home');
                assert(/\b(home|inicio)\b/i.test(await switchLink.getAttribute('aria-label')), 'Unpaired accessible label names home');
                assert.equal(await page.locator('link[rel="alternate"][hreflang]').count(), 0, 'Unpaired owner content invents no hreflang');
              }
            }
            const navigation = await page.locator('nav a[href]').evaluateAll(links => links
              .filter(link => !link.closest('nav.language-switch')).map(link => link.href));
            for (const target of navigation) {
              if (new URL(target).origin !== base.origin || (new URL(target).hash && sameUrl(target, url))) continue;
              const targetId = identify(target);
              if (!locales.has(targetId)) {
                // Optional CabrOS hubs/specimens may extend the manual map.
                // Check their rendered language rather than guessing from paths.
                const response = await context.request.get(target, {maxRedirects: 0});
                assert.equal(response.status(), 200, `Additional navigation page ${target}`);
                const language = await page.evaluate(body => new DOMParser().parseFromString(body, 'text/html')
                  .documentElement.lang, await response.text());
                assert(contract.languages.includes(language), `Declared language for ${target}`);
                locales.set(targetId, language);
              }
              assert.equal(locales.get(targetId), entry.language, `Navigation language for ${target}`);
            }
            await page.keyboard.press('Tab');
            assert(await page.locator('.skip-link').evaluate(element => element === document.activeElement), 'First Tab reaches skip');
            const skipBox = await page.locator('.skip-link').boundingBox();
            assert(skipBox && skipBox.x >= 0 && skipBox.y >= 0
              && skipBox.x + skipBox.width <= profile.width + 1 && skipBox.y + skipBox.height <= profile.height + 1,
            'Focused skip link is within the viewport');
            const outline = await page.locator('.skip-link').evaluate(element => ({
              style: getComputedStyle(element).outlineStyle, width: getComputedStyle(element).outlineWidth}));
            assert(outline.style !== 'none' && parseFloat(outline.width) >= 2, 'Focused skip link has a visible outline');
            await page.keyboard.press('Enter');
            assert(await page.locator('#content').evaluate(element => element === document.activeElement), 'Skip focuses main without JavaScript');
            const menu = page.locator('a[href="#site-navigation"]');
            assert.equal(await menu.count(), 1, 'A visible menu link names the directory');
            assert(await menu.isVisible());
            await menu.focus();
            await page.keyboard.press('Enter');
            assert(await page.locator('#site-navigation').evaluate(element => element === document.activeElement), 'Menu focuses directory without JavaScript');
            if (entry.status === 200 && profile.name === 'mobile') {
              const other = entry.language === 'en' ? 'es' : 'en';
              const switchLink = languageSwitch.locator(`a[hreflang="${other}"]`);
              await switchLink.click();
              await page.waitForLoadState('load');
              assert(sameUrl(page.url(), pageUrl(entry.other)), 'Actual switch opens the counterpart');
              assert.equal(await page.locator('html').getAttribute('lang'), other);
            }
            assert.deepEqual(result.externalRequests, [], 'No external rendering requests');
            result.status = 'passed';
            console.log(`PASS ${id}`);
          } catch (error) {
            result.status = 'failed';
            result.error = error.stack ?? String(error);
            report.failures.push({id, message: error.message});
            await page.screenshot({path: path.join(output, `${id}-failure.png`), fullPage: true}).catch(() => {});
            console.error(`FAIL ${id}: ${error.message}`);
          } finally { await page.close(); }
        }
      } finally { await context.close(); }
    }
  }
  report.status = report.failures.length ? 'failed' : 'passed';
} catch (error) {
  report.status = 'failed';
  report.failures.push({id: 'browser', message: error.stack ?? String(error)});
} finally {
  if (browser) await browser.close();
  await writeFile(path.join(output, 'summary.json'), JSON.stringify(report, null, 2) + '\n');
}
console.log(`${report.cases.filter(entry => entry.status === 'passed').length}/${report.cases.length} bilingual no-JS cases; ${report.failures.length} failures`);
if (report.status !== 'passed') process.exitCode = 1;
