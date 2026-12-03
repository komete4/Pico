#!/usr/bin/env node
// Diagnostic browser trace of unchanged legacy pagination links. No product JS. MIT.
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
const expectedFirst = alpha.slice(0, 5);
const expectedSecond = alpha.slice(5);
const datedOrder = ['alpha-1', 'beta-1', 'alpha-2', 'beta-2', 'alpha-3', 'alpha-4',
  'beta-3', 'alpha-5', 'beta-4', 'alpha-6', 'alpha-7'].map(id => 'posts/' + id);
const equal = (left, right) => JSON.stringify(left) === JSON.stringify(right);
const report = {status: 'running', experiment_completed: false, flow_completed: false,
  mode: values.mode, javascriptEnabled: false, url: base.href,
  versions: {node: process.version, playwright: require('playwright/package.json').version},
  oracle: {tag: 'alpha', post_ids: alpha, limit: 5, total_pages: 2,
    first_page: expectedFirst, second_page: expectedSecond},
  trace: [], blocked_actions: [], external_requests: [], harness_errors: [],
  limits: ['Diagnostic legacy-plugin pilot on an isolated loopback copy, not a production port',
    'Original links are clicked unchanged; incorrect tag/pagination behavior is recorded, not repaired',
    'One desktop CSS viewport; no human usability or assistive-technology claim']};
let browser;
try {
  browser = await chromium.launch({headless: true, ...(values.executable ? {executablePath: values.executable} : {})});
  report.versions.chromium = browser.version();
  const context = await browser.newContext({javaScriptEnabled: false,
    viewport: {width: 1280, height: 900}, deviceScaleFactor: 1});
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
    const resolved = href => href === null ? null : new URL(href, page.url()).href;
    async function link(id) {
      const target = page.locator('#' + id);
      assert(await target.count() <= 1, `Unique original pagination control #${id}`);
      const href = await target.count() ? await target.getAttribute('href') : null;
      return {href, url: resolved(href)};
    }
    async function capture(step, response) {
      assert(response && response.status() === 200, `${step} navigation returns HTTP 200`);
      const main = page.locator('main[data-tag-filter]');
      assert.equal(await main.count(), 1, 'Fixture exposes exactly one diagnostic main element');
      const next = await link('next_page_link');
      const previous = await link('prev_page_link');
      const pageNumber = await main.getAttribute('data-page-number');
      const totalPages = await main.getAttribute('data-total-pages');
      const state = {step, url: page.url(), http_status: response.status(),
        filter: (await main.getAttribute('data-tag-filter') ?? '').trim(),
        page_number: /^\d+$/.test(pageNumber ?? '') ? Number(pageNumber) : null,
        total_pages: /^\d+$/.test(totalPages ?? '') ? Number(totalPages) : null,
        post_ids: await main.locator('li[data-post-id]').evaluateAll(elements => elements.map(element => element.getAttribute('data-post-id'))),
        next_href: next.href, next_url: next.url, prev_href: previous.href, prev_url: previous.url,
        screenshot: `${step}.png`};
      await page.screenshot({path: path.join(output, state.screenshot), fullPage: true});
      report.trace.push(state);
      return state;
    }
    async function clickOriginal(id, step) {
      const target = await link(id);
      if (!target.href || !target.url || new URL(target.url).origin !== base.origin) {
        report.blocked_actions.push({step, control: id, href: target.href, url: target.url,
          reason: target.href ? 'non-loopback original target' : 'missing original link'});
        return null;
      }
      const [response] = await Promise.all([
        page.waitForNavigation({waitUntil: 'load'}), page.locator('#' + id).click(),
      ]);
      return capture(step, response);
    }

    await capture('home', await page.goto(base.href, {waitUntil: 'load'}));
    const tagLink = page.locator('a[data-open-tag="alpha"]');
    assert.equal(await tagLink.count(), 1, 'Fixture exposes one alpha link');
    const tagTarget = new URL(await tagLink.getAttribute('href'), page.url());
    assert.equal(tagTarget.origin, base.origin, 'Fixture tag link stays on loopback');
    const [tagResponse] = await Promise.all([
      page.waitForNavigation({waitUntil: 'load'}), tagLink.click(),
    ]);
    await capture('alpha', tagResponse);
    const next = await clickOriginal('next_page_link', 'next');
    const previous = next ? await clickOriginal('prev_page_link', 'prev') : null;
    report.flow_completed = next !== null && previous !== null;

    const first = report.trace.find(state => state.step === 'alpha');
    const second = report.trace.find(state => state.step === 'next');
    const back = report.trace.find(state => state.step === 'prev');
    const forward = [...first.post_ids, ...(second?.post_ids ?? [])];
    const counts = new Map();
    for (const id of forward) counts.set(id, (counts.get(id) ?? 0) + 1);
    const missing = alpha.filter(id => !counts.has(id));
    const repeats = [...counts].filter(([, count]) => count > 1).map(([id, count]) => ({id, count}));
    const unexpected = [...counts.keys()].filter(id => !alpha.includes(id));
    const tagStates = [first, second, back];
    report.contract = {
      reached_posts_keep_date_order: forward.every((id, index) => datedOrder.includes(id)
        && (index === 0 || datedOrder.indexOf(forward[index - 1]) < datedOrder.indexOf(id))),
      tag_retained: report.flow_completed && tagStates.every(state => state.filter === 'alpha'),
      no_other_tag: unexpected.length === 0 && (back?.post_ids ?? []).every(id => alpha.includes(id)),
      first_page_matches_expected: equal(first.post_ids, expectedFirst),
      second_page_matches_expected: second !== undefined && equal(second.post_ids, expectedSecond),
      two_pages_for_tag: report.flow_completed && tagStates.every(state => state.total_pages === 2),
      page_numbers: report.flow_completed && first.page_number === 1 && second.page_number === 2 && back.page_number === 1,
      return_same_first_page: back !== undefined && equal(back.post_ids, first.post_ids),
      return_expected_first_page: back !== undefined && equal(back.post_ids, expectedFirst),
      no_forward_repeats: repeats.length === 0,
      all_alpha_posts_reached: missing.length === 0,
    };
    report.coverage = {forward_post_ids: forward, missing, repeats, unexpected,
      note: 'Coverage/repeats apply only to alpha + next; prev intentionally revisits the first page.'};
    report.contract_ok = report.flow_completed && Object.values(report.contract).every(Boolean)
      && unexpected.length === 0;
    assert.deepEqual(report.external_requests, [], 'The browser must not make external requests');
    report.status = 'completed';
    report.experiment_completed = true;
    report.diagnosis = report.contract_ok ? 'tag_pagination_contract_preserved' : 'tag_pagination_contract_failed';
  } finally {await context.close();}
} catch (error) {
  report.status = 'harness_failed';
  report.harness_errors.push(error.stack ?? String(error));
  process.exitCode = 1;
} finally {
  if (browser) await browser.close();
  await writeFile(path.join(output, 'summary.json'), JSON.stringify(report, null, 2) + '\n');
}
console.log(JSON.stringify({experiment_completed: report.experiment_completed, flow_completed: report.flow_completed,
  contract_ok: report.contract_ok ?? null, diagnosis: report.diagnosis ?? null,
  trace_states: report.trace.length, harness_errors: report.harness_errors.length}, null, 2));
