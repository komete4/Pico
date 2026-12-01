# Start with Pico

An independent continuation of Pico. Original authorship and MIT licensing are
preserved in LICENSE.md. This is not an official Pico release or a stable release.

Choose a prepared package from the repository's
[release assets, when available](https://github.com/komete4/Pico/releases), or
an identified successful [candidate build](https://github.com/komete4/Pico/actions/workflows/revival-ci.yml).
Check its own `build-manifest.json` source commit and `SHA256SUMS`; GitHub's
Code → Download ZIP contains source, not the prepared runtime. The
[current evidence and support limits](https://github.com/komete4/Pico/blob/revival/docs/revival/STATUS.md)
identify the tested scope of each candidate. A beta is experimental and needs
evaluation on your hosting and content before use.

## Install on a prepared PHP host

You need PHP 8.3, 8.4 or 8.5 with DOM and native mbstring. Use current PHP security
patches. The prepared archive includes all libraries: no Composer, database,
account or build step is needed on your host.

1. **Unzip.** Extract the `pico` folder into a new site directory.
2. **Set the address.** In `config/config.yml`, replace `base_url` with the
   complete public address, ending in `/`, for example `https://example.com/`.
   You can also change `site_title` from `Pico` to your site's name.
3. **Protect and open.** Keep the new site restricted while configuring and
   testing the webserver. Confirm the checks below before allowing public
   access. Then open the welcome page, edit `content/index.md`, save and refresh.

### Before making the site public

For Apache, retain `.htaccess` and enable AllowOverride All, mod_authz_core
and mod_rewrite. For Nginx, use the fork's
[tested deployment configuration](https://github.com/komete4/Pico/blob/revival/docs/revival/DEPLOYMENT.md).
Ask your hosting provider if these are not already configured. From an allowed
test client, verify that the home page renders but `/config/config.yml`,
`/content/index.md` and `/vendor/autoload.php` return 403/404 without their
contents. Also check the rest of the tested private-path protection profile;
these three requests alone do not validate a deployment. Keep PHP display_errors
off and the code read-only for the webserver. No folder needs HTTP write access.
Do not make the site public until protection is confirmed.

For a loopback-only preview from the source repository, run
`php -S 127.0.0.1:8080 -t dist/pico scripts/preview.php` and open
http://127.0.0.1:8080/. Set this address as `base_url` in the preview copy.
The optional router denies private files. PHP's development server is for
local evaluation only; use the tested Apache/Nginx setup for hosting.

## Publish your first page

Create `content/hello.md` in a plain text editor, paste this and save as UTF-8:

```markdown
---
Title: Hello
---

# Hello, world.

This is my first page.
```

Refresh the site. **Hello** appears in navigation; `?hello` opens the page.
No publish button or cache-clearing step is needed. If the page is missing,
check that the filename ends in `.md`, not `.md.txt`, and the `---` lines match.

## Your files

`content/*.md` holds your public pages; a leading YAML block supplies Title and
Description. `config/config.yml` configures the site. `themes/default/` is a
small API 4 Twig theme with no JavaScript, font downloads or external services.
Add public images to `assets/`. Underscore-prefixed pages are hidden from routing
and navigation; they are not a private vault. Keep secrets and private drafts
outside the site directory. Content authors, templates and PHP plugins must be
trusted. Raw HTML in Markdown is supported.

The prepared archive does not include the historical theme, PicoDeprecated or
the Composer installer. Old API 3 themes/plugins need a separate compatibility
profile; do not copy them into this install without testing. The engine API
remains 4. Parsedown 1.8/Extra 0.9 fixes PHP 8 deprecations and parsing issues;
some ambiguous lists, blockquotes and HTML render differently from the old pair.

## Upgrade, backup and rollback

The date-format setting now uses PHP DateTime syntax with a `php:` prefix.
For example, change `%Y-%m-%d` to `php:Y-m-d`; the default output stays the same.
Localized POSIX/strftime formats need an explicit translation or `Formatted Date`
metadata. See the [date migration table](https://github.com/komete4/Pico/blob/revival/docs/revival/DATES.md).

Back up the entire site directory first, including config, content, assets,
custom themes and plugins. Extract a new candidate into a separate directory,
copy your files there and preview representative pages. Do not overwrite vendor
in a live site. Switch the web root only after checking links, 404 responses,
private-file denial and your plugins. Roll back by restoring the previous
directory/web root. Keep the archive and SHA256SUMS with your backup.

For [documentation](https://github.com/komete4/Pico/blob/revival/docs/revival/README.md),
[contribution/reporting guidance](https://github.com/komete4/Pico/blob/revival/CONTRIBUTING.md)
and [private security reporting](https://github.com/komete4/Pico/blob/revival/SECURITY.md),
use the independent fork's `revival` branch. It is now the default, and
[Issues](https://github.com/komete4/Pico/issues) are enabled (read back 2026-11-30).
Use the private security route for suspected vulnerabilities. No response time
is promised.
