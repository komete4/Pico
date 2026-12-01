---
Title: Project page
Description: An editable page documenting the goal and next steps of a small reference website.
Status: Editable example
Language: en
Translations:
  en: "en/examples/project"
  es: "ejemplos/proyecto"
---

# A reference site made of files.

**Status:** %meta.Status%

This page is a content example, not the official status of Pico or GKS. You can
reuse its structure to describe a small project without installing a management
tool. Keep one source of truth for real work: if a roadmap already exists, link
to it rather than copying its statuses into several pages.

## Goal

Collect instructions that another person can follow to install, edit and
maintain a simple website. Every explanation should lead to a verifiable
action: find the file, make a change and check its result in the browser.

## What a first version would contain

- A home page explaining whom the site serves.
- An installation guide suited to the chosen hosting.
- A test page with links and a local image.
- An explanation of backups and rollback.
- A note about limits and a real route for reporting problems.

## Next actions

1. Choose a separate laboratory directory and address.
2. Prepare the installation from a ZIP whose hash has been checked.
3. Write a page in your own words and observe what is confusing.
4. Restore a backup and record the result without marking human-dependent
   tests as completed in advance.

## How this page works

The file is `content/en/examples/project.md`. Its YAML block adds a custom key:

```yaml
Title: Project page
Description: A short, editable description.
Status: Editable example
```

`Status` does not activate a workflow. In the body we wrote
<code>**Status:** &#37;meta.Status&#37;</code>. Pico replaces that scalar marker
before converting Markdown to HTML; that is why the value appears at the
beginning. Custom key names retain their capitalization.

Change the value to `First local trial`, save and reload. The text should
change without touching Twig. Use these markers for content you control and
review; they are not a boundary for data from unknown authors. A Twig template
can read nested structures or custom lists, but this text substitution inserts
only top-level scalar or null values.

[See an entry with a date →](%base_url%?en/examples/journal)
