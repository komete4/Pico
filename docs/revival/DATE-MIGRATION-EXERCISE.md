# Practical date migration exercise

Mission 003, 2026-11-30. This is a tested set of examples and an observation
worksheet, not an automatic converter or a completed human usability trial.
The explicit `php:` formatter decision remains unchanged; see [DATES.md](DATES.md)
for its full contract and [MIGRATION.md](MIGRATION.md) for directory rollback.

## Choose the displayed result before editing

The examples use `Date: '2026-11-29 13:14:15 UTC'` and display timezone **UTC**.
A different site timezone can change the date/time and offset. Native PHP names
are English regardless of the old `locale` setting.

| Site's existing format/need | Candidate configuration or metadata | Expected display | Work/decision |
| --- | --- | --- | --- |
| No explicit `date_format`, or numeric `%D %T` default | Omit the setting, or `date_format: 'php:m/d/y H:i:s'` | `11/29/26 13:14:15` | No edit when omitted; one config line when explicit. |
| Numeric `%Y-%m-%d %H:%M` | `date_format: 'php:Y-m-d H:i'` | `2026-11-29 13:14` | One config line, then preview dated pages/navigation. |
| Numeric `%d/%m/%Y` | `date_format: 'php:d/m/Y'` | `29/11/2026` | One config line; retain the site's chosen date order. |
| ISO-like `%Y-%m-%dT%H:%M:%S%z` | `date_format: 'php:Y-m-d\TH:i:sO'` | `2026-11-29T13:14:15+0000` | Escape literal T; this preserves the old no-colon offset shape. |
| Choose native ISO 8601 instead | `date_format: 'php:c'` | `2026-11-29T13:14:15+00:00` | Deliberate output choice: offset now has a colon. |
| English day/month names `%A %d %B %Y` | `date_format: 'php:l d F Y'` | `Sunday 29 November 2026` | One config line only if English is acceptable. |
| Spanish/other localized names must remain editorially exact | Set a native config format, then add `Formatted Date: '29 de noviembre de 2026'` to each relevant page | `29 de noviembre de 2026` | One global setting plus per-page metadata; check every dated page, not only home. |
| Literal text `%Y-%m-%d at %H:%M` | `date_format: 'php:Y-m-d \a\t H:i'` | `2026-11-29 at 13:14` | Escape a and t: they are active PHP format letters. |
| Literal UTF-8 text | `date_format: 'php:Y-m-d \à \l\a \u\n\e'` | `2026-11-29 à la une` | Single YAML quotes preserve backslashes; active Latin letters must be escaped. |

Use **one** `date_format` key, with single YAML quotes. Do not just prepend
`php:` to a percent-based format. Do not copy an English literal unescaped:
`php:Y-m-d at H:i` is a valid PHP format but a/t mean AM/PM and days-in-month,
so the display would change. Preview against the expected text, not merely a
successful HTTP 200. Changing an ISO-like pattern to `php:c` is also a deliberate
visible change, not proof of identical output.

There is no faithful general one-line replacement for locale composites
`%c`/`%x`/`%X`, era/alternate-digit modifiers, or non-ISO week numbering. PHP's `z`
starts at zero, unlike strftime `%j`; PHP `W` is not a substitute for `%U`/`%W`.
Choose an explicit output or retain editorial `Formatted Date` strings. Automatic
locale formatting may be supplied by a site-specific optional plugin/theme; it
is not included in this beta scope and Intl is not a core requirement.

## Task card for a person migrating a site

1. **Work on a separate copy.** Keep the original installation and backup
   untouched. Use the candidate's separate-directory preview/rollback procedure.
   Record the old/candidate commits or archive hashes and the site timezone.
2. **Find the setting.** Search `config/config.yml` (and any site configuration
   files) for `date_format`. Record the exact old value, or “not set”. Select
   three real dated pages, including one away from home/navigation, and record
   their current displayed text. No command line is required for this search.
3. **Choose a matrix row.** Say whether exact numeric output, English names or
   preserved localized wording is required. Change one config line. For
   localized editorial wording, migrate the global setting too, then add/retain
   the quoted `Formatted Date` metadata on all relevant pages. A single override
   does not rescue other dated pages from an unmigrated global format.
4. **Preview the whole site.** Compare the selected displays, navigation entries,
   a timezone-offset date and ordinary links. An error identifies the offending
   requested/discovered page and file; fix that page/config and repeat. `Time`
   metadata must be an integer, for example `Time: 0`, not quoted `'0'`.
5. **Restore and compare.** Switch back to the old directory and confirm the
   original output/files remain. Keep the new copy for review rather than
   overwriting the old vendor tree or applying the test to production.

## Record the observation

Fill this in during an actual session; blank fields are pending evidence.

| Observation | Actual value |
| --- | --- |
| Participant experience / assistance | Pending |
| Old and candidate source/hash; timezone | Pending |
| Exact old/new `date_format` | Pending |
| Chosen numeric/ISO/language policy | Pending |
| Number of dated pages / headers manually changed | Pending |
| Three page URLs and before/after displayed text | Pending |
| Elapsed time, failed attempts and unclear instructions | Pending |
| Preview result, help required and rollback result | Pending |

Do not put private site content or credentials in a public report. Once intake
is operational, the fork's **Candidate testing or migration** form captures this
feedback; no report was published as part of preparing this exercise.

## What has actually been checked

The examples expose two practical traps missing from the original short guide:
literal English letters can produce valid but wrong text, and ISO offsets can
change shape while still looking plausible. `tests/date-compat.php` now exercises
the numeric-minute/day-order, exact ISO-like, native ISO, English names, localized
override and escaped-`at` rows using the real Pico/YAML/DateTime code under E_ALL.
The earlier UTF-8-literal, default, timezone/DST, epoch-zero, invalid-format and
requested/nonrequested diagnostic checks remain.

On WIN11-WORK/PHP 8.4.28 the expanded suite passes **52 assertions** without
warnings/deprecations. These are code/example checks. They do not establish how
quickly a nontechnical person completes the task.

From the required edits, numeric and ISO migrations have a small **one-setting**
path when their output choice is clear. This is a workflow assessment, not a
measured completion time. Preserving localized wording has a real per-page cost;
sites with many dated pages may require help or a separately evaluated optional
localization solution. Keep that limitation visible before inviting those sites
into beta. No translator, importer, new runtime package or core feature was added.
