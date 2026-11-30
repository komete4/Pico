---
Title: Learn Pico
Description: A path through files, Markdown, YAML, routes and dates to publish your first Pico website.
Language: en
Translations:
    en: en/learn/index
    es: aprender/index
---

# Learn by publishing.

Pico turns text files into web pages. You write the content; the PHP server
reads it and a theme decides how to present it. You do not need to learn PHP
to write a page. You do need to know where to save files and which parts of
the installation are public.

This course starts with a laboratory copy. If you do not have one yet, begin
with the [manual installation](%base_url%?en/install). Work in a new directory,
keep the original and check each change in your browser.

## An order you can follow

1. [Your first page](%base_url%?en/learn/first-page): create a file, change a
   sentence and remove it again.
2. [Files and routes](%base_url%?en/learn/files-and-routes): organize sections,
   link pages and distinguish a hidden page from private information.
3. [Markdown](%base_url%?en/learn/markdown): write headings, lists, links,
   images, tables and code examples.
4. [YAML](%base_url%?en/learn/yaml): understand the block that describes a page
   and learn to correct its common mistakes.
5. [Metadata and dates](%base_url%?en/learn/metadata-and-dates): choose the
   title, description, author and date that the theme receives.

Each lesson includes examples you can copy. The [editable examples](%base_url%?en/examples)
complete the course with a project page, a journal entry and a resources page.
They are real content on this website; you can open their `.md` files and see
how they are made.

## The three parts of a page

**The filename** determines its identifier and route. **The YAML block** holds
data such as the title and description. **The Markdown body** holds what the
reader sees inside the article. The theme combines those parts with the shared
navigation and layout.

Changing `Title` does not change the address. Renaming the file can. This
distinction helps prevent broken links when you start organizing a real site.

By the end, you should be able to explain which file you changed, which address
belongs to it and how to restore it. If you need help, note the exact step that
blocked you. That observation is more useful than saying the whole installation
was easy or difficult.
