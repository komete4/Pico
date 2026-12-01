---
Title: Files and routes
Description: Map folders to URLs, organize index.md, links and assets, and distinguish hidden navigation from privacy.
Language: en
Translations:
    en: en/learn/files-and-routes
    es: aprender/archivos-y-rutas
---

# A directory is also a website structure.

Pico looks for files with the configured extension, `.md` by default, inside
`content`. A page's identifier is its relative path without that extension.
Use simple lowercase names separated by hyphens: they make addresses easier
to type and help move the site between case-sensitive and case-insensitive
systems.

## From file to address

| File | Identifier | Rewritten route | Without rewriting |
| --- | --- | --- | --- |
| `content/index.md` | `index` | Site root | Site root |
| `content/contact.md` | `contact` | `contact` | `?contact` |
| `content/guides/index.md` | `guides/index` | `guides` | `?guides` |
| `content/guides/edit.md` | `guides/edit` | `guides/edit` | `?guides/edit` |

These routes are relative to `base_url`. Pico can also encode a slash in a
query link, such as `?guides%2Fedit`; it represents the same identifier.
`index.md` supplies its directory's home page. Avoid creating both `guides.md`
and `guides/index.md`: they compete for the same address, and the directory
index takes priority during normal discovery.

You do not need every intermediate index to serve a nested page, but creating
them is useful if you want readers to find an introduction when visiting a
section.

## Links that survive a move

For an internal link, write Pico's placeholder followed by `?` and the page
identifier. For example, this is the code for a link to the YAML lesson:

<pre><code>[Learn YAML](&#37;base_url&#37;?en/learn/yaml)</code></pre>

Pico converts that pattern according to the rewriting configuration. The real
result is [Learn YAML](%base_url%?en/learn/yaml). Avoid hardcoding the domain or
an address on your own computer in each article. A link starting with `/`
refers to the domain root and can bypass an installation's subdirectory.

Markdown Extra supports explicit heading identifiers. Write
`## My section {#my-section}` and link to `#my-section`. Pico does not
automatically add an identifier to each heading as GitHub does: if you need
a stable destination, write it explicitly and check it.

## Images and downloads

Store public assets in `assets`, not among PHP code or beside secrets. The
[resources example](%base_url%?en/examples/resources) shows a local image and
a download link. A published asset must be safe to share: anyone who knows its
URL can request it. Renaming it requires updating links.

## Hidden does not mean private

`Hidden: true` asks a theme that respects `page.hidden` to omit a page from
navigation. **Its URL still works.** A filename or directory segment beginning
with `_` also marks a page as hidden, and Pico's normal router prevents serving
it as a page. Neither convention replaces server protection against downloading
the Markdown file directly. Do not keep passwords, personal information or
private drafts inside the published tree.

## When a page does not exist

`content/404.md` supplies the general error message. A subdirectory can contain
its own `404.md` to customize that section's failures. Pico omits these files
from the page list, and a request for a missing route returns HTTP status 404.
Typing `/404` does not turn the error file into a normal article. Try an invented
address and check the status as well as the visible text.

[Next: writing with Markdown →](%base_url%?en/learn/markdown)
