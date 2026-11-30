---
Title: Backups, migration and rollback
Description: Save the complete site, test upgrades in another directory and preserve a real return to the previous version.
Language: en
Translations:
  en: "en/maintain/backups-and-migration"
  es: "cuidar/copias-y-migracion"
---

# A backup you can restore.

Saving only `content/` preserves the articles, but not the complete site. You
also need configuration, images, themes, plugins and the engine with its
dependencies to reproduce the exact version that worked. A backup is useful
when you know how to restore it, not just when a ZIP file exists.

## Before editing

To change a sentence, copy the file somewhere outside the installation. To
prepare an installation or upgrade, preserve the complete directory and its
hidden files, including `.htaccess`. Also record the public URL, document root,
PHP version and any hosting-specific rules. Those rules may live outside the
Pico directory.

Keep the backup from becoming a public download such as `/backup.zip` or
`/index.md.bak`. Store it outside the published directory with a name that
identifies its version and a hash. Take particular care with configuration if
your installation stores sensitive data, although this manual recommends
keeping that data away from the theme.

Try restoring the backup into an evaluation directory. Open the home page, a
nested page and an image. Check their titles, accented characters and dates.
Until you restore it, you do not know whether the backup is complete.

## Upgrade the engine

1. Pause edits and keep the working directory intact.
2. Verify the new archive's hash and install its `pico/` in another directory.
3. Keep the new `index.php`, `lib/`, `vendor/` and `.htaccess`.
4. Replace the sample content with your complete content, configuration, asset
   and custom theme directories. Preserve any assets a theme reuses; `lab` also
   needs the CSS in `themes/default/`.
5. Apply the required configuration changes, especially date formats.
6. Test and accept the new directory before switching the public web root.

Do not combine an old `vendor/` with a new engine or overwrite a site in use
with an upgrade. Overlaying your files on the sample content can leave pages
you never intended to publish. Custom plugins and themes require their own
compatibility review.

## Dates and older sites

In revival, `date_format` uses the `php:` prefix. For example, `%Y-%m-%d`
becomes `php:Y-m-d`. That specific conversion does not translate every regional
format. DateTime month and day names are English; choose numeric output or an
editorial `Formatted Date` if you need to preserve Spanish text. See
[metadata and dates](%base_url%?en/learn/metadata-and-dates).

The [representative migration](https://github.com/komete4/Pico/blob/revival/docs/revival/MIGRATION.md)
tested a synthetic site with the historical API 3 theme, its adapter and nested
content. It does not guarantee every older site. Markdown parser changes can
affect ambiguous lists or HTML: compare real pages from your site as well as
checking that PHP reports no errors.

## Roll back

If acceptance fails, point the hosting configuration back to the untouched
previous directory. The administrator must account for that environment's
caches and OPcache. Check the key pages again and confirm that source files
remain protected. Do not hurriedly reconstruct an old version by mixing parts
of both installations.

If edits were made after the switch, preserve and reconcile their files before
returning to an older snapshot. The automated `old → new → old` directory test
covered a site without concurrent edits; it does not demonstrate uninterrupted
publishing or several authors working at once.

For a first session, rehearse a small rollback: change a sentence, view it in
the browser and restore the original file. Record what you did and any help
you needed. That experience is more useful than ticking an untested box.
