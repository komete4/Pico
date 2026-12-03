#!/usr/bin/env node
// Real optional search journeys over loopback, without product JavaScript. MIT.
import assert from 'node:assert/strict';
import {mkdir, writeFile} from 'node:fs/promises';
import {createRequire} from 'node:module';
import path from 'node:path';
import {parseArgs} from 'node:util';
import {chromium} from 'playwright';

const require = createRequire(import.meta.url);
const {values} = parseArgs({options: {url: {type: 'string'}, mode: {type: 'string'},
  output: {type: 'string'}, executable: {type: 'string'}, phase: {type: 'string', default: 'regular'},
  disabled: {type: 'boolean', default: false}}});
assert(values.url && values.output && ['query', 'rewrite'].includes(values.mode));
const base = new URL(values.url);
assert(base.protocol === 'http:' && ['127.0.0.1', 'localhost', '[::1]'].includes(base.hostname)
  && base.pathname === '/' && !base.username && !base.password && !base.search && !base.hash,
  'Use an isolated root-mounted HTTP loopback site');
const output = path.resolve(values.output);
await mkdir(output, {recursive: true});
const pageUrl = id => new URL(id === 'index' ? '' : values.mode === 'query' ? '?' + encodeURIComponent(id) : id, base).href;
const sameUrl = (left, right) => decodeURIComponent(left) === decodeURIComponent(right);
const profiles = [{name: 'desktop', width: 1280, height: 900}, {name: 'mobile', width: 390, height: 844}];
const languages = [
  {language: 'en', home: 'index', search: 'en/search', label: 'Search', query: 'Your first page', target: 'en/learn/first-page', unavailable: 'Search is unavailable on this site.'},
  {language: 'es', home: 'es', search: 'search', label: 'Buscar', query: 'Tu primera página', target: 'aprender/primera-pagina', unavailable: 'La búsqueda no está disponible en este sitio.'},
];
const report = {status: 'running', mode: values.mode, phase: values.phase, disabled: values.disabled, javascriptEnabled: false,
  versions: {node: process.version, playwright: require('playwright/package.json').version},
  cases: [], failures: [], limits: ['Automated browser/viewport checks, not beginner or assistive-technology acceptance',
    'Loopback development router only; no production deployment']};
