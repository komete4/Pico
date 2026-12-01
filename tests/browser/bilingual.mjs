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

async function cabrosNavigation(page, profile, realPage, url, languageSwitch) {
  const header = page.locator('header#site-navigation[tabindex="-1"]');
  assert.equal(await header.count(), 1, 'One focusable header navigation target');
  assert.equal(await header.locator('.header-bar .brand').count(), 1, 'Brand belongs to the header bar');
  const primary = header.locator('.header-bar nav.top-nav');
  assert(await primary.count() <= 1, 'Quick navigation is not duplicated');
  assert.equal(await page.locator('nav.top-nav').count(), await primary.count(), 'Any quick navigation belongs to the header bar');
  if (await primary.count()) {
    assert((await primary.getAttribute('aria-label'))?.trim(), 'Quick navigation is named');
    assert(await primary.locator('a[href]').count() > 0, 'Quick navigation contains resolved links');
    assert(await primary.isVisible(), 'Configured quick navigation is visible');
  }
  assert.equal(await header.locator('.header-bar nav.language-switch').count(), 1, 'Language remains in the header bar');
  assert(await languageSwitch.isVisible(), 'Language stays available outside the disclosure');
  const menu = header.locator('details.site-menu');
  const summary = menu.locator(':scope > summary');
  const directory = menu.locator('nav.menu-directory');
  assert.equal(await menu.count(), 1, 'One native header disclosure');
  assert.equal(await summary.count(), 1, 'Disclosure has one direct summary');
  assert((await summary.textContent()).trim(), 'Disclosure is visibly named');
  assert.equal(await directory.count(), 1, 'Disclosure contains the directory landmark');
  assert((await directory.getAttribute('aria-label'))?.trim(), 'Complete header directory is named');
  assert.equal(await menu.locator('nav.language-switch').count(), 0, 'Language is outside the disclosure');
  assert.equal(await menu.getAttribute('open'), null, 'Header disclosure starts closed');
  const duplicateIds = await page.locator('[id]').evaluateAll(elements => {
    const ids = elements.map(element => element.id);
    return [...new Set(ids.filter((id, index) => ids.indexOf(id) !== index))];
  });
  assert.deepEqual(duplicateIds, [], 'Header and sidebar have no duplicate IDs');
  const sidebar = page.locator('aside.directory#page-directory');
  assert.equal(await sidebar.count(), 1, 'The site has one desktop sidebar');
  assert.equal(await page.locator('.site-footer').count(), 1, 'One footer remains outside the content');
  assert.equal(await page.locator('header .site-footer, main .site-footer').count(), 0, 'Footer has its own location');
  const usesMenu = profile.name !== 'desktop';
  assert.equal(await menu.isVisible(), usesMenu, 'Disclosure visibility follows home/mobile layout');
  assert.equal(await directory.isVisible(), false, 'Closed disclosure hides its directory');
  assert.equal(await sidebar.isVisible(), !usesMenu, 'The sidebar is desktop-only');
  const links = selector => selector.locator('.tree a[href]').evaluateAll(elements => elements.map(element => element.href));
  assert.deepEqual(await links(directory), await links(sidebar), 'Both directory presentations contain the same routed links');
  const activeDirectory = usesMenu ? directory : sidebar;
  if (usesMenu) {
    await summary.focus();
    assert(await summary.evaluate(element => element === document.activeElement), 'Summary receives keyboard focus');
    const outline = await summary.evaluate(element => ({style: getComputedStyle(element).outlineStyle,
      width: getComputedStyle(element).outlineWidth}));
    assert(outline.style !== 'none' && parseFloat(outline.width) >= 2, 'Summary has visible keyboard focus');
    await page.keyboard.press('Enter');
    assert.notEqual(await menu.getAttribute('open'), null, 'Enter opens the native header directory');
    assert(await directory.isVisible(), 'Expanded directory is visible');
    assert(await summary.evaluate(element => element === document.activeElement), 'Opening keeps focus on its summary');
    const dimensions = await page.evaluate(() => ({width: document.documentElement.clientWidth,
      scrollWidth: Math.max(document.body.scrollWidth, document.documentElement.scrollWidth)}));
    assert(dimensions.scrollWidth <= dimensions.width + 1, 'Expanded header directory has no page overflow');
  }
  if (realPage) {
    const current = activeDirectory.locator('a[aria-current="page"]');
    assert(await current.count() > 0, 'Active directory identifies this page');
    for (const link of await current.all()) {
      assert(sameUrl(await link.getAttribute('href'), url), 'Active directory current marker names this unit');
      assert(await link.isVisible(), 'Current page is visible in the active directory');
    }
  }
  if (usesMenu) {
    await page.keyboard.press('Space');
    assert.equal(await menu.getAttribute('open'), null, 'Space closes the header directory');
    assert(await summary.evaluate(element => element === document.activeElement), 'Closing keeps focus on its summary');
    await page.keyboard.press('Tab');
    assert(await directory.evaluate(element => !element.contains(document.activeElement)), 'Closed directory is absent from the Tab route');
    await summary.focus();
    await page.keyboard.press('Space');
    assert.notEqual(await menu.getAttribute('open'), null, 'Space also opens the header directory');
    await page.keyboard.press('Enter');
    assert.equal(await menu.getAttribute('open'), null, 'Enter also closes the header directory');
  }
  return {usesMenu, initiallyClosed: true, activeDirectory: usesMenu ? 'header' : 'sidebar'};
}

