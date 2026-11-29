---
Title: Markdown
Description: A small set of Markdown examples for people and AI agents publishing with Pico.
---

# A little Markdown goes a long way.

Start with words. Add just enough formatting to make them easy to read.

## Titles and paragraphs

Use one `# Heading` for the page title, then `## Heading` for sections.
Leave a blank line between paragraphs.

```markdown
# A day by the sea

We left before sunrise. The coast was quiet.

## Things I noticed

A new paragraph starts after a blank line.
```

## Links, emphasis and lists

```markdown
Some **bold words**, a little *emphasis*, and [a link](https://example.com).

- One good idea
- Another good idea

[Another page on this site](%base_url%?hello)
```

Use a full `https://` address for external links. For site links, use
<code>&#37;base_url&#37;?</code> followed by the page's filename without `.md`. Pico keeps those
links working when URL rewriting is enabled.

## Pictures and page details

Put a public image in `assets`, then write
<code>![A useful description](&#37;assets_url&#37;/photo.jpg)</code>. Describe what the image conveys.

Optional details belong between the opening `---` lines:

```yaml
---
Title: A day by the sea
Description: Notes from a quiet morning on the coast.
Author: Your name
Date: 2026-11-29
---
```

## Writing with an agent

Give an agent the same files you would edit yourself. Ask it to preserve the
opening metadata, change only the pages you name, and show you the result before
you replace the original. Keep private notes outside the published folder.

You do not need to connect an AI account to Pico. The agent helps write your
files; Pico publishes them.

[Publish your first page →](%base_url%?about)
