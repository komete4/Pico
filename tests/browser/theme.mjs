#!/usr/bin/env node
// Native theme acceptance. Test tooling only: no script is added to the product. MIT.
import assert from 'node:assert/strict';
import {mkdir, readFile, writeFile} from 'node:fs/promises';
import {createRequire} from 'node:module';
import path from 'node:path';
import {parseArgs} from 'node:util';
import {fileURLToPath} from 'node:url';
import {chromium} from 'playwright';

const require = createRequire(import.meta.url);
const root = fileURLToPath(new URL('../../', import.meta.url));
const {values} = parseArgs({options: {url: {type: 'string'}, output: {type: 'string'}, profile: {type: 'string', default:'native'}}});
assert(['native','lab'].includes(values.profile), 'Use native or lab content profile');
assert(values.url, 'Pass --url http://127.0.0.1:PORT/ for the prepared native package');
const base = new URL(values.url);
assert(['http:', 'https:'].includes(base.protocol), 'Preview URL must use HTTP(S)');
assert(['127.0.0.1', 'localhost', '[::1]'].includes(base.hostname), 'Use a loopback preview URL');
assert(base.pathname.endsWith('/') && !base.search && !base.hash, 'Preview URL must end with / and have no query/hash');
const output = path.resolve(values.output ?? path.join(root, 'artifacts/theme'));
await mkdir(output, {recursive: true});
const axeSource = await readFile(require.resolve('axe-core/axe.min.js'), 'utf8');
const tags = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'];
const profiles = [
  {name: 'desktop', width: 1280, height: 900, equivalentZoom: '100%'},
  {name: 'mobile', width: 360, height: 800, equivalentZoom: '100%'},
  {name: 'compact', width: 320, height: 800, equivalentZoom: '100%'},
  {name: 'reflow-200', width: 640, height: 450, equivalentZoom: '1280x900 at 200%'},
  {name: 'reflow-400', width: 320, height: 225, equivalentZoom: '1280x900 at 400%'},
];
const pages = values.profile === 'lab' ? [
  {name:'home',route:'',status:200,current:true},
  {name:'publish',route:'publicar',status:200,current:true},
  {name:'journal',route:'cuaderno',status:200,current:true},
  {name:'project',route:'proyecto',status:200,current:true},
  {name:'install',route:'instalar',status:200,current:true},
  {name:'yaml',route:'aprender/yaml',status:200,current:true},
  {name:'markdown',route:'aprender/markdown',status:200,current:true},
  {name:'twig',route:'referencia/temas-twig',status:200,current:true},
  {name:'resources',route:'ejemplos/recursos',status:200,current:true},
  {name:'missing',route:'not-a-real-page',status:404,current:false},
] : [
  {name: 'home', route: '', status: 200, current: true},
  {name: 'publish', route: '?about', status: 200, current: true},
  {name: 'markdown', route: '?markdown', status: 200, current: true},
  {name: 'missing', route: '?missing', status: 404, current: false},
];
const report = {
  status: 'running', url: base.href, contentProfile: values.profile,
  toolVersions: {node: process.version, playwright: require('playwright/package.json').version,
    axe: require('axe-core/package.json').version},
  reflowMethod: 'Reduced CSS viewport at deviceScaleFactor 1; not a browser zoom or text-only resize claim',
  axeTags: tags, cases: [], failures: [],
};
const save = (name, value) => writeFile(path.join(output, name), JSON.stringify(value, null, 2) + '\n');

