---
Title: Publish
Description: Create a Markdown page, save it and check the result in Pico.
Language: en
Translations:
    en: en/publish
    es: publicar
---

# A page you can change.

There is no publish button. The file is the page.

## 1. Make a copy

Before editing, copy your site directory somewhere safe. Keep that copy outside
the published directory.

## 2. Create `hello.md`

In `content`, create a text file called `hello.md` and paste this:

```markdown
---
Title: My first page
Description: An experiment written in my own words.
Language: en
---

# Hello, world.

I just published a page with **Markdown**.
```

Save it as UTF-8. Check that it has not been named `hello.md.txt`.

## 3. Open your page

Refresh the website. **My first page** will appear in this theme's navigation.
From your installation's root, open `?hello` if `rewrite_url` is `false`.
With rewriting configured and checked, open `hello` relative to that root:
in a copy under `/pico/`, that would be `/pico/hello`. The configuration option
does not install the server rules by itself.

Change a sentence, save and reload the page. To undo the change, restore your
copy. To withdraw a page, move its file outside `content`.

## If you work with an agent

Ask it to write only the file you chose, preserve the metadata and show the
change before you accept it. Drafts and private notes must stay outside the
public directory.

Pico receives no keys and calls no model. The agent writes Markdown; Pico
takes care of displaying it.

The complete [first-page exercise](%base_url%?en/learn/first-page) includes
publishing, withdrawal, restoration and a record of what you observed. Continue
with [Markdown](%base_url%?en/learn/markdown), [YAML](%base_url%?en/learn/yaml)
or the [editable examples](%base_url%?en/examples).

The [technical publishing guide](https://github.com/komete4/Pico/blob/revival/docs/revival/PUBLISHING.md)
retains the path, metadata, preview and restore contract. Its trial with a person
without technical experience remains pending; no first-publication time has
been measured.

[Back to home](%base_url%) · [How we maintain this revival](%base_url%?en/project)
