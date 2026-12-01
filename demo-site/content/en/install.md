---
Title: Install
Description: Install the native ZIP or complete manual on compatible PHP hosting, set its address and check its protections.
Language: en
Translations:
    en: en/install
    es: instalar
---

# Install, check, write.

This guide is for a new manual installation on hosting you control. You can use
it for your first experiment and keep the manual as content on your own site.

<!-- pico-one-command:start -->
<h2 id="pico-one-command">Install Pico in one command</h2>

One command. Your own Pico.

Linux with Docker and Docker Compose. Run from an empty directory, then open `http://127.0.0.1:8132/`.

```bash
( pico_installer=$(mktemp) && trap 'rm -f -- "$pico_installer"' EXIT && curl -fsSL 'https://raw.githubusercontent.com/komete4/Pico/0174bdbc90532a99f8f8ef6168cbbd28129179c9/scripts/install-native.sh' -o "$pico_installer" && bash "$pico_installer" )
```

[Installer guide, remote access and recovery](https://github.com/komete4/Pico/blob/revival/docs/revival/ONE-COMMAND.md)
<!-- pico-one-command:end -->

## 1. Choose the right package

| Prepared archive | Contents | Use |
| --- | --- | --- |
| [`pico-revival-0.1.0-beta.1.zip`](https://github.com/komete4/Pico/releases/download/revival-v0.1.0-beta.1/pico-revival-0.1.0-beta.1.zip) | Engine, seven libraries and native welcome pages | Start with the minimum |
| [`pico-website-0.1.0-beta.1.zip`](https://github.com/komete4/Pico/releases/download/revival-v0.1.0-beta.1/pico-website-0.1.0-beta.1.zip) | The same engine, bilingual handbook and CabrOS | Learn and edit real content |

These packages are part of the [experimental 0.1.0-beta.1 release](https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1).
Do not confuse them with GitHub's **Code → Download ZIP**: the source ZIP is not
the installable package with its libraries.

The manual package includes `LEEME.md`, a laboratory manifest and the original
candidate manifest outside the `pico/` directory. **Only the contents of `pico/`
make up the web installation.** Keep verification documents on your computer,
outside the published directory.

## 2. Check the archive before extracting it

Keep the ZIP and its [`SHA256SUMS`](https://github.com/komete4/Pico/releases/download/revival-v0.1.0-beta.1/SHA256SUMS) together. In PowerShell, from that directory:

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath .\pico-website-0.1.0-beta.1.zip
Get-Content -LiteralPath .\SHA256SUMS
```

On Linux, from the same directory, you can use `sha256sum --ignore-missing -c SHA256SUMS`.
Check that the ZIP you downloaded reports `OK`. If you verify manually,
compare all 64 SHA-256 characters, ignoring letter case. If they do not match,
obtain a correct copy before continuing. The hash checks integrity against the
list you received; it does not authenticate the author if both files came from
an unknown source. Keep the commit recorded in the manifest too.

## 3. Confirm the hosting requirements

The fork's tested matrix covers **PHP 8.3, 8.4 and 8.5**, with **DOM and native
mbstring**, using security-patched versions. You do not need MySQL or Composer
to upload the prepared ZIP. Confirm PHP and its extensions in the hosting panel
or with your provider.

The server needs to read files; it does not need to write content through the
web. PHP should use `display_errors=Off` and send errors to private logs. Do not
leave a public `phpinfo.php` behind after checking the configuration.

## 4. Extract into a new directory

Do not mix your first experiment with an existing website. Extract the ZIP on
your computer. Upload **all the contents** of `pico/`, including `.htaccess`,
to the new directory that will be the document root, for example `pico-test`.
The entry point must be directly inside it:

```text
pico-test/              ← document root configured in your hosting
├── index.php
├── .htaccess
├── content/index.md
├── config/config.yml
├── themes/default/      ← native theme
├── themes/cabros/       ← bilingual package only
├── assets/manual/       ← the manual's public image
├── lib/
└── vendor/
```

Do not point the document root at `content/` or at the outer directory holding
the ZIP and manifests. Enable hidden-file visibility in your transfer client
so that `.htaccess` is not lost.

## 5. Configure your real address

Open `pico/config/config.yml` before uploading, or `config/config.yml` if you
are already inside the site. Replace the example address with your exact public
URL, including the final `/`. For example, for the manual package:

```yaml
site_title: My Pico laboratory
base_url: https://example.com/pico/
rewrite_url: false
debug: false
timezone: Europe/Madrid
language: es
date_format: 'php:d/m/Y'
theme: cabros
twig_config:
    autoescape: html
    debug: false
    cache: false
```

`example.com` is an example you must replace. If you publish at a subdomain's
root, the address does not contain `/pico/`. With `rewrite_url: false`, pages
use queries, such as `?en/publish`. Links using Pico's placeholder adapt.
The `language: es` fallback deliberately preserves unmarked Spanish owner
content; shipped English pages identify themselves with `Language: en`.

The repository's `demo-site/config/config.yml` uses the project's demonstration
address with rewriting enabled. The manual ZIP builder changes **only its copy**
to `https://example.com/` with rewriting disabled; its manifest records that
difference. Always set your own copy's address and check its routing contract.
The demonstration's initial origin is documented, but owner changes require
their own inventory before an upgrade; compare those files before replacing
them with package contents.

## 6. Protect the sources before opening the site

Pico has a flat structure: private files sit beside `index.php`. PHP rendering
the home page does not prove that those files are protected.

**Apache 2.4:** keep the package's complete `.htaccess`. The tested profile
uses `AllowOverride All`, `mod_rewrite`, `mod_authz_core`, `mod_dir` and a PHP
handler. Disable directory listings and MultiViews, as those rules do. If your
hosting ignores `.htaccess`, wait until equivalent rules are verified. The
package returns 403 when rewrite is missing. `rewrite_url: false` only changes
links; protection is still necessary.

**Nginx:** it does not interpret `.htaccess`. Your hosting administrator must
adapt the [real Nginx profile](https://github.com/komete4/Pico/blob/revival/tests/deployment/nginx.conf),
including the denials and the single PHP entry point `/index.php`. A generic
rule that executes any `.php` is not enough.

The tested server profiles cover a domain root. A subdirectory, TLS and a
hosting panel need checks in their own environment; Apache may need an adapted
`RewriteBase`. Read the [deployment scope](https://github.com/komete4/Pico/blob/revival/docs/revival/DEPLOYMENT.md).
The built-in `php -S` server and preview router are for local testing only,
never the production recipe.

## 7. Check the installation

1. Open the home page and an internal page. Links and the image should use
   your own address; also check that the stylesheet loads.
2. Request `/config/config.yml`, `/content/index.md`, `/vendor/autoload.php`,
   `/lib/Pico.php` and `/themes/cabros/index.twig`, including any installation
   prefix. They must return 403 or 404 **without showing their contents**.
   An error page with a 200 response does not demonstrate a correct denial.
3. Try an invented address: it must return HTTP 404. You can see the status in
   your browser's network tools or with `curl -I`, after adapting the URL.
4. Change a sentence in `content/index.md`, save and reload. Then create
   `content/hello.md` by following [Publish](%base_url%?en/publish).
5. If you want clean addresses, verify the real rules first, then change to
   `rewrite_url: true`. Check links, images and 404 responses again.

If a protection fails, remove public exposure until it is corrected. Do not
copy secrets or drafts into the web tree for the test.

## Your first-session exercise

Install into a new directory, publish a page with your words and your own image,
change its title and check its URL. Keep a copy outside the site, withdraw the
page and restore it from that copy. Record what you understood, where you got
stuck, what help you needed and, if you measure it, the actual elapsed time.
No completion time has been established for your installation.

A first experience with Pico is valuable. Record previous technical experience
too: a session by someone familiar with servers does not automatically equal
a nontechnical beginner trial. R11 and R16 stay open until the evidence for
each requirement is evaluated. A reported GKS installation does not by itself
close R16.


## Coolify

[Coolify 4.7.10 deployment, persistence, and recovery guide](https://github.com/komete4/Pico/blob/revival/docs/revival/COOLIFY.md)
