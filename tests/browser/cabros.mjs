#!/usr/bin/env node
// Acceptance tooling only; the theme never loads this JavaScript. MIT.
import assert from 'node:assert/strict';
import {mkdir, readFile, writeFile} from 'node:fs/promises';
import {createRequire} from 'node:module';
import path from 'node:path';
import {parseArgs} from 'node:util';
import {chromium} from 'playwright';

const require = createRequire(import.meta.url);
const {values} = parseArgs({options: {url: {type: 'string'}, output: {type: 'string'},
  executable: {type: 'string'}, personal: {type: 'string'}, minimal: {type: 'string'}}});
assert(values.url, 'Pass the isolated loopback demo with --url');
const base = new URL(values.url);
assert(['127.0.0.1', 'localhost', '[::1]'].includes(base.hostname), 'Use a loopback preview');
const output = path.resolve(values.output ?? 'artifacts/cabros-browser');
await mkdir(output, {recursive: true});
const axeSource = await readFile(require.resolve('axe-core/axe.min.js'), 'utf8');
const profiles = [
  {name: 'desktop', width: 1440, height: 1000},
  {name: 'mobile', width: 390, height: 844},
  {name: 'compact', width: 320, height: 800},
  {name: 'reflow-400', width: 320, height: 225},
];
const pages = [
  {name: 'home', route: '', status: 200},
  {name: 'manual', route: 'manual', status: 200},
  {name: 'markdown', route: 'aprender/markdown', status: 200},
  {name: 'technical', route: 'specimen', status: 200},
  {name: 'nested', route: 'specimens/notes/nested', status: 200},
  {name: '404', route: 'not-a-real-page', status: 404},
];
const report = {status: 'running', url: base.href, cases: [], failures: [],
  reflowMethod: '320 CSS px viewport equivalent to 1280 px at 400%; not a claim of actual browser zoom',
  versions: {node: process.version, playwright: require('playwright/package.json').version,
    axe: require('axe-core/package.json').version}};
const save = (name, data) => writeFile(path.join(output, name), JSON.stringify(data, null, 2) + '\n');

function check(condition, message) { assert(condition, message); }

async function inspect(page) {
  return page.evaluate(() => {
    const width = document.documentElement.clientWidth;
    const rgb = value => {
      const numbers = value.match(/[\d.]+/g)?.map(Number);
      if (!numbers || numbers.length < 3) throw new Error(`Unsupported color ${value}`);
      return [...numbers.slice(0, 3), numbers[3] ?? 1];
    };
    const over = (fg, bg) => fg.slice(0, 3).map((v, i) => v * fg[3] + bg[i] * (1 - fg[3]));
    const light = color => color.map(v => {
      v /= 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4;
    }).reduce((s, v, i) => s + v * [.2126, .7152, .0722][i], 0);
    const contrast = ['.brand', 'main h1', 'main p', 'nav a', '.eyebrow', '.page-meta',
      '.site-footer', 'pre code', 'th', 'td', '.features small', '.stats dt']
      .flatMap(selector => [...document.querySelectorAll(selector)].filter(el => el.getClientRects().length)
        .slice(0, 2).map(el => {
          const ancestors = [];
          for (let ancestor = el; ancestor; ancestor = ancestor.parentElement) ancestors.unshift(ancestor);
          let background = [255, 255, 255];
          for (const ancestor of ancestors) background = over(rgb(getComputedStyle(ancestor).backgroundColor), background);
          const style = getComputedStyle(el);
          const luminance = [light(over(rgb(style.color), background)), light(background)].sort((a, b) => b - a);
          const large = parseFloat(style.fontSize) >= 24
            || (parseFloat(style.fontSize) >= 18.6667 && parseInt(style.fontWeight) >= 700);
          return {selector, ratio: (luminance[0] + .05) / (luminance[1] + .05), minimum: large ? 3 : 4.5};
        }));
    return {
      width, scrollWidth: Math.max(document.body.scrollWidth, document.documentElement.scrollWidth),
      h1: document.querySelectorAll('h1').length,
      language: document.documentElement.lang,
      bodyClass: document.body.className,
      scripts: document.querySelectorAll('script').length,
      inlineHandlers: [...document.querySelectorAll('*')].flatMap(el => [...el.attributes]
        .filter(attr => /^on/i.test(attr.name)).map(attr => `${el.tagName}[${attr.name}]`)),
      brokenImages: [...document.images].filter(img => !img.complete || img.naturalWidth === 0).map(img => img.src),
      current: [...document.querySelectorAll('nav [aria-current="page"]')].map(el => ({href: el.href,
        visible: !!el.getClientRects().length})),
      clipped: [...document.querySelectorAll('main,header,nav,footer,.prose')].filter(el => el.getClientRects().length)
        .filter(el => {const box = el.getBoundingClientRect(); return box.left < -1 || box.right > width + 1;})
        .map(el => ({tag: el.tagName, class: el.className})),
      scrollRegions: [...document.querySelectorAll('pre,table')].filter(el => el.scrollWidth > el.clientWidth + 1)
        .map(el => ({tag: el.tagName, overflow: getComputedStyle(el).overflowX})),
      contrast,
    };
  });
}

