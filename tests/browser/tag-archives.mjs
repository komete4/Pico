#!/usr/bin/env node
// Real links in the shipped optional archive example, with product JS disabled. MIT.
import assert from 'node:assert/strict';
import {mkdir, writeFile} from 'node:fs/promises';
import {createRequire} from 'node:module';
import path from 'node:path';
import {parseArgs} from 'node:util';
import {chromium} from 'playwright';

const require = createRequire(import.meta.url);
const {values} = parseArgs({options: {url: {type: 'string'}, mode: {type: 'string'},
  output: {type: 'string'}, executable: {type: 'string'}}});
assert(values.url && values.output && ['query', 'rewrite'].includes(values.mode));
const base = new URL(values.url);
assert(base.protocol === 'http:' && ['127.0.0.1', 'localhost', '[::1]'].includes(base.hostname)
  && base.pathname === '/' && !base.username && !base.password && !base.search && !base.hash,
  'Use a root-mounted HTTP loopback fixture without credentials');
const output = path.resolve(values.output);
await mkdir(output, {recursive: true});
const alpha = Array.from({length: 7}, (_, index) => `posts/alpha-${index + 1}`);
const beta = Array.from({length: 4}, (_, index) => `posts/beta-${index + 1}`);
const order = ['alpha-1', 'beta-1', 'alpha-2', 'beta-2', 'alpha-3', 'alpha-4',
  'beta-3', 'alpha-5', 'beta-4', 'alpha-6', 'alpha-7'].map(id => 'posts/' + id);
const report = {status: 'running', contract_passed: false, mode: values.mode,
  javascriptEnabled: false, url: base.href,
  versions: {node: process.version, playwright: require('playwright/package.json').version},
  oracle: {alpha, beta, global_order: order, limit: 5}, viewports: [], external_requests: [], errors: [],
  limits: ['Synthetic native-copy blog, not a production or independent human usability test',
    'Desktop and mobile CSS viewports; no physical-device, screen-reader or accessibility certification claim',
    'The shipped example is copied unchanged; all archive navigation uses actual rendered links']};
