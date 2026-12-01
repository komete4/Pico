---
Title: Security and limits
Description: Protect a flat Pico installation, separate private drafts and understand trust in authors, themes and plugins.
Language: en
Translations:
  en: "en/maintain/security"
  es: "cuidar/seguridad"
---

# The server publishes too.

Pico has a flat installation: `index.php` shares its directory with `config`,
`content`, `lib` and `vendor`. Only some assets should be public. A working home
page does not prove that the server denies downloads of private files. Check
both before making a copy accessible.

## What hosting must prevent

In the minimal profile, `index.php` is the only PHP entry point executable over
HTTP. Visitors can request rendered pages and public assets such as CSS and
images. They must not download YAML, Markdown sources, dependencies, templates,
hidden files or backups, or execute other PHP files directly.

Apache needs the supplied `.htaccess`, effective permission for its directives
and the required modules. Nginx ignores `.htaccess` and needs its own
configuration. Use the exact profiles and their limits in the
[deployment guide](https://github.com/komete4/Pico/blob/revival/docs/revival/DEPLOYMENT.md).
A subdirectory installation, hosting panel or IIS needs acceptance in that
environment; tests at a domain root do not replace it.

From outside the server, check at least:

```text
/config/config.yml
/content/index.md
/vendor/autoload.php
/themes/lab/index.twig
```

They must return 403/404 without source content or internal diagnostics. Also
check a valid page and a nonexistent one. Do not publish a `phpinfo()` page
for troubleshooting: use the hosting panel or administrator's information.
PHP must log errors outside the public directory, with `display_errors` off
and `debug: false` in Pico and Twig.

## Hidden does not mean private

`Hidden: true` lets a theme omit a page from the menu; a normal file's URL
remains accessible. A name starting with `_` hides its route in Pico, but does
not create a vault: the file remains input to the engine and can be exposed
by an incorrect server rule, a template or a plugin. `Robots: noindex` is not
access control either.

Keep passwords, private research, backups and sensitive drafts outside the
entire published installation. Do not create symlinks from `content` to private
directories; Pico preserves legitimate file aliases rather than turning them
into a security boundary.

## Whom Pico trusts

Markdown accepts the author's HTML. Twig receives site configuration and data;
PHP can execute plugins. The product is intended for content and code from
trusted people, rather than receiving anonymous articles directly.
`content_config.escape: true` is not a complete safe mode for that purpose.
Review contributions before copying them into the site.

The web process needs to read files; it does not need to write content, code
or `vendor`. Publish through the owner's account. If you enable Twig caching,
provide a private writable cache directory rather than making the entire site
writable. Use HTTPS and hosting access controls for a test area that must
remain restricted.

## Updates and communication

Use current PHP security patches within the tested 8.3–8.5 matrix. Review
dependencies and extensions with a test and a backup before changing them.
A ZIP with correct hashes identifies its bytes; it does not certify security
or replace a trusted source.

The fork's bug/testing forms and private channel were verified in M005. That
intake does not imply an audit of every site or an already applied branch
protection. For vulnerabilities, first consult the
[revival security policy](https://github.com/komete4/Pico/blob/revival/SECURITY.md)
and the fork's private reporting route. Do not send secrets in a reproduction
or publish sensitive details in a PR. The original authors are not the support
team for this independent revival.
