# Publishing with files

The same Markdown/YAML files are the interface for a person, editor or AI agent.
Pico does not call an AI service and has no HTTP writing API. This contract
describes the prepared native package; a custom theme/plugin can change its output.

## A page

Create `content/hello.md` as UTF-8 plain text. Start with a metadata block on the
first line, then a blank line and Markdown:

```markdown
---
Title: Hello
Description: A short description of this page.
---

# Hello, world.

This is my page. **These words are mine.**
```

Save, refresh the site and open `?hello`. The default theme adds visible pages
to navigation. Edit the file to update it; remove/move it out of `content` to
unpublish. There is no mandatory database, account, build or cache-clearing step.

The actual [hello example](../../examples/publishing/hello.md) and
[nested dated example](../../examples/publishing/notes/a-small-day.md) are copied
and rendered by acceptance tests. The welcome page contains a shorter first-page
walkthrough. Neither automated execution nor an agent following it is a real
beginner user study; the human time-to-first-page trial remains open.

## Paths and metadata

- `content/index.md` is home. `content/notes/a-small-day.md` is `?notes/a-small-day`.
- Use simple lowercase filenames with hyphens. Keep `.md` rather than `.md.txt`.
- A folder's `index.md` represents that folder and wins over a conflicting leaf.
- `Title` names the navigation link; `Description` becomes the native theme's
  description metadata. Quote YAML text containing a colon followed by a space.
- `Date: 2026-11-29` works without locale configuration. For custom formatting,
  see [DATES.md](DATES.md). `Formatted Date` overrides automatic formatting.
- Use `%base_url%?hello` for a portable site link and
  `![Useful description](%assets_url%/photo.jpg)` for a public image in `assets`.
- Underscore paths are hidden from routing/navigation, but remain trusted
  application input. Keep private drafts/secrets outside the whole public tree.
  Symlinks can intentionally refer outside `content`; never link private folders.

Raw HTML is allowed for trusted authors. It is not sanitized input for anonymous
contributors. Themes and PHP plugins are trusted code, not ordinary articles.

## A bounded agent request

> Write a Pico page about [topic] in `content/my-story.md` only. Use UTF-8,
> a YAML block with Title and Description, one main heading and portable Pico
> links. Preserve any existing metadata and the requested filename. Do not
> modify config, templates, PHP, vendor or other pages. Keep private research
> outside the published directory. Show the diff and preview the resulting page
> before replacing the original. Do not push, deploy or publish externally.

Adjust those permissions to the actual job. An agent can write a draft in a
separate directory and a human can copy the approved file into `content`.
There is no special agent markup or vendor account needed by the engine.

## Check, preview and restore

1. Copy the original file or whole site folder before editing. Git is optional;
   with Git, inspect `git diff -- content/` before accepting a change.
2. Save the example or edit as UTF-8. Check the filename and matching `---` lines.
3. Open the page in the local preview and follow its links; check heading,
   navigation, accents and images. A missing page returns HTTP 404.
4. Restore the copied file to undo a content edit. For engine/dependency upgrades,
   use a separate directory and the [tested upgrade/rollback procedure](MIGRATION.md).

From the repository, after a build:

```sh
php -S 127.0.0.1:8080 -t dist/pico scripts/preview.php
```

Set `base_url` to `http://127.0.0.1:8080/` in that preview copy. The helper
only accepts loopback clients, denies private paths and serves the same Pico
entry point. Stop it with Ctrl+C in the terminal that started it. It is optional
development tooling, not a production server or part of Pico's runtime API.

## Native theme acceptance

The native theme uses system fonts, one local stylesheet and no JavaScript.
Color preference follows the operating system; it adds no setting, storage or
network call. Navigation has a named landmark, an explicit current-page link,
visible keyboard focus and a skip link that moves focus to the main content.

Manual Chrome checks on WIN11-WORK covered desktop, 360px and 320px viewports,
the actual Publish/Markdown links and keyboard skip navigation. No horizontal
document overflow or external visual resource was observed. The CSS viewport
was restored afterward. This was an agent review, not a beginner user trial.

`tests/browser/` contains pinned development-only Playwright/axe checks for
home, Publish, Markdown and 404 across light/dark and five viewport profiles.
The 640px and 320px reflow profiles model the CSS space available at 200%/400%
zoom on a 1280px viewport; they do not claim actual browser zoom or text-only
resizing. The tests check A/AA rules, contrast, landmarks, focus, overflow,
absence of external resources/product JavaScript, and navigation with JavaScript
disabled. CI preserves per-case screenshots and JSON, including incomplete
accessibility checks for human review. Automated results do not certify every
possible authored page or replace assistive-technology/user testing.

The first automated pass caught a redundant brand label that did not match its
visible name and nonfocusable horizontal code scroll regions. The label was
removed and code now wraps without changing its copyable text. Those fixes
retain the same acceptance rules; no accessibility rule was disabled.

The corrected [CI run](https://github.com/komete4/Pico/actions/runs/46318196056)
passed all 40 scenarios plus JavaScript-disabled navigation. No axe violation
or incomplete check remains in these starter-page cases; text contrast samples
have a minimum 5.865:1 ratio. The [compact JSON](metrics/mission002/theme-summary.json)
retains tool versions and scenario results; full screenshots/axe output are in
the workflow's `native-theme-evidence` artifact. Production dependencies remain
unchanged; Playwright and axe are confined to test tooling.