async function inspect(page) {
  return page.evaluate(() => {
    const width = document.documentElement.clientWidth;
    const scripts = [...document.querySelectorAll('script')].map(el => el.src || '[inline]');
    const inlineHandlers = [...document.querySelectorAll('*')].flatMap(el =>
      [...el.attributes].filter(attr => /^on/i.test(attr.name)).map(attr => `${el.tagName}[${attr.name}]`));
    const scriptLinks = [...document.querySelectorAll('[href],[src]')].filter(el =>
      [...el.attributes].some(attr => /^(href|src)$/i.test(attr.name) && /^\s*javascript:/i.test(attr.value)))
      .map(el => el.outerHTML);
    return {
      viewportWidth: width,
      scrollWidth: Math.max(document.documentElement.scrollWidth, document.body.scrollWidth),
      scripts, inlineHandlers, scriptLinks,
      clippedContainers: [...document.querySelectorAll('main,header,nav,footer,.prose')].filter(el => {
        const box = el.getBoundingClientRect();
        return box.left < -1 || box.right > width + 1;
      }).map(el => ({tag: el.tagName, className: el.className, width: el.getBoundingClientRect().width})),
      locallyScrollableContent: [...document.querySelectorAll('pre,table')].filter(el => el.scrollWidth > el.clientWidth + 1)
        .map(el => ({tag: el.tagName, width: el.clientWidth, scrollWidth: el.scrollWidth,
          overflowX: getComputedStyle(el).overflowX})),
    };
  });
}

async function semantics(page, entry, url) {
  assert.equal(await page.locator('h1').count(), 1, 'Exactly one h1');
  assert(await page.locator('main h1').isVisible(), 'Page h1 is visible inside main');
  for (const role of ['banner', 'main', 'contentinfo']) {
    assert.equal(await page.getByRole(role).count(), 1, `One ${role} landmark`);
  }
  const navigations = page.getByRole('navigation');
  assert.equal(await navigations.count(), values.profile === 'lab' ? 2 : 1, 'Content and optional language navigation are distinct');
  for (const navigation of await navigations.all()) assert(await navigation.getAttribute('aria-label'), 'Navigation is named');
  const current = page.locator('nav [aria-current="page"]');
  assert.equal(await current.count(), entry.current ? 1 : 0, 'Navigation marks only the current real page');
  if (entry.current) assert.equal(new URL(await current.getAttribute('href'), base).href, url.href);
  assert(await page.title(), 'Document has a title');
  assert(await page.locator('html').getAttribute('lang'), 'Document declares language');
  assert.equal(await page.locator('.site-footer a').getAttribute('href'),
    'https://github.com/komete4/Pico/tree/revival', 'Footer points at the independent recovery line');
}

async function keyboard(page) {
  await page.keyboard.press('Tab');
  assert(await page.locator('.skip-link').evaluate(el => el === document.activeElement), 'First Tab reaches skip link');
  const box = await page.locator('.skip-link').boundingBox();
  assert(box && box.x >= 0 && box.y >= 0, 'Focused skip link is on screen');
  const viewport = page.viewportSize();
  assert(box.x + box.width <= viewport.width + 1 && box.y + box.height <= viewport.height + 1,
    'Focused skip link fits within the visible viewport');
  const focus = await page.locator('.skip-link').evaluate(el => {
    const style = getComputedStyle(el);
    return {outlineStyle: style.outlineStyle, outlineWidth: style.outlineWidth,
      text: el.textContent.trim(), href: el.getAttribute('href')};
  });
  assert.notEqual(focus.outlineStyle, 'none', 'Keyboard focus has an outline');
  assert(parseFloat(focus.outlineWidth) >= 2, 'Keyboard outline is visible');
  assert.equal(focus.href, '#content', 'Skip link names main target');
  await page.keyboard.press('Enter');
  await page.waitForFunction(() => document.activeElement?.id === 'content');
  return {...focus, skipLinkBox: box, targetFocused: true};
}

