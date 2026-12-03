# Deployment protection and tested server profiles

This independent revival uses a flat installation: application code and private files live beside the public entry point. Configure the web server before exposing that directory. A successful PHP development-server smoke test does not validate deployment protection.

## Supported trust boundary

The publisher controls Markdown, YAML configuration, Twig themes and PHP plugins. Markdown can contain HTML; it is not an untrusted-input sandbox. Twig receives Pico configuration, so never store credentials in theme-visible configuration or publish private drafts inside `content/`. An underscore hides a page from normal routing/navigation; it is not an access-control mechanism for secrets. Keep private material outside the installation.

Only `index.php` is a directly accessible HTTP PHP entry point. Plugins execute through Pico; their static assets can be public. The optional PicoRobots integration below has one internally dispatched, XML-guarded adapter; its PHP path remains forbidden over HTTP. The supplied protection denies direct configuration, content sources, dependencies, tests, dotfiles, templates, backup files and other PHP paths. Other theme/plugin installations that relied on independent PHP endpoints require a separately reviewed server rule.

Set an explicit public URL and disable debug in `config/config.yml`:

```yaml
base_url: https://example.org/
rewrite_url: true
debug: false
twig_config:
    debug: false
    cache: false
```

Use a trailing slash and include any installation subdirectory. The historical automatic URL detector trusts `Host` and `X-Forwarded-*`; the minimal deployment profile uses the configured URL instead. The HTTP tests send forged host and forwarding headers and require links to retain the configured origin.

Run PHP with `display_errors=Off`, `log_errors=On`. Logs belong outside the public directory. The web worker needs read permission, not write permission, on code, configuration, content, themes and plugins. Publish files using the site owner's account or deployment process. The test profile uses root-owned files with mode 444 and directories with mode 555 and verifies that `www-data` cannot modify representative code/configuration/content. Twig caching is disabled in this profile; if enabled later, use a separate private writable cache directory.

## Apache 2.4

Ship the root `.htaccess` unchanged and enable `mod_rewrite`, `mod_authz_core`, `mod_dir` and the PHP handler. The document-root directory must allow the supplied directives (`AllowOverride All` in the tested profile). Directory listing and MultiViews are disabled. The rules fail closed with HTTP 403 if `mod_rewrite` is missing.

The checked-in [`apache.conf`](../../tests/deployment/apache.conf) is a loopback CI virtual host using PHP 8.3 mod_php. Replace its hostname, document root and listening port for a real host, and configure HTTPS. If installing below a URL prefix, the host may require `RewriteBase /pico/`; this candidate's server acceptance covers a domain root only. Do not expose a source checkout as the document root. Hosts that ignore `.htaccess` are unsupported until equivalent virtual-host rules are installed and verified.

Apache's default is to ignore `.htaccess` unless enabled; a shipped file alone is no protection. See the [Apache .htaccess documentation](https://httpd.apache.org/docs/2.4/howto/htaccess.html).

## Nginx with PHP-FPM

Nginx does not read `.htaccess`. Install the rules in [`nginx.conf`](../../tests/deployment/nginx.conf) in the server configuration. The tested first server listens only on loopback port 8082 and uses `/run/php/php8.3-fpm.sock`; adapt the root, hostname, HTTPS listener and FPM socket to the host. `/index.php` and the internal named sitemap adapter have fixed FastCGI script paths. Other PHP URLs are denied, private-path regex locations precede routing, and missing public paths reach Pico through `try_files`.

