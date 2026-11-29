---
Title: Publish
Description: Publish your first Pico page in three small steps.
---

# Your first page, in three steps.

You need a text editor and the `content` folder. Nothing else to sign into.

## 1. Create a file

In `content`, create a plain text file named `hello.md`. Make sure the extension
is `.md`, not `.md.txt`.

## 2. Write a few words

Copy this example into your file. The first three lines give the page its title;
the rest is your content.

```markdown
---
Title: Hello
---

# Hello, world.

This is my first page. **And it is already mine.**
```

Save the file as UTF-8.

## 3. Open your page

Refresh this site. **Hello** now appears in the navigation. You can also open
`?hello` after your site's address.

Change a sentence, save, refresh. There is no publish button or build to run.

---

## A few useful habits

- **Back up first.** Copy the whole site folder before a large change.
- **Keep filenames simple.** Use lowercase words and hyphens: `my-story.md`.
- **Keep drafts elsewhere.** Anything placed in `content` is for publication.
  An underscore hides a page from navigation; it is not a place for secrets.
- **Make it your site.** Change `site_title` in `config/config.yml`.

[See the Markdown examples →](%base_url%?markdown)