async function contrastSamples(page) {
  return page.evaluate(() => {
    const rgb = value => {
      const numbers = value.match(/[\d.]+/g)?.map(Number);
      if (!numbers || numbers.length < 3) throw new Error(`Unsupported computed color: ${value}`);
      return [...numbers.slice(0, 3), numbers[3] ?? 1];
    };
    const composite = (foreground, background) => foreground.slice(0, 3)
      .map((value, index) => value * foreground[3] + background[index] * (1 - foreground[3]));
    const luminance = color => color.map(value => {
      value /= 255;
      return value <= .04045 ? value / 12.92 : ((value + .055) / 1.055) ** 2.4;
    }).reduce((sum, value, index) => sum + value * [.2126, .7152, .0722][index], 0);
    return ['.brand', 'nav a', 'main h1', 'main p', '.site-footer span', '.site-footer a', '.skip-link']
      .flatMap(selector => [...document.querySelectorAll(selector)].slice(0, 2).map(el => {
        const ancestors = [];
        for (let parent = el; parent; parent = parent.parentElement) ancestors.unshift(parent);
        let background = [255, 255, 255];
        for (const parent of ancestors) background = composite(rgb(getComputedStyle(parent).backgroundColor), background);
        const style = getComputedStyle(el);
        const foreground = composite(rgb(style.color), background);
        const light = [luminance(foreground), luminance(background)].sort((a, b) => b - a);
        const ratio = (light[0] + .05) / (light[1] + .05);
        const large = parseFloat(style.fontSize) >= 24
          || (parseFloat(style.fontSize) >= 18.6667 && parseInt(style.fontWeight) >= 700);
        return {selector, text: el.textContent.trim().slice(0, 80), foreground, background,
          fontSize: style.fontSize, fontWeight: style.fontWeight, ratio, minimum: large ? 3 : 4.5};
      }));
  });
}

async function runCase(browser, colorScheme, profile, entry) {
  const id = `${colorScheme}-${profile.name}-${entry.name}`;
  const result = {id, colorScheme, profile, page: entry, status: 'running', externalRequests: [], requests: [], pageErrors: []};
  report.cases.push(result);
  const context = await browser.newContext({viewport: {width: profile.width, height: profile.height},
    colorScheme, reducedMotion: 'reduce', deviceScaleFactor: 1});
  const page = await context.newPage();
  page.setDefaultTimeout(10000);
  page.on('pageerror', error => result.pageErrors.push(error.message));
  page.on('request', request => result.requests.push({url: request.url(), type: request.resourceType()}));
  await context.route('**/*', async route => {
    const url = new URL(route.request().url());
    if (['http:', 'https:'].includes(url.protocol) && url.origin !== base.origin) {
      result.externalRequests.push(url.href);
      await route.abort('blockedbyclient');
    } else await route.continue();
  });
  try {
    const url = new URL(entry.route, base);
    const response = await page.goto(url.href, {waitUntil: 'networkidle'});
    assert.equal(response.status(), entry.status, 'Expected page HTTP status');
    await page.evaluate(() => document.fonts.ready);
    await semantics(page, entry, url);
    result.layout = await inspect(page);
    assert(result.layout.scrollWidth <= result.layout.viewportWidth + 1, 'No horizontal document overflow');
    assert.deepEqual(result.layout.clippedContainers, [], 'Landmarks/prose remain inside viewport');
    assert.deepEqual(result.layout.scripts, [], 'Product has no script elements');
    assert.deepEqual(result.layout.inlineHandlers, [], 'Product has no inline JavaScript handlers');
    assert.deepEqual(result.layout.scriptLinks, [], 'Product has no javascript: URLs');
    for (const region of result.layout.locallyScrollableContent) {
      assert(['auto', 'scroll'].includes(region.overflowX), 'Wide code/tables scroll locally');
    }
    result.screenshot = `${id}.png`;
    await page.screenshot({path: path.join(output, result.screenshot), fullPage: true});
    result.keyboard = await keyboard(page);
    result.contrast = await contrastSamples(page);
    for (const sample of result.contrast) assert(sample.ratio + .001 >= sample.minimum,
      `Contrast ${sample.selector}: ${sample.ratio.toFixed(2)} < ${sample.minimum}`);
    await page.addScriptTag({content: axeSource});
    const axe = await page.evaluate(async selectedTags => window.axe.run(document, {
      runOnly: {type: 'tag', values: selectedTags},
    }), tags);
    await save(`${id}.axe.json`, axe);
    const contrastRule = rules => rules.filter(rule => rule.id === 'color-contrast');
    result.axe = {version: axe.testEngine.version, violations: axe.violations, incomplete: axe.incomplete,
      passes: axe.passes.map(rule => rule.id), contrastPasses: contrastRule(axe.passes),
      contrastIncomplete: contrastRule(axe.incomplete)};
    assert.equal(axe.violations.length, 0,
      'Axe WCAG A/AA or best-practice violations: ' + axe.violations.map(rule => rule.id).join(', '));
    assert.deepEqual(result.axe.contrastIncomplete, [], 'No unresolved axe color contrast checks');
    assert.deepEqual(result.externalRequests, [], 'No external resources requested');
    assert.deepEqual(result.requests.filter(request => request.type === 'script'), [], 'Product fetches no JavaScript');
    assert.deepEqual(result.pageErrors, [], 'No page JavaScript errors');
    result.status = 'passed';
    console.log(`PASS ${id}`);
  } catch (error) {
    result.status = 'failed';
    result.error = error.stack ?? String(error);
    report.failures.push({id, message: error.message});
    await page.screenshot({path: path.join(output, `${id}.failure.png`), fullPage: true}).catch(() => {});
    console.error(`FAIL ${id}: ${error.message}`);
  } finally {
    await save(`${id}.json`, result);
    await context.close();
  }
}

