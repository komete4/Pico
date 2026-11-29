# Pico independent revival — experimental installation candidate

An independent continuation of Pico. Original authorship and MIT licensing are
preserved in LICENSE.md. This is not an official Pico release or a stable release.

## Install

1. Use a host with PHP 8.3, 8.4 or 8.5, DOM and mbstring. Install the latest
   security patch of your chosen PHP branch. This archive already contains its
   dependencies; you do not need Composer or a build step on your host.
2. Extract the archive into a new directory. Set `base_url` in
   `config/config.yml` to your complete public URL, ending in `/`.
3. Configure Apache with AllowOverride All, mod_authz_core and mod_rewrite, or
   use the Nginx configuration in the source repository's deployment guide.
   Check private file protection before exposing the site. Keep PHP display_errors
   off and the code read-only for the webserver. No directory needs HTTP write access.
4. Open the site. Edit `content/index.md`, then copy `content/about.md` to
   `content/hello.md`, change its title/text, and visit `?hello`.

For a local preview only, run `php -S localhost:8080` in this directory and open
http://localhost:8080/. PHP's development server does not enforce .htaccess;
never expose this preview server to the network or use it for production.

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

Back up the entire site directory first, including config, content, assets,
custom themes and plugins. Extract a new candidate into a separate directory,
copy your files there and preview representative pages. Do not overwrite vendor
in a live site. Switch the web root only after checking links, 404 responses,
private-file denial and your plugins. Roll back by restoring the previous
directory/web root. Keep the archive and SHA256SUMS with your backup.

Support scope, source, deployment configurations and security reporting:
https://github.com/komete4/Pico/tree/revival (independent fork).
