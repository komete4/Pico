---
Title: Your first page
Description: Create hello.md, publish a change, check its route and restore your copy without learning PHP or Composer.
Language: en
Translations:
    en: en/learn/first-page
    es: aprender/primera-pagina
---

# Your first page, from start to finish.

Do this exercise in an **installed laboratory copy**, after following the
[installation guide](%base_url%?en/install). Do not edit the ZIP or the original
repository: open the extracted directory that serves your website. If you use
hosting, edit a local copy and upload the file to the equivalent directory
through the transfer method you already have configured.

## 1. Find the directory

Look for `content/index.md`. That is the home page. Open it in a text editor,
read its first lines and save a copy outside the published directory. A word
processor that saves a Word document is unsuitable for this task: the file
must remain UTF-8 text with the `.md` extension.

## 2. Write `content/hello.md`

```markdown
---
Title: My first page
Description: A publishing experiment with Pico.
Language: en
---

# Hello from my directory.

I wrote this page in **Markdown**.

## What I want to try

- Change a sentence.
- Reload the page.
- Restore my copy.
```

The two `---` lines enclose the metadata block. `Title` is the title the theme
can use in navigation and the browser tab; `# Hello from my directory.` is the
visible heading inside the article. Keeping them similar helps the reader,
but they are different pieces of data. `Language: en` explicitly marks this
new example as English; unmarked owner content keeps the site's Spanish fallback.

Save the file. On Windows, check that its name is not `hello.md.txt`; turn on
filename extensions if your file explorer hides them.

## 3. Check the result

Open your site's root address, then add `?hello` when `rewrite_url` is `false`.
If you have configured and verified rewriting, the route is `/hello` relative
to that root. In an installation under `/pico/`, it would be `/pico/hello`,
not `/hello` from the domain root. See [routes and links](%base_url%?en/learn/files-and-routes)
if you are unsure.

The native theme automatically shows visible pages in its navigation. The Lab
theme groups documentation into sections; a new page can also be reached by
its direct link. Whether a file appears in a menu is a theme decision, not a
required step for Pico to publish it.

Now replace a sentence, save, upload the file again if necessary and reload.
There is no publish button: the next render reads the file available on the
server. If it does not change, first check that you are editing the right copy
and that a hosting cache is not intervening.

## 4. Undo and record

Restore the previous file and check the original sentence. To withdraw the
test page, move `hello.md` **outside `content` and outside the public directory**.
Its address should return the 404 page; removing it from the menu is not enough.

Record which steps you completed without help, which needed an explanation
and what error appeared. Your first technical installation is real usage
evidence, but does not by itself establish the experience of a person without
technical knowledge.

[Next: files and routes →](%base_url%?en/learn/files-and-routes)
