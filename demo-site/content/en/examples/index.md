---
Title: Editable examples
Nav: Examples
Description: Complete pages you can open, copy and adapt to practise with a real Pico installation.
Language: en
Translations:
  en: "en/examples/index"
  es: "ejemplos/index"
---

# Content you can open and change.

These pages are not screenshots or template fragments. They are Markdown files
served by Pico within this very website. Open their sources in
`content/en/examples/` to compare what we wrote with what you see on screen.
If you installed the Lab package, they are inside your own copy.

## Three ways to start

- [Project page](%base_url%?en/examples/project): a goal, a scope, next tasks
  and a custom value displayed inside the article.
- [Journal entry](%base_url%?en/examples/journal): an example date, a summary
  and an observation that can become a real note about your trial.
- [Resources page](%base_url%?en/examples/resources): a local image, internal
  links and a reusable publishing checklist.

They contain no forms, users, filters or automation. A list written in Markdown
is still a list; a project description is still a page. If you need shared
state, permissions or simultaneous editing, you must choose an additional tool
or integration.

## Copy without breaking the reference

1. Copy `content/en/examples/project.md` to `content/en/my-project.md`.
2. Change `Title`, `Description`, the main heading and the paragraphs.
3. Review links: a copy retains the original page's destinations. Also review
   `Language` and `Translations` rather than claiming the original page's pair.
4. Open `?en/my-project`, or `en/my-project` with verified rewriting, from the
   root of your installation.
5. Remove the trial by moving its file outside the published directory.

You can keep the structure and replace the content with a GKS guide, a service
description or a small technical journal. Before publishing real information,
remove private data and check that image licenses permit sharing. This site's
examples follow the repository's MIT license; retain the notices of any
components you redistribute.

[Review Markdown](%base_url%?en/learn/markdown) ·
[Review YAML](%base_url%?en/learn/yaml)