let browser;
async function navigate(page, action) {
  const [response] = await Promise.all([page.waitForNavigation({waitUntil: 'load'}), action()]);
  assert(response && response.status() === 200, 'The navigation finishes with HTTP 200');
}
try {
  browser = await chromium.launch({headless: true, ...(values.executable ? {executablePath: values.executable} : {})});
  report.versions.chromium = browser.version();
  for (const profile of profiles) {
    const context = await browser.newContext({javaScriptEnabled: false, viewport: {width: profile.width, height: profile.height}, deviceScaleFactor: 1});
    try {
      for (const entry of languages) {
        const id = `${profile.name}-${entry.language}-${values.disabled ? 'disabled' : 'active'}`;
        const result = {id, externalRequests: [], visited: [], status: 'running'};
        report.cases.push(result);
        const page = await context.newPage();
        page.on('request', request => {if (new URL(request.url()).origin !== base.origin) result.externalRequests.push(request.url());});
        try {
          let response = await page.goto(pageUrl(entry.home));
          assert.equal(response.status(), 200);
          assert.equal(await page.locator('html').getAttribute('lang'), entry.language);
          result.visited.push(page.url());
          const searchLink = page.locator('header .top-nav a').filter({hasText: entry.label});
          assert.equal(await searchLink.count(), 1, 'Optional header navigation identifies one search page');
          assert(await searchLink.isVisible());
          await navigate(page, () => searchLink.click());
          assert(sameUrl(page.url(), pageUrl(entry.search)), 'Home navigation opens the configured search route');
          result.visited.push(page.url());
          assert.equal(await page.locator('html').getAttribute('lang'), entry.language);
          const form = page.locator('form[data-pico-search][role="search"]');
          if (values.disabled) {
            assert.equal(await form.count(), 0);
            assert.equal(await page.locator('[data-pico-search-results]').count(), 0);
            assert((await page.locator('main').textContent()).includes(entry.unavailable));
          } else {
            assert.equal(await form.count(), 1);
            assert.equal((await form.getAttribute('method')).toLowerCase(), 'get');
            const query = form.locator('input[name="q"]');
            assert.equal(await query.count(), 1);
            const inputId = await query.getAttribute('id');
            assert(inputId && (await form.locator(`label[for="${inputId}"]`).textContent()).trim(), 'Search input has a visible label');
            assert.equal(await page.locator('[data-pico-search-state="empty"]').count(), 1);
            await query.fill(entry.query);
            await navigate(page, () => query.press('Enter'));
            assert.equal(await page.locator('html').getAttribute('lang'), entry.language);
            const submitted = new URL(page.url());
            assert.equal(submitted.searchParams.get('q'), entry.query, 'The no-JS GET form sends the actual query');
            if (values.mode === 'query') {
              assert.equal(submitted.pathname, '/');
              assert.equal(decodeURIComponent(submitted.search.slice(1).split('&', 1)[0]), entry.search, 'Unnamed Pico page route survives the GET form');
              assert(!submitted.searchParams.has('pico_search_page'), 'Routing bridge redirects to Pico canonical query route');
            } else assert.equal(submitted.pathname, '/' + entry.search);
            result.visited.push(page.url());
            const links = page.locator('[data-pico-search-results] a[data-page-id]');
            assert(await links.count() > 0);
            assert.equal(await links.first().getAttribute('data-page-id'), entry.target, 'Exact title ranks the correct lesson first');
            assert(sameUrl(await links.first().getAttribute('href'), pageUrl(entry.target)));
            await page.screenshot({path: path.join(output, `${id}-results.png`), fullPage: true});
            await navigate(page, () => links.first().click());
            assert(sameUrl(page.url(), pageUrl(entry.target)), 'A result opens the real canonical lesson');
            assert.equal(await page.locator('html').getAttribute('lang'), entry.language);
            assert(await page.locator('main h1').count() === 1);
            result.visited.push(page.url());
            // Repeat real form submissions for the two non-result states.
            await page.goto(pageUrl(entry.search));
            await page.locator('form[data-pico-search] input[name="q"]').fill('');
            await navigate(page, () => page.locator('form[data-pico-search] button[type="submit"]').click());
            assert.equal(await page.locator('html').getAttribute('lang'), entry.language);
            assert.equal(await page.locator('[data-pico-search-state="empty"]').count(), 1);
            assert.equal(await page.locator('[data-pico-search-results] a[data-page-id]').count(), 0);
            await page.locator('form[data-pico-search] input[name="q"]').fill('noresultsuniquezzq');
            await navigate(page, () => page.locator('form[data-pico-search] button[type="submit"]').click());
            assert.equal(await page.locator('html').getAttribute('lang'), entry.language);
            assert.equal(await page.locator('[data-pico-search-state="none"]').count(), 1);
            assert.equal(await page.locator('[data-pico-search-results] a[data-page-id]').count(), 0);
            assert.equal(await page.locator('form[data-pico-search] input[name="q"]').inputValue(), 'noresultsuniquezzq');
          }
          const dimensions = await page.evaluate(() => ({width: document.documentElement.clientWidth,
            scrollWidth: Math.max(document.body.scrollWidth, document.documentElement.scrollWidth)}));
          assert(dimensions.scrollWidth <= dimensions.width + 1, 'Search state has no horizontal page overflow');
          assert.deepEqual(result.externalRequests, [], 'Rendering makes no external requests');
          result.status = 'passed';
          console.log(`PASS ${id}`);
        } catch (error) {
          result.status = 'failed';
          result.error = error.stack ?? String(error);
          report.failures.push({id, error: result.error});
          await page.screenshot({path: path.join(output, `${id}-failure.png`), fullPage: true}).catch(() => {});
          console.error(`FAIL ${id}: ${error.message}`);
        } finally {await page.close();}
      }
    } finally {await context.close();}
  }
  report.status = report.failures.length ? 'failed' : 'passed';
} catch (error) {
  report.status = 'failed';
  report.failures.push({id: 'browser', error: error.stack ?? String(error)});
} finally {
  if (browser) await browser.close();
  await writeFile(path.join(output, 'summary.json'), JSON.stringify(report, null, 2) + '\n');
}
console.log(`${report.cases.filter(entry => entry.status === 'passed').length}/${report.cases.length} search no-JS journeys; ${report.failures.length} failures`);
if (report.status !== 'passed') process.exitCode = 1;