Keep the FastCGI `SCRIPT_FILENAME` fixed to the entry point. Do not replace these rules with a broad `location ~ \.php$` handler. The relevant upstream specifications are [Nginx location matching](https://nginx.org/en/docs/http/ngx_http_core_module.html#location) and [FastCGI parameters](https://nginx.org/en/docs/http/ngx_http_fastcgi_module.html#fastcgi_param).

## Reverse proxy

The second Nginx test server proxies port 8083 to Apache on loopback 8081. The proxy overwrites forwarding headers rather than forwarding client values. Production must restrict backend access to the proxy and configure HTTPS at the public edge. Use the explicit external `base_url` regardless of backend protocol/port. This profile does not add a trusted-proxy framework to Pico's core.

## Repeatable acceptance and limits

On a disposable Ubuntu 24.04 runner with Apache, Nginx, PHP 8.3 mod_php/FPM, DOM and mbstring:

```sh
python3 scripts/build-dist.py --php php8.3 --composer composer
bash tests/deployment/run.sh dist/pico
```

The script intentionally configures local test services under `/etc`; do not run it on a production host. It refuses to overwrite `/var/www/pico-deployment`. It copies the built distribution, adds synthetic public/private probes, fixes its public URL, makes the entire installation read-only, then sends real requests to Apache, Nginx/FPM and the reverse proxy. Each profile checks rendered pages, query/pretty routing, 404 and hidden routing, public assets, private sources, dotfiles, template/config files, direct PHP (including a plugin `index.php`), encoded traversal and forged forwarding headers. A deliberately missing theme then causes a real exception; every profile must return HTTP 500 without public error details. Apache is also restarted without rewrite support to verify failure is closed.

On 2026-11-29, commit `e7bf6fb78e6818a8e182db72b4a8c39dd21fc6a2` passed all **109 real HTTP requests** in the [deployment CI run](https://github.com/komete4/Pico/actions/runs/46312171197). The runner used PHP 8.3.37, Apache 2.4.58 (Ubuntu) and Nginx 1.24.0 (Ubuntu). All three profiles passed their 35 normal requests and deliberately triggered HTTP 500 without public exception details; Apache without `mod_rewrite` returned HTTP 403. The `deployment-evidence` artifact records installed package versions and server error logs. Local Bash/Python/YAML syntax checks also passed.

No production host, TLS termination, Windows IIS, subdirectory installation, hosting panel or externally published service has been tested by this profile. R09 evidence applies to these explicit server configurations and trust boundaries; it is not a general security certification.

## Automation audit

The revival branch's inherited website deployment jobs and stale bot are guarded by `github.repository == 'picocms/Pico'`; the inherited release preparer is likewise restricted to upstream. The new deployment workflow has only `contents: read`, pinned external actions, no publication step and no secrets. The historical `.build/build.sh` still contains an explicit `--publish` option and upstream package assumptions; the revival candidate uses `scripts/build-dist.py` instead. Do not invoke the historical publisher for this line. Original branches and the default branch still carry their original workflow history; repository-wide/default-branch release settings require a separate review before any public release.

The original MIT notice remains in `LICENSE.md`; source headers continue to identify their historical authors. Dependencies retain their own license files in `vendor/`. This deployment work does not establish official succession or ownership of upstream assets.

<a id="issue-23-root-crawler-documents"></a>

## Issue #23: root crawler documents

The bounded [#23](https://github.com/komete4/Pico/issues/23) candidate follows
PR #22 merge `f4f222bc55d5fd0e490a497a149f805a8c25ccd8`. The observed failure
chain was an absent `robots.txt`, followed by the front-controller fallback;
with the live query-routing configuration, that request rendered the homepage
as HTTP 200 HTML. A successful status alone did not establish valid crawl rules.

| Root path | Candidate policy |
| --- | --- |
| `/robots.txt` | Ship the UTF-8 default-allow policy in the native build and serve it as static `text/plain`. Private-file protection remains a server responsibility. |
| `/sitemap.xml`, `/llms.txt` | Serve the exact static file when deliberately published; otherwise return a real 404, never homepage HTML. |

The exact-path exceptions are implemented in Apache `.htaccess`, the preview
router and the Nginx test profile. Core, theme and configuration are unchanged.
No sitemap is published now: the bounded inventory found 67 public, indexable,
internally linked pages and no orphan; a second URL inventory would need upkeep
after owner edits. The exploratory XML stays local and is not a deployment input.
No `llms.txt` is published: no reader need was verified, it is not an SEO
requirement, and the public Markdown manual already explains the project.

Existing practice was checked against Landing Factory commit `6764b468`:
`starter/robots.template.txt`, `docs/LLMS_TXT.md`,
`docs/MEASUREMENT_CONTRACT.md` and `docs/OPTIMIZACION_ENTREGA.md`. The retained
principle is a verified benefit without extra framework, analytics or cache work.

Local native ZIP/tar distribution HTTP and preview checks pass for the clean
candidate. They check the robots MIME/policy, absent optional-file 404s and retained
private-path denial. Review the linked PR's exact-head CI for Apache/Nginx/proxy,
Linux-only crawler-file alias protection and the bounded old/new/old migration.
That fixture requires identical core/default theme/lock bytes, explicitly checks
the reviewed server-rule hashes and still rejects owner-modified `.htaccess`.
No production fix is claimed before deployment.
The owner's linked PSI report was inspected in Chrome: 100/100/100/92, 323
robots syntax errors, Lighthouse 13.6.0, emulated Moto G Power/slow 4G, captured
2026-12-01 at 14:58 CET, without field data. This is the existing report, not a
fresh measurement. Recheck PSI after the approved deployment rather
than predicting a score or ranking improvement.

The production proposal is a **two-file delta**, subject to coordinated approval:

1. Inspect Pico Lab's actual image identity and read-only bind source. Back up the
   complete current tree, save Compose/image identity, verify the archive hash and
   restore into a separate private folder. Record `hola.md`, config and theme hashes.
2. Compare the current `.htaccess` with this patch's parent; resolve owner edits
   before proceeding. Apply only `.htaccess` and `robots.txt` to the restored copy.
   Test with the same immutable Apache image, no public port/domain and no proxy labels.
3. If checks pass and Manu accepts the deployment, atomically replace `robots.txt`
   first, then `.htaccess`, in the existing bind source. Retain publisher ownership
   and permissions. The directory bind sees both files without a Compose/image,
   container, port, domain or shared-proxy change. Do not overlay a complete ZIP:
   the owner's theme/CSS/appearance script is newer than `revival`.
4. Verify HTTPS robots 200/explicit `text/plain`/valid rules, optional-file 404s,
   EN/ES/query routes including `?hola`, appearance controls and private denials.
   Confirm every other file hash is unchanged, including config, hola and the theme.
5. On failure atomically restore the original `.htaccess` and the previous robots
   bytes/presence from the backup; remove only the newly added robots file if it
   was absent before. Recheck HTTPS home/hola and retain the failed patch evidence.
6. After successful deployment repeat PSI mobile, save the new report link and
   compare the lab results and robots audit without claiming field-data gains.

Frozen
`179e449`, `7ef71c2` and historical `f54234a` artifacts keep their identities.

## Optional automatic sitemap · #43

The historical #23 receipt above retains its original scope. The current
[optional PicoRobots port](../../plugins/PicoRobots/README.md) adds automatic
`/sitemap.xml` generation without changing core or the native package's seven
libraries. The plugin is not included in the minimal native ZIP and is disabled
by default. Its EN/ES guide preserves Daniel Rudolf's original MIT attribution,
records the pinned upstream revision and explains explicit enabling and exclusion.

An owner's static root `sitemap.xml` wins in Apache, Nginx/FPM and the preview
router, whether the plugin is enabled or not. If no static file exists, these
profiles may invoke `plugins/PicoRobots/endpoint.php` internally. That small
adapter runs the existing root `index.php`, fixes the endpoint request in query
and rewrite modes, and accepts a successful XML response only. A missing or
disabled plugin remains a real 404; even `content/sitemap.xml.md` cannot spoof
a successful root HTML response. Direct HTTP access to the adapter's PHP path
remains forbidden. Genuine server errors remain errors.

The endpoint builds its inventory on each request and sends `Cache-Control:
no-store`; no writable cache, scheduled builder or deployment is required after
Markdown edits. It uses Pico's current page URLs, including encoded query IDs,
rewritten paths and index aliases. Public EN/ES pages and pages without a
translation are included once; hidden/inaccessible pages, noindex, 404 and
`Sitemap: false` are excluded. It never writes robots rules. If desired, the
publisher adds `Sitemap: https://their-real-domain/sitemap.xml` to their existing
robots file, preserving the indexing policy.

For an existing beta, back up content, configuration, robots, any static sitemap
and server rules. Copy only the optional plugin folder and reconcile the bounded
server-rule change with the owner's configuration; do not overlay a complete
site ZIP. Explicitly enable the plugin, then check XML, canonical URLs and the
live Markdown lifecycle on a copy. To roll back, disable/remove the optional
plugin and restore the previous server rules; the plugin has changed no owner
content or static files. Applying any of this to pico.gks.es requires a separate
decision; this work does not deploy there.

The repeatable acceptance script is [tests/robots-sitemap.py](../../tests/robots-sitemap.py).
It verifies the published native beta's SHA-256 and full manifest before adding
the optional plugin/routing overlay to a new disposable copy. It refuses
unmarked sites and non-loopback HTTP targets. Both routing modes exercise add,
rename, noindex, public again and delete while the same server remains running,
plus static-owner precedence, disabled/absent plugin, XML validity, canonical
uniqueness, bilingual/unpaired pages, private routes and byte restoration.
The [server fixture](../../tests/deployment/sitemap.sh) runs on a disposable
Ubuntu Actions runner only; it tests Apache/mod_php, Nginx/FPM and an Nginx to
Apache reverse proxy, verifies stable service PIDs and web-worker read-only
access. These profiles do not establish TLS, IIS, shared-hosting-panel or
installation-prefix acceptance.