async function keyboard(page) {
  await page.keyboard.press('Tab');
  const skip = page.locator('.skip-link');
  check(await skip.evaluate(el => el === document.activeElement), 'First Tab reaches skip link');
  const box = await skip.boundingBox();
  const viewport = page.viewportSize();
  check(box && box.x >= 0 && box.y >= 0 && box.x + box.width <= viewport.width + 1
    && box.y + box.height <= viewport.height + 1, 'Focused skip link is visible');
  const outline = await skip.evaluate(el => ({style: getComputedStyle(el).outlineStyle,
    width: getComputedStyle(el).outlineWidth}));
  check(outline.style !== 'none' && parseFloat(outline.width) >= 2, 'Keyboard focus has a clear outline');
  await page.keyboard.press('Enter');
  check(await page.locator('#content').evaluate(el => el === document.activeElement), 'Skip link focuses main');
  return {skipVisible: true, mainFocused: true, outline};
}

let browser;
try {
  browser = await chromium.launch({headless: true, ...(values.executable ? {executablePath: values.executable} : {})});
  report.versions.chromium = browser.version();
  for (const colorScheme of ['light', 'dark']) {
    for (const profile of profiles) {
      for (const entry of pages) {
        const id = `${colorScheme}-${profile.name}-${entry.name}`;
        const result = {id, colorScheme, profile, page: entry, requests: [], errors: [], external: []};
        report.cases.push(result);
        const context = await browser.newContext({viewport: {width: profile.width, height: profile.height},
          colorScheme, reducedMotion: 'reduce', deviceScaleFactor: 1});
        const page = await context.newPage();
        page.setDefaultTimeout(8000);
        page.on('pageerror', error => result.errors.push(error.message));
        page.on('console', message => { if (message.type() === 'error') result.errors.push(message.text()); });
        page.on('request', request => result.requests.push({url: request.url(), type: request.resourceType()}));
        await context.route('**/*', async route => {
          const url = new URL(route.request().url());
          if (['http:', 'https:'].includes(url.protocol) && url.origin !== base.origin) {
            result.external.push(url.href); await route.abort('blockedbyclient');
          } else await route.continue();
        });
        try {
          const response = await page.goto(new URL(entry.route, base).href, {waitUntil: 'networkidle'});
          assert.equal(response.status(), entry.status, 'Expected HTTP status');
          await page.evaluate(() => document.fonts.ready);
          result.layout = await inspect(page);
          assert.equal(result.layout.h1, 1, 'Exactly one h1');
          check(result.layout.language, 'Language is set');
          if (entry.name === 'home') check(result.layout.bodyClass.split(' ').includes('home'), 'Editorial home selected');
          assert.equal(result.layout.scripts, 0, 'Product adds no scripts');
          assert.deepEqual(result.layout.inlineHandlers, [], 'No product inline JavaScript');
          assert.deepEqual(result.layout.brokenImages, [], 'All local images load');
          check(result.layout.scrollWidth <= result.layout.width + 1, 'No horizontal page overflow');
          assert.deepEqual(result.layout.clipped, [], 'Landmarks and content fit the viewport');
          if (entry.name === 'home' && profile.name === 'compact') {
            const title = page.locator('.hero h1');
            const original = await title.textContent();
            result.editorialTitleReflow = [];
            try {
              for (const text of ['Documentación', 'Documentation', 'Benutzerhandbuch']) {
                await title.evaluate((element, value) => { element.textContent = value; }, text);
                const dimensions = await page.evaluate(() => ({width: document.documentElement.clientWidth,
                  scrollWidth: Math.max(document.body.scrollWidth, document.documentElement.scrollWidth)}));
                result.editorialTitleReflow.push({text, ...dimensions});
                check(dimensions.scrollWidth <= dimensions.width + 1, `Editorial title fits: ${text}`);
              }
            } finally { await title.evaluate((element, value) => { element.textContent = value; }, original); }
          }
          for (const region of result.layout.scrollRegions) check(['auto', 'scroll'].includes(region.overflow),
            'Wide tables/code remain locally scrollable');
          if (entry.status === 404) {
            assert.deepEqual(result.layout.current, [], '404 invents no current page');
            assert.equal(await page.locator('link[rel="canonical"]').count(), 0, '404 has no canonical');
            check((await page.locator('meta[name="robots"]').getAttribute('content')).includes('noindex'), '404 is noindex');
          } else {
            check(result.layout.current.length > 0 && result.layout.current.every(item => item.visible),
              'Current page is visible in the open hierarchical navigation');
            const canonical = await page.locator('link[rel="canonical"]').getAttribute('href');
            assert.equal(canonical, page.url(), 'Canonical matches the real page');
          }
          for (const sample of result.layout.contrast) check(sample.ratio + .001 >= sample.minimum,
            `Contrast ${sample.selector}: ${sample.ratio.toFixed(2)} < ${sample.minimum}`);
          result.screenshot = `${id}.png`;
          await page.screenshot({path: path.join(output, result.screenshot), fullPage: true});
          // Separate first-screen captures are useful for an honest GitHub composition.
          if (profile.name === 'desktop' || (profile.name === 'mobile' && entry.name === 'home')) {
            await page.screenshot({path: path.join(output, `${id}-viewport.png`)});
          }
          result.keyboard = await keyboard(page);
          if (entry.name === 'technical' && profile.name !== 'desktop') {
            const table = page.locator('main table').first();
            await table.focus();
            check(await table.evaluate(el => el === document.activeElement), 'Wide table accepts keyboard focus');
            const before = await table.evaluate(el => el.scrollLeft);
            await page.keyboard.press('ArrowRight');
            await page.waitForTimeout(200);
            const after = await table.evaluate(el => el.scrollLeft);
            check(after > before, 'ArrowRight scrolls the wide table without pointer or JavaScript');
            result.keyboard.table = {focused: true, scrollBefore: before, scrollAfter: after};
          }
          await page.addScriptTag({content: axeSource});
          const axe = await page.evaluate(async () => window.axe.run(document, {runOnly: {type: 'tag',
            values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice']}}));
          result.axe = {violations: axe.violations, incomplete: axe.incomplete.map(rule => rule.id)};
          await save(`${id}.axe.json`, axe);
          assert.equal(axe.violations.length, 0, 'Axe violations: ' + axe.violations.map(rule => rule.id).join(', '));
          assert.deepEqual(result.external, [], 'No external resource requests');
          assert.deepEqual(result.requests.filter(item => item.type === 'script'), [], 'Product requests no JavaScript');
          // Browser emits an expected resource error for the deliberate HTTP 404 document.
          const unexpectedErrors = result.errors.filter(message => entry.status !== 404
            || !message.includes('404 (Not Found)'));
          assert.deepEqual(unexpectedErrors, [], 'No unexpected console/page errors');
          result.status = 'passed';
          console.log(`PASS ${id}`);
        } catch (error) {
          result.status = 'failed'; result.error = error.stack ?? String(error);
          report.failures.push({id, message: error.message});
          await page.screenshot({path: path.join(output, `${id}-failure.png`), fullPage: true}).catch(() => {});
          console.error(`FAIL ${id}: ${error.message}`);
        } finally { await context.close(); }
      }
    }
  }

  // Crawl every same-origin page link with real HTTP and inspect anchors without executing site JavaScript.
  const context = await browser.newContext({javaScriptEnabled: false, viewport: {width: 390, height: 844}});
  try {
    const page = await context.newPage();
    await page.goto(base.href);
    await keyboard(page);
    const firstSection = page.locator('.tree details').first();
    await firstSection.locator('summary').first().focus();
    await page.keyboard.press('Enter');
    check(await firstSection.getAttribute('open') !== null, 'Keyboard opens native details without JavaScript');
    const links = await page.locator('nav a[href]').evaluateAll(elements => elements.map(el => el.href));
    const unique = [...new Set(links)].filter(href => {
      const url = new URL(href); return url.origin === base.origin && !url.hash;
    });
    const crawl = [];
    for (const href of unique) {
      const response = await context.request.get(href);
      crawl.push({url: href, status: response.status()});
      assert.equal(response.status(), 200, `Navigation target ${href}`);
    }
    report.javascriptDisabled = {status: 'passed', keyboard: 'skip and native details', crawl};
  } finally { await context.close(); }

  for (const [name, address] of [['personal', values.personal], ['minimal', values.minimal]]) {
    if (!address) continue;
    const context = await browser.newContext({javaScriptEnabled: false, viewport: {width: 390, height: 844}});
    try {
      const page = await context.newPage();
      assert.equal((await page.goto(address, {waitUntil: 'networkidle'})).status(), 200);
      const layout = await inspect(page);
      check(layout.scrollWidth <= layout.width + 1 && layout.h1 === 1, `${name} has readable mobile layout`);
      check(layout.scripts === 0, `${name} requires no JavaScript`);
      await page.screenshot({path: path.join(output, `${name}-mobile.png`), fullPage: true});
      report[name] = {status: 'passed', url: address, layout};
    } finally { await context.close(); }
  }
  report.status = report.failures.length ? 'failed' : 'passed';
} catch (error) {
  report.status = 'failed'; report.failures.push({id: 'browser-or-additional-smoke', message: error.stack ?? String(error)});
} finally {
  if (browser) await browser.close();
  await save('summary.json', report);
}
console.log(`${report.cases.filter(entry => entry.status === 'passed').length}/${report.cases.length} browser cases; ${report.failures.length} failures`);
if (report.status !== 'passed') process.exitCode = 1;
