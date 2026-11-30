---
Title: Publish with people and agents
Description: A Markdown review workflow for people and external agents, with optional Git and no AI services inside Pico.
Language: en
Translations:
  en: "en/maintain/publish-with-agents"
  es: "cuidar/publicar-con-agentes"
---

# The file is the deliverable.

A person, a visual editor or an external agent can produce the same Markdown.
Pico does not call a model, receive an AI key or know who wrote the article.
The result becomes public when the approved file enters the `content/`
directory that the server reads.

The writing tool and the engine have different jobs. You can use an agent to
propose a guide and continue publishing manually over SFTP. You can also write
without agents and version files with Git. Neither choice requires adding a
service to the CMS.

## A small cycle

1. Define the topic, audience, destination file and verifiable sources.
2. Write in a working directory outside the published installation.
3. Review facts, tone, licensing and any data that must not become public.
4. Check YAML, links, images, headings and the resulting HTML in a copy.
5. Save the original and copy only accepted files to the site.
6. Open the real URL and restore the backup if something fails.

Do not treat a `_drafts` directory inside `content` as secret storage. An article
can include HTML; review its tags and link destinations as well as what looks
like text in an editor.

## A bounded request

You can adapt and copy this task:

> Write a Pico page about maintaining a small website. Deliver only
> `content/basic-maintenance.md` as UTF-8, with Title, Description and a main
> heading. Use verifiable examples and portable Pico links. Preserve existing
> metadata when editing a file. Include no private data. Work in a copy and
> show the change and its preview before replacing the original. Do not change
> configuration, theme, PHP or dependencies. Do not send, deploy or publish
> anything outside that copy.

Adjust the scope when you do need images or other files. Human review can
reject a technically correct sentence that does not suit the audience, as
well as finding errors. Sources proposed by AI need the same verification as
those in any other draft.

## Git is optional

For a first exercise, an identifiable copy of the file is enough. Git adds
history, comparison and a way to review changes before integrating them; it
is neither a hosting requirement nor a publishing button in the core.

In a local copy already managed with Git, this command reviews content:

```sh
git diff -- content/ assets/
```

A commit saves a version in your repository; a push sends it to the remote.
Neither implies deployment by itself: that depends on separately configured
automation. Do not copy `.git/`, keys or internal files into the public
directory. If you automate publishing, define exactly which paths the process
may change and how to return to the previous state.

## Publish several changes

When a page and its image change together, prepare both before putting them
on the website. For a larger set, use an accepted release directory and a
controlled web-root switch; the [backup and migration workflow](%base_url%?en/maintain/backups-and-migration)
explains its limits. Pico does not resolve multi-editor conflicts or provide
editorial locking, accounts, approval or scheduled publishing.

During the manual trial, record what you edited, which tool you used and what
help you needed. Knowing systems does not mean you have used Pico before;
nor does it automatically make that session a test with someone without
technical experience. Specific observations improve the manual without
claiming results that do not yet exist.
