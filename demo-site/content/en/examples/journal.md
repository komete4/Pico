---
Title: Journal entry
Description: An editable entry for practising dates and recording the experience of a manual installation.
Author: Example page
Date: '2026-11-30 10:00:00 Europe/Madrid'
Formatted Date: '30 November 2026 · teaching date'
Language: en
Translations:
  en: "en/examples/journal"
  es: "ejemplos/diario"
---

# My first installation, still to be written.

The date accompanying this page is **a teaching value**, not the time of an
installation, a publication or a completed human test. This entry prepares a
structure for recording your own session. Change the date, author and text
when you have facts to describe.

## What I wanted to check

Install a prepared package in a separate directory, understand which file
corresponds to each page and publish a change without learning to program the
engine. Hosting must be configured before measuring the task of writing a
page: resolving PHP or server rules is a different job.

## What to record during the session

- The exact package name and its SHA-256 checksum.
- The configuration used, with private data removed.
- The first file you found and the one you eventually modified.
- The step that caused doubt, any error message and the help you needed.
- Whether the link, image, 404 page and restoration worked.

Record timings only if you measured them. Explain your technical experience:
someone who can configure hosting and Git can try Pico for the first time, but
that session does not automatically represent someone who has never managed a
website. Both experiences are useful when described accurately.

## What this page's date teaches

Open `content/en/examples/journal.md`. `Date` contains a textual date with a
timezone. `Formatted Date` chooses the visible words, while `meta.time`
preserves the instant that a theme can use for its `datetime` attribute.

To test automatic formatting, make a copy, remove the `Formatted Date` line
and reload. With `date_format: 'php:d/m/Y'`, the expected output is numeric day,
month and year. Then restore the copy. Changing `locale` does not automatically
translate the DateTime formatter's month names.

When you have a real experience to describe, replace these sections with what
happened. If you have not finished, write “pending” and keep your questions.
An honest note improves the manual; a checklist completed in advance does not.

[Understand metadata and dates](%base_url%?en/learn/metadata-and-dates) ·
[Open the resources page](%base_url%?en/examples/resources)
