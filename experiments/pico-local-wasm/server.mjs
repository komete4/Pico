// Internal PHP-WASM HTTP adapter, not a production server. MIT.
// Protection policy follows scripts/preview.php; Pico itself is unchanged.
import http from 'node:http';
import { readFile, realpath, stat } from 'node:fs/promises';
import { resolve, relative, isAbsolute, extname } from 'node:path';
import { spawn } from 'node:child_process';
import { PHP, setPhpIniEntries } from '@php-wasm/universal';
import { loadNodeRuntime, createNodeFsMountHandler } from '@php-wasm/node';

const root = await realpath(resolve(process.argv[2] || '../../web'));
const port = Number(process.argv[3] || 8139);
if (!Number.isInteger(port) || port < 1024 || port > 65535) throw new Error('Invalid local port');
const url = `http://127.0.0.1:${port}/`;
const php = new PHP(await loadNodeRuntime('8.4', { emscriptenOptions: { processId: process.pid } }));
await php.mount('/site', createNodeFsMountHandler(root));
// Development settings live only in the virtual runtime, not the user's web.
await setPhpIniEntries(php, {'opcache.enable': '0', 'opcache.enable_cli': '0',
  'display_errors': '0', 'log_errors': '1', 'allow_url_fopen': '0'});
const capabilities = (await php.run({code: '<?php echo json_encode(["version"=>PHP_VERSION,"dom"=>class_exists("DOMDocument"),"mbstring"=>extension_loaded("mbstring")]);'})).json;
if (!capabilities.dom || !capabilities.mbstring) throw new Error('Pico requires DOM and mbstring');

const privatePath = /(?:^\/(?:config|content|content-sample|lib|vendor|tests|docs|distribution|scripts)(?:\/|$)|(?:^|\/)\.)/i;
const privateExtension = /\.(?:php[0-9]?|phtml|phar|twig|ya?ml|ini|md|json|lock|log|bak|dist|template)(?:\/|$)/i;
const publicAsset = p => !privatePath.test(p) && /^\/(?:assets|themes|plugins)\//i.test(p)
  && /\.(?:css|js|png|jpe?g|gif|svg|webp|avif|ico|woff2?|txt|pdf|mp4|webm|mp3|ogg)$/i.test(p);
const crawler = p => ['/robots.txt','/llms.txt','/sitemap.xml'].includes(p);
const types = {'.css':'text/css', '.js':'text/javascript', '.png':'image/png', '.jpg':'image/jpeg',
  '.jpeg':'image/jpeg', '.svg':'image/svg+xml', '.gif':'image/gif', '.txt':'text/plain; charset=UTF-8',
  '.xml':'application/xml', '.woff':'font/woff', '.woff2':'font/woff2', '.ico':'image/x-icon'};
function send(res, status, message) { res.writeHead(status, {'Content-Type':'text/plain; charset=UTF-8'}); res.end(message); }

// Serialize requests through the single runtime. No pool, synchronization or
// content import: NODEFS reads the real Windows folder on each request.
let queue = Promise.resolve();
const server = http.createServer((req, res) => {
  queue = queue.then(async () => {
    if (!['GET','HEAD'].includes(req.method)) return send(res,405,'Read-only development preview');
    const raw = req.url || '/';
    let path;
    try { path = decodeURIComponent(raw.split('?')[0]).replaceAll('\\','/'); }
    catch { return send(res,400,'Malformed path'); }
    if (!path.startsWith('/') || path.includes('\0') || privatePath.test(path)
        || (privateExtension.test(path) && path !== '/index.php')) return send(res,403,'Private file');
    if (crawler(path) || publicAsset(path)) {
      let file;
      try { file = await realpath(resolve(root,'.'+path)); if (!(await stat(file)).isFile()) file = null; }
      catch { /* Missing assets follow Pico's normal 404. */ }
      if (file) {
        const rel = relative(root,file);
        const canonical = '/'+rel.replaceAll('\\','/');
        if (isAbsolute(rel) || rel.startsWith('..') || !(crawler(path) ? canonical === path : publicAsset(canonical))) return send(res,403,'Private file');
        res.writeHead(200, {'Content-Type': types[extname(file).toLowerCase()] || 'application/octet-stream'});
        return res.end(req.method === 'HEAD' ? undefined : await readFile(file));
      }
      if (crawler(path)) return send(res,404,'Not found');
    }
    let query = raw.includes('?') ? raw.slice(raw.indexOf('?')+1) : '';
    if (path !== '/' && path !== '/index.php' && (!query || query.split('&')[0].includes('=')))
      query = encodeURIComponent(path.slice(1)) + (query ? '&'+query : '');
    const response = await php.run({scriptPath:'/site/index.php', relativeUri:raw, method:req.method,
      $_SERVER:{DOCUMENT_ROOT:'/site', SCRIPT_FILENAME:'/site/index.php', SCRIPT_NAME:'/index.php',
        REQUEST_URI:raw, QUERY_STRING:query, REMOTE_ADDR:'127.0.0.1', SERVER_ADDR:'127.0.0.1',
        SERVER_PORT:String(port), SERVER_NAME:'127.0.0.1', HTTP_HOST:`127.0.0.1:${port}`, REQUEST_METHOD:req.method}});
    if (response.errors) console.error(response.errors);
    res.writeHead(response.httpStatusCode, response.headers);
    res.end(req.method === 'HEAD' ? undefined : response.bytes);
  }).catch(error => { console.error(error); if (!res.headersSent) send(res,500,'Internal preview error'); else res.destroy(); });
});
server.on('error', error => { console.error(error.code === 'EADDRINUSE' ? `Port ${port} is already in use; no other process was stopped.` : error); shutdown(1); });
server.listen(port,'127.0.0.1', async () => {
  try {
    // Test this already bound listener directly, without a proxy or redirect.
    const status = await new Promise((ok,fail) => {
      const request = http.get(url,{agent:false},response => { response.resume(); response.on('end',()=>ok(response.statusCode)); });
      request.setTimeout(15000,()=>request.destroy(new Error('Readiness timeout'))); request.on('error',fail);
    });
    if (status !== 200) throw new Error(`Pico readiness returned ${status}`);
    console.log(JSON.stringify({ready:true,url,root,capabilities,pid:process.pid}));
    console.log(`Edit Markdown: ${resolve(root,'content/index.md')}\nSave, then refresh. Press Enter or Ctrl+C to stop this Pico instance.`);
    if (process.argv.includes('--open')) {
      const browser = spawn(resolve(process.env.SystemRoot || 'C:/Windows','System32/rundll32.exe'),
        ['url.dll,FileProtocolHandler',url],{detached:true,windowsHide:true,stdio:'ignore'});
      browser.on('error',error=>console.error(`Open ${url} manually: ${error.message}`)); browser.unref();
      console.log(JSON.stringify({browser_launch_requested_after_http_200:true,url}));
    }
  } catch(error) { console.error(error); shutdown(1); }
});
let stopping = false;
function shutdown(code) {
  if (stopping) return;
  stopping = true;
  // Browser keep-alive connections must not hold this local console open.
  server.close(); server.closeAllConnections(); php.exit(); process.exit(code);
}
function stop() { shutdown(0); }
process.on('SIGINT',stop); process.on('SIGTERM',stop);
process.stdin.setEncoding('utf8'); process.stdin.on('data',stop);
