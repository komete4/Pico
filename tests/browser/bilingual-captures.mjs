#!/usr/bin/env node
// Actual loopback screenshots; no product scripts, altered content or fake UI. MIT.
import assert from 'node:assert/strict';
import {mkdir, writeFile} from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import path from 'node:path';
import {parseArgs} from 'node:util';
import {chromium} from 'playwright';

const {values} = parseArgs({options: {url: {type: 'string'}, output: {type: 'string'},
  executable: {type: 'string'}, mode: {type: 'string', default: 'query'}}});
assert(values.url && values.output, 'Use --url LOOPBACK_URL --output FRESH_DIRECTORY');
const base = new URL(values.url);
assert(base.protocol === 'http:' && ['localhost', '127.0.0.1', '[::1]'].includes(base.hostname));
assert(base.pathname === '/' && !base.search && !base.hash && !base.username && !base.password);
assert(['query', 'rewrite'].includes(values.mode));
const output = path.resolve(values.output);
await mkdir(output, {recursive: false});
const browser = await chromium.launch(values.executable ? {executablePath: values.executable} : {});
const captures = [];
try {
  for (const width of [1440, 390, 320]) {
    for (const color of ['light', 'dark']) {
      for (const [id, language] of [['', 'en'], ['es', 'es'], ['en/learn/markdown', 'en'], ['aprender/markdown', 'es']]) {
        const context = await browser.newContext({javaScriptEnabled: false, colorScheme: color,
          viewport: {width, height: width === 1440 ? 1000 : 844}, deviceScaleFactor: 1});
        const page = await context.newPage();
        const url = new URL(id ? (values.mode === 'query' ? '?' : '') + id : '', base).href;
        const response = await page.goto(url, {waitUntil: 'networkidle'});
        assert.equal(response.status(), 200, url);
        assert.equal(await page.locator('html').getAttribute('lang'), language);
        const name = `${id ? id.replaceAll('/', '-') : 'home'}-${color}-${width}.png`;
        await page.screenshot({path: path.join(output, name)});
        captures.push({file: name, url, language, color, width, status: response.status()});
        await context.close();
      }
    }
  }
  await writeFile(path.join(output, 'captures.json'), JSON.stringify({
    tooling_source_commit: execFileSync('git', ['rev-parse', 'HEAD'], {encoding: 'utf8'}).trim(),
    browser: await browser.version(), mode: values.mode, product_javascript: false,
    scope: 'Actual browser viewport captures, not real browser zoom or a human session', captures,
  }, null, 2) + '\n');
} finally { await browser.close(); }