let browser;
try {
  browser = await chromium.launch({headless: true, ...(values.executable ? {executablePath: values.executable} : {})});
  report.versions.chromium = browser.version();
  for (const viewport of [{name: 'desktop', width: 1280, height: 900}, {name: 'mobile', width: 390, height: 844}]) {
    const receipt = {viewport, trace: [], contract_passed: false};
    report.viewports.push(receipt);
    const context = await browser.newContext({javaScriptEnabled: false,
      viewport: {width: viewport.width, height: viewport.height}, deviceScaleFactor: 1});
    try {
      await context.route('**/*', async route => {
        const request = new URL(route.request().url());
        if (request.origin !== base.origin) {
          report.external_requests.push(request.href);
          await route.abort('blockedbyclient');
        } else await route.continue();
      });
      const page = await context.newPage();
      page.setDefaultTimeout(15000);
      page.on('pageerror', error => report.errors.push(String(error)));

      function expectUrl(url, archive, number, contextFields = {}, bare = []) {
        const value = new URL(url);
        assert.equal(value.origin, base.origin, 'Navigation stays on this isolated loopback site');
        const raw = value.search.slice(1).split('&').filter(Boolean);
        const routes = raw.filter(part => !part.includes('='));
        if (values.mode === 'rewrite') {
          assert.equal(decodeURIComponent(value.pathname), '/' + archive, 'Path retains current archive');
          assert.deepEqual(routes, bare, 'Only the expected raw context flags remain; no duplicate Pico route');
        } else if (archive) {
          assert.equal(value.pathname, '/');
          assert.equal(routes.length, 1 + bare.length, 'One Pico route plus the explicitly expected bare context flags');
          assert.equal(decodeURIComponent(routes[0]), archive, 'Query retains current archive');
          assert.deepEqual(routes.slice(1), bare, 'Later query-mode flags retain their bytes and order');
        } else {
          assert.equal(value.pathname, '/');
          assert.deepEqual(routes, bare);
        }
        assert.deepEqual(value.searchParams.getAll('page'), number === 1 ? [] : [String(number)],
          'Page one uses its canonical archive without a redundant page parameter');
        for (const [name, expected] of Object.entries(contextFields)) {
          assert.deepEqual(value.searchParams.getAll(name), expected, 'Named query context survives pagination');
        }
      }

      async function link(rel) {
        const locator = page.locator(`#pagination a[rel="${rel}"]`);
        assert(await locator.count() <= 1, 'Unique ' + rel + ' control');
        const href = await locator.count() ? await locator.getAttribute('href') : null;
        return {href, url: href === null ? null : new URL(href, page.url()).href};
      }

      async function capture(step, response, ids, items, total, number, archive, fields = {}, bare = [], linkBare = bare) {
        assert(response && response.status() === 200, step + ' returns HTTP 200');
        expectUrl(page.url(), archive, number, fields, bare);
        assert.equal(await page.locator('html').getAttribute('data-language-key'),
          values.mode === 'rewrite' ? 'language' : 'Language', 'Exercise both theme-registered and custom language metadata');
        const main = page.locator('main#archive');
        assert.equal(await main.count(), 1, 'The actual archive partial is rendered once');
        const current = Number(await main.getAttribute('data-current-page'));
        const count = Number(await main.getAttribute('data-total-pages'));
        const totalItems = Number(await main.getAttribute('data-total-items'));
        const actual = await main.locator('li[data-post-id]').evaluateAll(elements => elements.map(element => element.getAttribute('data-post-id')));
        const titles = await main.locator('li[data-post-id] > a').allTextContents();
        const expectedTitles = ids.map(id => id.replace('posts/alpha-', 'A').replace('posts/beta-', 'B'));
        assert.deepEqual(actual, ids, step + ': exact ordered entries');
        assert.deepEqual(titles, expectedTitles, step + ': visible post titles');
        assert.equal(new Set(actual).size, actual.length, step + ': no duplicates within this page');
        assert.deepEqual([current, count, totalItems], [number, total, items], step + ': filtered count and page state');
        const next = await link('next');
        const previous = await link('prev');
        assert.equal(next.href !== null, number < total, step + ': next appears only when available');
        assert.equal(previous.href !== null, number > 1, step + ': previous appears only when available');
        if (next.url) expectUrl(next.url, archive, number + 1, fields, linkBare);
        if (previous.url) expectUrl(previous.url, archive, number - 1, fields, linkBare);
        const state = {step, url: page.url(), http_status: response.status(), post_ids: actual, post_titles: titles,
          current_page: current, total_pages: count, total_items: totalItems,
          next_href: next.href, previous_href: previous.href, screenshot: `${viewport.name}-${step}.png`};
        await page.screenshot({path: path.join(output, state.screenshot), fullPage: true});
        receipt.trace.push(state);
        return state;
      }

      async function click(selector) {
        const control = page.locator(selector);
        assert.equal(await control.count(), 1, 'Exactly one real rendered link: ' + selector);
        const target = new URL(await control.getAttribute('href'), page.url());
        assert.equal(target.origin, base.origin);
        const [response] = await Promise.all([
          page.waitForNavigation({waitUntil: 'load'}), control.click(),
        ]);
        return response;
      }

      await capture('home', await page.goto(base.href, {waitUntil: 'load'}), order.slice(0, 5), 11, 3, 1, '');
      const first = await capture('alpha-first', await click('#open-alpha'), alpha.slice(0, 5), 7, 2, 1, 'tags/alpha');
      assert.equal(await page.locator('#pagination a[rel="next"]').innerText(), 'Siguiente', 'Spanish metadata selects Spanish controls');
      const second = await capture('alpha-next', await click('#pagination a[rel="next"]'), alpha.slice(5), 7, 2, 2, 'tags/alpha');
      assert.equal(await page.locator('#pagination a[rel="prev"]').innerText(), 'Anterior');
      const back = await capture('alpha-back', await click('#pagination a[rel="prev"]'), alpha.slice(0, 5), 7, 2, 1, 'tags/alpha');
      assert.deepEqual(back.post_ids, first.post_ids, 'Returning restores exactly A1–A5');
      assert.deepEqual([...first.post_ids, ...second.post_ids], alpha, 'All seven alpha posts once in order, no beta leak');
      await capture('beta', await click('#open-beta'), beta, 4, 1, 1, 'tags/beta');

      const globalFirst = await capture('all-first', await click('#open-all'), order.slice(0, 5), 11, 3, 1, '');
      assert.equal(await page.locator('#pagination a[rel="next"]').innerText(), 'Next', 'English index selects English controls');
      const globalSecond = await capture('all-next', await click('#pagination a[rel="next"]'), order.slice(5, 10), 11, 3, 2, '');
      const globalThird = await capture('all-last', await click('#pagination a[rel="next"]'), order.slice(10), 11, 3, 3, '');
      await capture('all-back-second', await click('#pagination a[rel="prev"]'), order.slice(5, 10), 11, 3, 2, '');
      await capture('all-back-first', await click('#pagination a[rel="prev"]'), order.slice(0, 5), 11, 3, 1, '');
      const reached = [...globalFirst.post_ids, ...globalSecond.post_ids, ...globalThird.post_ids];
      assert.deepEqual(reached, order, 'Global pages cover the eleven posts in original date order');
      assert.equal(new Set(reached).size, 11, 'No duplicates across the three forward pages');

      // Start from named context, then use the rendered controls unchanged.
      const contextUrl = new URL(values.mode === 'query' ? '?tags%2Falpha' : 'tags/alpha', base);
      const fields = {tag: ['alpha'], view: ['compact']};
      contextUrl.search += (contextUrl.search ? '&' : '?') + 'tag=alpha&view=compact';
      await capture('context-first', await page.goto(contextUrl.href, {waitUntil: 'load'}), alpha.slice(0, 5), 7, 2, 1, 'tags/alpha', fields);
      await capture('context-next', await click('#pagination a[rel="next"]'), alpha.slice(5), 7, 2, 2, 'tags/alpha', fields);
      await capture('context-back', await click('#pagination a[rel="prev"]'), alpha.slice(0, 5), 7, 2, 1, 'tags/alpha', fields);

      // Dotted names, repeated keys, empty values and original encoding must
      // survive the real rendered links, not a reconstruction from parsed GET.
      for (const raw of [
        {name: 'dotted-repeated', query: 'view.mode=cards&tag=alpha&tag=beta',
          fields: {'view.mode': ['cards'], tag: ['alpha', 'beta']}},
        {name: 'encoded-empty', query: '%76iew%2Emode=cards&empty=&tag=alpha&tag=beta&q=two%20words&encoded=%26%3D%2f',
          fields: {'view.mode': ['cards'], empty: [''], tag: ['alpha', 'beta'], q: ['two words'], encoded: ['&=/']}},
      ]) {
        const archiveUrl = new URL(values.mode === 'query' ? '?tags%2Falpha' : 'tags/alpha', base).href;
        const initialUrl = archiveUrl + (values.mode === 'query' ? '&' : '?') + raw.query;
        const initial = await capture(raw.name + '-first', await page.goto(initialUrl, {waitUntil: 'load'}),
          alpha.slice(0, 5), 7, 2, 1, 'tags/alpha', raw.fields);
        assert.equal(initial.url, initialUrl, 'Initial query reaches the exact requested URL');
        assert.equal(new URL(initial.next_href, initial.url).href, initialUrl + '&page=2',
          'Next preserves raw query components in order and appends only page=2');
        const following = await capture(raw.name + '-next', await click('#pagination a[rel="next"]'),
          alpha.slice(5), 7, 2, 2, 'tags/alpha', raw.fields);
        assert.equal(following.url, initialUrl + '&page=2');
        assert.equal(new URL(following.previous_href, following.url).href, initialUrl,
          'Previous removes only the owned page parameter');
        const returned = await capture(raw.name + '-back', await click('#pagination a[rel="prev"]'),
          alpha.slice(0, 5), 7, 2, 1, 'tags/alpha', raw.fields);
        assert.equal(returned.url, initialUrl, 'Returning restores the exact original URL');
        assert.deepEqual(returned.post_ids, initial.post_ids, 'Returning restores exactly A1–A5');
      }

      // Removing page=2 must not expose a bare flag as Pico's query route.
      // Only the first bare rewrite component gains '='; query-mode flags and
      // later flags retain their spelling, order and percent encoding.
      for (const raw of [
        {name: 'bare-preview', context: 'preview', firstContext: 'preview=',
          fields: {preview: ['']}},
        {name: 'bare-encoded', context: '%70review&%6cater&x=%2f&view.mode=cards&tag=alpha&tag=beta',
          firstContext: '%70review=&%6cater&x=%2f&view.mode=cards&tag=alpha&tag=beta',
          fields: {preview: [''], later: [''], x: ['/'], 'view.mode': ['cards'], tag: ['alpha', 'beta']}},
        {name: 'bare-later', context: 'view.mode=cards&preview&%6cater&x=%2f',
          firstContext: 'view.mode=cards&preview&%6cater&x=%2f',
          fields: {'view.mode': ['cards'], preview: [''], later: [''], x: ['/']}},
      ]) {
        const archiveUrl = new URL(values.mode === 'query' ? '?tags%2Falpha' : 'tags/alpha', base).href;
        const separator = values.mode === 'query' ? '&' : '?';
        const initialUrl = archiveUrl + separator + 'page=2&' + raw.context;
        const firstContext = values.mode === 'rewrite' ? raw.firstContext : raw.context;
        const expectedFirstUrl = archiveUrl + separator + firstContext;
        const originalBare = raw.context.split('&').filter(part => !part.includes('='));
        const expectedBare = firstContext.split('&').filter(part => !part.includes('='));
        const second = await capture(raw.name + '-page-two', await page.goto(initialUrl, {waitUntil: 'load'}),
          alpha.slice(5), 7, 2, 2, 'tags/alpha', raw.fields, originalBare, expectedBare);
        assert.equal(second.url, initialUrl);
        assert.equal(new URL(second.previous_href, second.url).href, expectedFirstUrl,
          'Previous normalizes only the first bare rewrite component');
        const first = await capture(raw.name + '-actual-prev', await click('#pagination a[rel="prev"]'),
          alpha.slice(0, 5), 7, 2, 1, 'tags/alpha', raw.fields, expectedBare);
        assert.equal(first.url, expectedFirstUrl, 'The previous link really serves Alpha page one');
        assert.equal(new URL(first.next_href, first.url).href, expectedFirstUrl + '&page=2',
          'Next preserves preview and appends only the owned page parameter');
        const returned = await capture(raw.name + '-actual-next', await click('#pagination a[rel="next"]'),
          alpha.slice(5), 7, 2, 2, 'tags/alpha', raw.fields, expectedBare);
        assert.equal(returned.url, expectedFirstUrl + '&page=2');
      }
      receipt.contract_passed = true;
    } finally {await context.close();}
  }
  assert.deepEqual(report.external_requests, [], 'No external browser requests');
  assert.deepEqual(report.errors, [], 'No page errors');
  assert(report.viewports.every(viewport => viewport.contract_passed));
  report.status = 'passed';
  report.contract_passed = true;
} catch (error) {
  report.status = 'failed';
  report.errors.push(error.stack ?? String(error));
  process.exitCode = 1;
} finally {
  if (browser) await browser.close();
  await writeFile(path.join(output, 'summary.json'), JSON.stringify(report, null, 2) + '\n');
}
console.log(JSON.stringify({contract_passed: report.contract_passed, mode: report.mode,
  viewports: report.viewports.map(viewport => ({name: viewport.viewport.name, states: viewport.trace.length,
    contract_passed: viewport.contract_passed})), errors: report.errors}, null, 2));
