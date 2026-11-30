---
Title: Understanding YAML
Description: Learn the YAML syntax Pico uses, its data types and common front matter mistakes.
Language: en
Translations:
    en: en/learn/yaml
    es: aprender/yaml
---

# It is called YAML.

YAML is a readable data format. Its name is written **YAML**, not YALM. In Pico
it appears in two places: configuration files and the metadata block at the
start of each page. It looks like a list of properties, but indentation, types
and quotation marks have meaning.

## A page's opening block

```markdown
---
Title: My Pico guide
Description: Learning to publish text files.
Language: en
Hidden: false
---

# The article starts here.
```

The first line of the file must open the block with `---`; another matching
line closes it. Do not put a paragraph before it. This block is called *front
matter*: it does not appear as article text. In contrast, `config/config.yml`
contains YAML without those delimiters and has no Markdown body.

Each property uses `key: value`. Leave a space after the colon. Known keys
include `Title`, `Description` and `Hidden`, spelled that way. Pico makes them
available to the theme as `meta.title`, `meta.description` and `meta.hidden`.
Custom keys retain their names and only have an effect if a template or
extension uses them.

## Text and quotes

```yaml
Title: 'Pico: a website in files'
Description: "A short guide for my first installation."
Author: 'Site editorial team'
```

Simple text can be unquoted. Use quotes when it contains an ambiguous sequence,
such as a colon followed by a space, or when you want to keep it clearly as
text. Inside single quotes, write a single quote twice: `'The editor''s guide'`.
Double quotes interpret escapes such as `\n`; do not choose them out of habit
for paths containing backslashes. Comments begin with `#` outside a string.

## Booleans, numbers and empty values

```yaml
Hidden: false
Time: 0
Description: 'A test of timestamp zero.'
```

`true` and `false` are booleans. `'false'` is a string and may be treated as true
when code checks whether it is empty: it does not disable `Hidden`. `0` is an
integer; `'0'` is text. This matters for `Time`, which requires an integer.
`null` and `~` represent an absent value; they are not the written word `'null'`.
Read about [dates](%base_url%?en/learn/metadata-and-dates) before combining types.

## Lists and nested data

```yaml
Project:
    name: My laboratory
    tasks:
        - Create a page
        - Restore a copy
    public: false
```

The indentation means that `name`, `tasks` and `public` belong to `Project`.
Hyphens form a list. Use **spaces, never tabs**, and keep sibling properties
at the same level. This is valid YAML, but `Project` is custom data: Pico does
not create tasks, permissions or sections when it sees it. A template could
read `meta.Project.name`. Do not confuse `public: false` with access protection.

## How to correct a mistake

Start with the last change and check delimiters, indentation, quotes and
duplicate keys. An unquoted description containing `: ` or a tab can break the
block. Keep one definition of each key. Do not paste the three preceding examples
together with repeated properties; choose the values you need.

The Symfony YAML parser interprets some unquoted ISO dates as timestamps. Quote
an editorial date if you want PHP to read it as text. Syntactically valid YAML
can still have the wrong type for Pico. If a page fails, review the complete
message in your local copy and consult [troubleshooting](%base_url%?en/maintain/troubleshooting).
Do not enable public debugging to show the error to someone else.

[Next: metadata and dates →](%base_url%?en/learn/metadata-and-dates)
