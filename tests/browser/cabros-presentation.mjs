#!/usr/bin/env node
// Real browser captures and a labelled contact sheet. Test/presentation tooling only. MIT.
import {chromium} from 'playwright';
import {mkdir, readFile, writeFile} from 'node:fs/promises';
import path from 'node:path';
import {parseArgs} from 'node:util';
import {execFileSync} from 'node:child_process';

const {values} = parseArgs({options: {url: {type: 'string'}, native: {type: 'string'}, output: {type: 'string'}}});
if (!values.url || !values.output) throw new Error('Use --url LOOPBACK_URL --output FRESH_DIRECTORY');
for (const address of [values.url, values.native].filter(Boolean)) {
    if (!['localhost', '127.0.0.1', '[::1]'].includes(new URL(address).hostname)) throw new Error('Loopback only');
}
const output = path.resolve(values.output);
await mkdir(output, {recursive: false});
const browser = await chromium.launch();
const captures = [];
try {
    for (const spec of [
        {name: 'home-light', route: '', mode: 'light', width: 1440, height: 850},
        {name: 'home-dark', route: '', mode: 'dark', width: 1440, height: 850},
        {name: 'manual', route: 'aprender/markdown', mode: 'light', width: 1440, height: 1000},
        {name: 'technical', route: 'specimen', mode: 'light', width: 1440, height: 1000, section: 'Código con espacio propio'},
        {name: 'mobile', route: '', mode: 'light', width: 390, height: 1000},
        ...(values.native ? [{name: 'native-comparison', route: 'aprender/markdown', base: values.native, mode: 'light', width: 1440, height: 1000}] : []),
    ]) {
        const context = await browser.newContext({colorScheme: spec.mode, javaScriptEnabled: false,
            viewport: {width: spec.width, height: spec.height}, deviceScaleFactor: 1});
        const page = await context.newPage();
        const url = new URL(spec.route, spec.base ?? values.url).href;
        const response = await page.goto(url, {waitUntil: 'networkidle'});
        if (response.status() !== 200) throw new Error(`Capture failed: ${url}`);
        if (spec.section) await page.getByRole('heading', {name: spec.section, exact: true}).evaluate(el => el.scrollIntoView({block: 'start'}));
        // Capture actual rendered pixels, with no content alteration or injected styling.
        await page.screenshot({path: path.join(output, `${spec.name}.png`)});
        captures.push({...spec, url, status: response.status(), file: `${spec.name}.png`});
        await context.close();
    }
    const embed = async name => 'data:image/png;base64,' + (await readFile(path.join(output, name + '.png'))).toString('base64');
    const images = Object.fromEntries(await Promise.all(['home-light', 'home-dark', 'manual', 'technical', 'mobile'].map(async name => [name, await embed(name)])));
    const html = `<!doctype html><html lang="en"><meta charset="utf-8"><title>Pico CabrOS — real browser captures</title>
<style>*{box-sizing:border-box}body{margin:0;background:#f5f5f5;color:#161616;font:16px Arial,Helvetica,sans-serif;padding:44px 48px;width:1600px}
header{display:flex;justify-content:space-between;align-items:end;border-bottom:2px solid;padding-bottom:22px;margin-bottom:24px}h1{font-size:46px;letter-spacing:-3px;margin:0}header p{font:12px Consolas,monospace;text-transform:uppercase;letter-spacing:1px;margin:0}
.home{display:grid;grid-template-columns:1fr 1fr;gap:24px}.support{display:grid;grid-template-columns:1fr 1fr 260px;gap:24px;margin-top:24px}figure{margin:0;min-width:0}figcaption{font:12px Consolas,monospace;text-transform:uppercase;letter-spacing:.5px;padding-bottom:9px}img{display:block;width:100%;height:auto;border:1px solid #a3a3a3}.support img{height:352px;object-fit:cover;object-position:top}.support .mobile img{object-fit:cover}footer{margin-top:24px;border-top:1px solid #a3a3a3;padding-top:16px;display:flex;justify-content:space-between;font:11px Consolas,monospace;text-transform:uppercase;letter-spacing:.6px}</style>
<header><h1>PICO. / CABROS</h1><p>Native Twig + CSS · System fonts · No product JavaScript</p></header>
<div class="home"><figure><figcaption>01 / Home · Light</figcaption><img src="${images['home-light']}"></figure><figure><figcaption>02 / Home · Dark</figcaption><img src="${images['home-dark']}"></figure></div>
<div class="support"><figure><figcaption>03 / The real handbook</figcaption><img src="${images.manual}"></figure><figure><figcaption>04 / Technical content</figcaption><img src="${images.technical}"></figure><figure class="mobile"><figcaption>05 / Mobile · 390 px</figcaption><img src="${images.mobile}"></figure></div>
<footer><span>Actual browser captures / Local evaluation / Optional API 4 theme</span><span>Open source / MIT / Independent revival</span></footer></html>`;
    await writeFile(path.join(output, 'contact-sheet.html'), html);
    const sheet = await browser.newPage({viewport: {width: 1600, height: 1100}, deviceScaleFactor: 1});
    await sheet.setContent(html, {waitUntil: 'load'});
    await sheet.screenshot({path: path.join(output, 'cabros-github.jpg'), fullPage: true, type: 'jpeg', quality: 88});
    await writeFile(path.join(output, 'captures.json'), JSON.stringify({
        source_commit: execFileSync('git', ['rev-parse', 'HEAD'], {encoding: 'utf8'}).trim(),
        browser: await browser.version(), product_javascript: false, captures,
        composition: 'Labelled real captures, uniformly scaled/cropped; no mockup or invented UI',
        recommended_readme: 'home-light.png',
    }, null, 2) + '\n');
} finally { await browser.close(); }