async function editorialHomeScores(page, profile, language) {
  const scores = page.locator('main .home-scores');
  // The ordinary handbook and optional owner homes need not publish audit scores.
  if (await scores.count() === 0) return null;
  assert.equal(await scores.count(), 1, 'One editorial audit summary');
  assert(await page.locator('body').evaluate(element => element.classList.contains('home')),
    'Audit summary belongs to an editorial home');
  const labels = language === 'en'
    ? ['Performance', 'Accessibility', 'Best practices', 'SEO']
    : ['Rendimiento', 'Accesibilidad', 'Buenas prácticas', 'SEO'];
  const normalize = text => text.replace(/\s+/g, ' ').trim();
  assert.deepEqual((await scores.locator('dt').allTextContents()).map(normalize), labels,
    'The four audit categories use this home language');
  const values = (await scores.locator('dd').allTextContents()).map(text => text.replace(/\s+/g, ''));
  assert.equal(values.length, 4, 'Four published audit values');
  assert(values.every(value => /^100(?:\/100)?$/.test(value)), 'All four recorded audit scores are 100');
  for (const item of await scores.locator('dt, dd').all()) assert(await item.isVisible(), 'Audit value and label remain visible');
  const bridge = page.locator('main .home-bridge:has(.home-scores)');
  const reportLink = bridge.locator('.home-bridge-note a[href]');
  assert.equal(await reportLink.count(), 1, 'One dated source accompanies the four audit values');
  const reportUrl = new URL(await reportLink.getAttribute('href'));
  assert.equal(reportUrl.origin, 'https://pagespeed.web.dev', 'Audit source uses the real HTTPS PageSpeed origin');
  assert.equal(reportUrl.username + reportUrl.password, '', 'Audit link has no embedded credentials');
  assert.equal(reportUrl.pathname, '/analysis/https-pico-gks-es/kp21jhftac8kzpum3iaynh',
    'Audit link identifies the recorded site report');
  assert.equal(reportUrl.searchParams.get('form_factor'), 'desktop', 'The published scores link to the desktop audit');
  const reportLabel = normalize(await reportLink.textContent());
  assert(reportLabel.includes(language === 'en' ? 'Desktop PageSpeed, 1 Dec 2026' : 'PageSpeed en escritorio, 1 dic 2026'),
    'Audit source visibly states its desktop scope and recorded date in this language');
  const scoreBox = await scores.boundingBox();
  const reportBox = await reportLink.boundingBox();
  assert(scoreBox && reportBox && reportBox.y >= scoreBox.y + scoreBox.height - 1,
    'The dated report link sits below all four audit scores');
  const layout = await page.evaluate(() => {
    const inspect = selector => [...document.querySelectorAll(selector)].map(element => {
      const {x, y, width, height} = element.getBoundingClientRect();
      const font = child => {
        const style = getComputedStyle(element.querySelector(child));
        return {family: style.fontFamily, weight: style.fontWeight, size: parseFloat(style.fontSize),
          lineHeight: parseFloat(style.lineHeight), tracking: parseFloat(style.letterSpacing),
          transform: style.textTransform, color: style.color};
      };
      return {x, y, width, height, label: font('dt'), value: font('dd')};
    });
    return {scores: inspect('main .home-scores > div'), stats: inspect('main .stats > div')};
  });
  assert.equal(layout.scores.length, 4, 'Four audit layout cells');
  const near = (left, right, message, tolerance = 1) => assert(Number.isFinite(left) && Number.isFinite(right)
    && Math.abs(left - right) <= tolerance, `${message}: ${left} / ${right}`);
  if (profile.width <= 390) {
    const [first, second, third, fourth] = layout.scores;
    near(first.y, second.y, 'First mobile audit row');
    near(third.y, fourth.y, 'Second mobile audit row');
    near(first.x, third.x, 'First mobile audit column');
    near(second.x, fourth.x, 'Second mobile audit column');
    assert(second.x >= first.x + first.width - 1 && fourth.x >= third.x + third.width - 1,
      'Mobile audit columns do not overlap');
    assert(third.y >= Math.max(first.y + first.height, second.y + second.height) - 1,
      'Mobile audit summary forms two distinct rows');
    for (const cell of layout.scores) near(cell.width, first.width, 'Equal-width mobile audit columns');
  } else {
    assert.equal(layout.stats.length, 4, 'Desktop audit and site statistics each have four columns');
    for (const [index, cell] of layout.scores.entries()) {
      near(cell.y, layout.scores[0].y, 'Desktop audit stays in one row');
      near(cell.x, layout.stats[index].x, 'Desktop audit column aligns with its site statistic');
      near(cell.width, layout.stats[index].width, 'Desktop audit and statistic column widths agree');
      for (const role of ['label', 'value']) {
        const actual = cell[role], expected = layout.stats[index][role];
        for (const property of ['family', 'weight', 'transform', 'color']) {
          assert.equal(actual[property], expected[property], `Desktop ${role} ${property} follows the statistics`);
        }
        for (const property of ['size', 'lineHeight', 'tracking']) {
          near(actual[property], expected[property], `Desktop ${role} ${property} follows the statistics`, .02);
        }
      }
    }
  }
  return {labels, values, reportUrl: reportUrl.href, reportLabel, layout};
}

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
            assert.equal(await page.locator('script:not([src$="/cabros/appearance.js"])').count(), 0, 'Only the optional appearance script is allowed');
            const cabros = await page.locator('link[rel="stylesheet"][href*="/themes/cabros/"]').count() === 1;
            if (cabros && entry.status === 200) {
              const homeScores = await editorialHomeScores(page, profile, entry.language);
              if (homeScores) result.homeScores = homeScores;
            }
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
                if (!cabros) assert(await link.isVisible(), 'Current page remains visible in the open directory');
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
            if (cabros) {
              result.navigation = await cabrosNavigation(page, profile, entry.status === 200, url, languageSwitch);
            } else {
              const menu = page.locator('a[href="#site-navigation"]');
              assert.equal(await menu.count(), 1, 'A visible menu link names the directory');
              assert(await menu.isVisible());
              await menu.focus();
              await page.keyboard.press('Enter');
              assert(await page.locator('#site-navigation').evaluate(element => element === document.activeElement), 'Menu focuses directory without JavaScript');
            }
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
