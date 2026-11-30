---
Title: Metadata and dates
Description: 'Use Pico front matter keys and migrate dates to explicit PHP formats with php:.'
Language: en
Translations:
    en: en/learn/metadata-and-dates
    es: aprender/metadatos-y-fechas
---

# The data that accompanies your text.

An article has words and information about them: its title, description, author
or date. Pico reads that data from the opening YAML block. The number of keys
you can write is not the number of product features: the core interprets some
and the theme decides what to display.

## Recognized keys

| Key in the file | Twig variable | Purpose |
| --- | --- | --- |
| `Title` | `meta.title` | Title; Lab uses it in the tab and navigation. |
| `Description` | `meta.description` | Summary; Lab puts it in the description tag. |
| `Author` | `meta.author` | Author; Lab shows it beside a date when present. |
| `Date` | `meta.date` | Date text or integer; supplies the instant and formatted date. |
| `Time` | `meta.time` | Integer Unix timestamp, in seconds. |
| `Formatted Date` | `meta.date_formatted` | Date text that can replace automatic formatting. |
| `Robots` | `meta.robots` | Directive that Lab includes in a `meta` tag. |
| `Template` | `meta.template` | Selects a theme template without the `.twig` extension. |
| `Hidden` | `meta.hidden` | A navigation-hiding hint; it is not authentication. |

Do not invent a `Template`: it must exist in the theme. `Robots: noindex` asks
search engines that respect it not to index the page; it does not make the page
private either. Other fields, such as `Category`, are retained as
`meta.Category`, but do not automatically generate tags, category archives or
filters.

## A clear editorial date

```markdown
---
Title: My first entry
Description: An example for practicing dates.
Language: en
Author: Site editorial team
Date: '2026-11-30 10:00:00 Europe/Madrid'
Formatted Date: '30 November 2026'
---

# An example entry.
```

This is an example date, not the record of a real publication or test.
`Formatted Date` chooses the visible words. The instant still comes from
`Date`; the theme can use it in the `datetime` attribute and for sorting.
Writing only a pretty date does not replace checking that instant.

## The revival's automatic format

A simple configuration in `config/config.yml` is:

```yaml
timezone: Europe/Madrid
date_format: 'php:d/m/Y'
```

With that format, the example day appears as `30/11/2026` if there is no nonempty
`Formatted Date`. The **`php:` prefix is required** in this recovery line; it
selects PHP's native DateTime format. `d` is the day, `m` the month, `Y` the year,
and `H:i` the hour and minutes. PHP's textual month and day names are English:
setting `locale` does not translate them in this formatter.

If you are coming from a version that used `strftime`, explicitly change
`'%d/%m/%Y'` to `'php:d/m/Y'`. Do not copy letters from one system into the
other: some formats have no exact equivalent. To retain wording in another
language, use `Formatted Date` per page or an optional localization implementation
that you have tested.

## Types, timezones and errors

`Time: 0` is Unix timestamp zero, not an absent date. `Time: '0'` is text and
is rejected. An integer `Date` takes precedence over `Time`; with textual
`Date`, an explicit `Time` is used for formatting. Avoid combining them unless
you need to control that distinction. A date with a timezone identifies an
instant; automatic output uses the effective PHP timezone, including `timezone`
when Pico loads its configuration.

PHP accepts dates quite flexibly. A string being interpreted does not strictly
validate the calendar date you wrote. Check the visible result. An old format
or invalid date in another page can also cause a failure while building
navigation, even when you are not visiting that article.

The [technical date guide](https://github.com/komete4/Pico/blob/revival/docs/revival/DATES.md)
contains the full conversions, precedence rules and limits. When migrating,
test all dated pages, not only the home page.

[Practice with a journal entry →](%base_url%?en/examples/journal)
