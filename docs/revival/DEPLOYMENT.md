# Deployment protection and tested server profiles

This independent revival uses a flat installation: application code and private files live beside the public entry point. Configure the web server before exposing that directory. A successful PHP development-server smoke test does not validate deployment protection.

## Supported trust boundary

The publisher controls Markdown, YAML configuration, Twig themes and PHP plugins. Markdown can contain HTML; it is not an untrusted-input sandbox. Twig receives Pico configuration, so never store credentials in theme-visible configuration or publish private drafts inside `content/`. An underscore hides a page from normal routing/navigation; it is not an access-control mechanism for secrets. Keep private material outside the installation.

Only `index.php` is an HTTP PHP entry point. Plugins execute through Pico; their static assets can be public. The supplied protection denies direct configuration, content sources, dependencies, tests, dotfiles, templates, backup files and other PHP paths. Theme/plugin installations that relied on independent PHP endpoints require a separately reviewed server rule; they are outside this minimal profile.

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

Nginx does not read `.htaccess`. Install the rules in [`nginx.conf`](../../tests/deployment/nginx.conf) in the server configuration. The tested first server listens only on loopback port 8082 and uses `/run/php/php8.3-fpm.sock`; adapt the root, hostname, HTTPS listener and FPM socket to the host. Its exact `/index.php` location is the only FastCGI handler. Other PHP paths are denied, private-path regex locations precede routing, and missing public paths reach Pico through `try_files`.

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
