---
Title: Resources page
Description: A local-image example, a link to its file and a reusable checklist for reviewing a Pico publication.
Language: en
Translations:
  en: "en/examples/resources"
  es: "ejemplos/recursos"
---

# What you need, inside your copy.

A small website can keep images and documents beside the content explaining
them. This page uses a local asset: it does not fetch an image from a provider
or depend on an account to display it.

## An image you can locate

![A text file turned into a web page](%assets_url%/manual/file.svg)

The image is in `assets/manual/file.svg`. Its alternative text describes what
it represents. To view it as a file, [open the local SVG](%assets_url%/manual/file.svg)
and save it from the browser if you want to inspect it. It is a public manual
asset, not a place to store private documents.

This is the Markdown that inserts it:

<pre><code>![A text file turned into a web page](&#37;assets_url&#37;/manual/file.svg)</code></pre>

The marker avoids hard-coding a domain. If you move the site to another address
and configure `base_url` and, when needed, `assets_url` correctly, you do not
need to edit an absolute URL on every page. Preserve paths when copying
content. Renaming only an image breaks its previous link.

## A checklist before publishing

1. Reread `Title`, `Description` and the main heading.
2. Follow every internal link and check its fragment.
3. Verify that images exist and their alternative text adds meaning.
4. Check the site in a narrow window and with a keyboard.
5. Open a nonexistent address and check that it returns HTTP 404.
6. Confirm that private files cannot be downloaded directly.
7. Keep a backup and know how to restore it.

The list is a working aid. It does not say you have passed these checks.
Record your observations and remaining steps separately.

## Resources already in this manual

- [First page](%base_url%?en/learn/first-page), to practise the editing cycle.
- [Markdown](%base_url%?en/learn/markdown), to structure text.
- [YAML](%base_url%?en/learn/yaml), to understand metadata.
- [Files and routes](%base_url%?en/learn/files-and-routes), to organize without breaking links.
- [Dates](%base_url%?en/learn/metadata-and-dates), to choose explicit output.

Use the same idea for a PDF download, photograph or other file: a public file
inside `assets` and a descriptive link. Review size, licensing and personal
data before uploading. Pico does not convert documents, optimize images or
check usage rights for you.
