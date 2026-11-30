---
Title: Performance and size
Description: What the minimal package contains, how to interpret its measurements and the limits of comparisons with other CMSs.
Language: en
Translations:
  en: "en/reference/performance"
  es: "referencia/rendimiento"
---

# Measure something specific.

Pico publishes without a database, but runs PHP, discovers files, parses
metadata and generates HTML. A small installation does not guarantee a
particular response time on every host. Page count, disks, PHP, templates and
extensions matter as well as ZIP size.

## What was counted

The historical M003 evidence compares the clean native package `0393634` with
M002 `b920cec` using the same Windows environment. That M003 native package
had seven libraries, 379 files and **1,640,706 extracted bytes**; its ZIP was
520,237 bytes. This is a fixed composition, not a measurement of the expanded
handbook or a promise for every future candidate. Each new build's manifest
and hashes identify its actual bytes.

The [preserved comparison](https://github.com/komete4/Pico/blob/revival/docs/revival/metrics/mission003/distribution-comparison.json)
records an increase of 155 extracted bytes over M002 and nine preserved notices
or licenses. The demo containing this handbook adds its own articles, theme
and assets in a separate package. Its size must not be attributed to the
minimal engine or hidden when evaluating the complete site.

A container also includes PHP, a web server and a base operating system. Its
size cannot be directly compared with the application's ZIP, just as a RAM
snapshot after one request is not peak memory under load.

## The measured improvement

M002 found a cost in Twig sorting with many repeated values. On WIN11-WORK,
PHP 8.4.28, using a fixed 5,000-page fixture with tied authors, median complete
rendering fell from approximately 1,095 to 576 ms. HTML and ordering hashes
remained unchanged; that render's allocator peak stayed at 22 MiB.

The [profile and its conditions](https://github.com/komete4/Pico/blob/revival/docs/revival/STABILIZATION.md)
include fresh and warm executions, caches and samples. The simple theme did
not show an equivalent general improvement: page discovery dominated at those
sizes. This result justifies that correction, not a claim that every website
becomes twice as fast.

## Maintain a small website

Start by compressing and sizing images before uploading them. Keep only
publishable pages in `content`: storing thousands of drafts can affect discovery
even when the menu hides them. Review template loops that repeatedly sort or
insert large amounts of content, and avoid plugins without a demonstrated need.

Twig caching stores compiled templates; it is not a page cache and does not
remove all core work. OPcache and HTTP caching belong to the PHP or server
environment. If you configure them, check how content is invalidated when you
save a `.md` file and after switching versions. Retain an uncached test to
distinguish an update from an older response.

To evaluate your site, use the same URLs, content and environment before and
after a change, take several samples and verify that the HTML remains correct.
Record server, network and browser separately. Do not turn a local observation
into a public capacity commitment.

## Pico and Grav, conceptually

Both publish file-based content and use Markdown, YAML and Twig. Grav documents
an extensible architecture with more components and its own mechanisms; see
its [official description](https://learn.getgrav.org/2/basics/what-is-grav).
Pico revival aims to keep editing files possible with few mandatory pieces.
The choice depends on the features and maintenance work your website needs.
There is no equivalent comparison here of timings, consumption, packages or
ease of use; neither is claimed to win those measurements.
