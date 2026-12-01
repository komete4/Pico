---
Title: Maintain the site
Nav: Maintain
Description: Keep Pico small with backups, separate upgrades, troubleshooting and reviewed publishing.
Language: en
Translations:
  en: "en/maintain/index"
  es: "cuidar/index"
---

# Publish, with a way back.

Pico's simplicity helps you keep a website: you can save its files, read them
with another editor and restore them without exporting a database. You still
need a maintenance routine and someone who knows which directory is public.

- [Security and limits](%base_url%?en/maintain/security): what the server protects and whom the engine trusts.
- [Backups, migration and rollback](%base_url%?en/maintain/backups-and-migration): keep a version that works.
- [Troubleshooting](%base_url%?en/maintain/troubleshooting): investigate observable failures.
- [Publish with people and agents](%base_url%?en/maintain/publish-with-agents): review files without adding AI to the core.

For your first trial, change a sentence, create a page, check the result and
restore the backup. That exercise also teaches you how to recover from an
incorrect edit. Updating PHP, the engine or a plugin deserves a separate test;
combining all those changes makes a failure harder to trace.

A beginner observation remains pending until it happens and is recorded. The
site has been observed accessible at `https://pico.gks.es/`, but that observation
does not identify the deployed commit, package hash or PHP version. This manual
and its automated checks do not, on their own, complete R16.