let browser;
try {
  browser = await chromium.launch({headless: true});
  report.toolVersions.chromium = browser.version();
  for (const colorScheme of ['light', 'dark']) {
    for (const profile of profiles) {
      for (const entry of pages) await runCase(browser, colorScheme, profile, entry);
    }
  }
  // Independent native-navigation smoke with product JavaScript disabled.
  const context = await browser.newContext({javaScriptEnabled: false, viewport: {width: 320, height: 800}});
  try {
    const externalRequests = [];
    await context.route('**/*', async route => {
      const url = new URL(route.request().url());
      if (['http:', 'https:'].includes(url.protocol) && url.origin !== base.origin) {
        externalRequests.push(url.href);
        await route.abort('blockedbyclient');
      } else await route.continue();
    });
    const page = await context.newPage();
    assert.equal((await page.goto(base.href)).status(), 200);
    await page.keyboard.press('Tab');
    assert(await page.locator('.skip-link').evaluate(el => el === document.activeElement));
    await page.keyboard.press('Enter');
    assert(await page.locator('#content').evaluate(el => el === document.activeElement));
    await page.locator('nav').getByRole('link', {name: 'Publish', exact: true}).click();
    if (values.profile === 'lab') assert.equal(new URL(page.url()).pathname, '/en/publish');
    else assert.equal(new URL(page.url()).search, '?about');
    assert(await page.locator('h1').isVisible());
    if (values.profile === 'lab') {
      const section = page.locator('details').filter({has: page.locator('a[href$="en/learn/yaml"]')});
      const summary = section.locator('summary');
      await summary.focus();
      await page.keyboard.press('Enter');
      assert(await section.getAttribute('open') !== null, 'Keyboard opens the documentation section');
      await section.getByRole('link', {name: 'Understanding YAML', exact: true}).click();
      assert.equal(new URL(page.url()).pathname, '/en/learn/yaml');
      assert(await page.locator('nav [aria-current="page"]').isVisible());
      await page.locator('.language-switch a[hreflang="es"]').click();
      assert.equal(new URL(page.url()).pathname, '/aprender/yaml');
      assert.equal(await page.locator('html').getAttribute('lang'), 'es');
      assert(await page.locator('nav [aria-current="page"]').isVisible());
    }
    assert.deepEqual(externalRequests, [], 'No external resources with JavaScript disabled');
    report.javascriptDisabled = {status: 'passed', viewportWidth: 320, externalRequests,
      checks: ['home', 'keyboard skip', 'navigation', ...(values.profile === 'lab' ? ['keyboard section menu', 'nested chapter'] : [])]};
  } finally {
    await context.close();
  }
  report.status = report.failures.length ? 'failed' : 'passed';
} catch (error) {
  report.status = 'failed';
  report.failures.push({id: 'browser-or-no-js-smoke', message: error.stack ?? String(error)});
} finally {
  if (browser) await browser.close();
  await save('summary.json', report);
}
console.log(`${report.cases.filter(entry => entry.status === 'passed').length}/${report.cases.length} theme cases passed; ${report.failures.length} failures`);
if (report.status !== 'passed') process.exitCode = 1;
