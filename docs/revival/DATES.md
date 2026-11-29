# Date formatting migration

Mission 002 replaces the deprecated `strftime()` call with PHP's native `DateTimeImmutable` formatter. This is an explicit configuration change in the independent recovery line. It introduces no package, mandatory extension, translation engine or HTTP feature.

## Configuration

Every configured `date_format` now starts with **`php:`**, followed by a [PHP DateTime format](https://www.php.net/manual/en/datetime.format.php). The prefix is required so a historical format cannot silently acquire a different interpretation.

```yaml
# The default; identical intended output to the old "%D %T":
date_format: 'php:m/d/y H:i:s'  # 11/29/26 13:14:15

# Other examples; choose one:
date_format: 'php:Y-m-d'       # 2026-11-29
date_format: 'php:d/m/Y H:i'   # 29/11/2026 13:14
date_format: 'php:c'          # ISO 8601, including the timezone offset
```

Remove duplicate keys when copying an example. Omitted/null configuration uses the default. Existing percent-based formats, bare `Y-m-d` without the prefix, and non-string formats receive a useful `RuntimeException` when automatic formatting is needed. Update configuration before previewing an existing site; a site with no dated pages might not exercise this path immediately.

Common conversions:

| Historical `strftime` format | New `date_format` value |
| --- | --- |
| `%D %T` | `php:m/d/y H:i:s` |
| `%Y-%m-%d %H:%M:%S` | `php:Y-m-d H:i:s` |
| `%F` | `php:Y-m-d` |
| `%d/%m/%Y` | `php:d/m/Y` |
| `%R` / `%T` | `php:H:i` / `php:H:i:s` |
| `%a, %d %b %Y` | `php:D, d M Y` (English names) |
| `%A %d %B %Y` | `php:l d F Y` (English names) |
| `%I:%M %p` | `php:h:i A` (English AM/PM) |
| `%z` / `%Z` | `php:O` / `php:T` |
| `%G-W%V-%u` | `php:o-\WW-N` (ISO week/year) |

This table is a migration aid, not an automatic conversion algorithm. Some POSIX/OS-specific fields have no equivalent DateTime token: for example `%j` is one-based while PHP `z` is zero-based; `%U` and `%W` are not ISO `W`. Locale composites such as `%c`, `%x`, `%X`, era/alternate-number modifiers and space-padded fields need an explicit choice of desired output. Check the result on the target site rather than replacing letters mechanically.

## Text, language and timezone

Use single-quoted YAML strings. PHP format letters are active; escape literal letters with a backslash. UTF-8 literals remain UTF-8 without the previous encoding guess/conversion.

```yaml
date_format: 'php:Y-m-d \à \l\a \u\n\e' # 2026-11-29 à la une
```

Native DateTime month/day names and AM/PM are English; the formatter does not use `locale`/`setlocale()`. That is a deliberate portability tradeoff. The existing `locale` option remains available for site/plugin code, but cannot recreate old localized `strftime` output in this formatter. For a translated editorial display, supply a string in Markdown:

```markdown
---
Title: An example
Date: '2026-11-29 13:14:15 Europe/Madrid'
Formatted Date: '29 de noviembre de 2026'
---
```

An explicit nonempty `Formatted Date` continues to take precedence, including the string `'0'`. It bypasses automatic formatting, so a legacy `date_format` is not interpreted for that page. A site that needs automatic localization can use an optional site plugin/theme; Intl is not required by the core. Preview translated dates and all dated navigation entries during migration.

The timestamp is formatted in the effective PHP timezone, including Pico's configured `timezone` when `run()` loads configuration. A `Date` string with an explicit timezone identifies the instant; the display timezone can differ. For example `2026-03-29 01:30:00 UTC` displays as `03:30:00 +02:00` in `Europe/Madrid`. PHP's timezone rules handle daylight-saving transitions. Direct callers of the public `parseFileMeta()` method should establish their intended PHP timezone, as before.

## Metadata corrections

`Date` still accepts date text understood by PHP's `strtotime()` or an integer timestamp, including Symfony YAML's integer interpretation of an unquoted ISO date. Parsing retains PHP's existing permissive date behavior; this is not a new strict calendar validator. A supplied integer `Date` retains its historical precedence over `Time`; with textual `Date`, an explicit `Time` is used for formatting. `Time` must be an integer Unix timestamp in YAML, such as `Time: 0`; quoted numeric strings are rejected with a clear diagnostic instead of reaching a PHP `TypeError`.

Timestamp **0** is now a real instant rather than an absent value. `Time: 0`, `Date: 1970-01-01`, and a quoted date string that parses to zero all preserve that timestamp and format it correctly. Negative timestamps also work. Empty/null dates remain absent, while an unparseable `Date` or wrongly typed `Date`/`Time` raises a useful metadata exception. These corrections are part of the same date boundary; no sorting or publishing API is added.

Invalid date metadata or an unmigrated format is rejected even when discovered in another page while building navigation. The exception identifies that page's ID and file and retains the original cause; it is not silently replaced with an empty date. Requested-page errors also identify the request file. Existing YAML behavior is unchanged: requested malformed YAML keeps its parser exception, while a nonrequested malformed YAML page records `YAML_ParseError`.

## Decision and verification

PHP [deprecated `strftime()` in PHP 8.1](https://www.php.net/manual/en/migration81.deprecated.php), recommending native date formatting for locale-independent output or Intl for localization. Its [strftime manual](https://www.php.net/manual/en/function.strftime.php) also documents operating-system-dependent behavior. Maintaining every old token and locale behavior would require a new compatibility layer or an added dependency. A partial translator would preserve some configurations while giving a misleading compatibility promise. The small native formatter and explicit migration were chosen instead; the default's visible numeric output is retained.

Before changing the core, `php tests/date-compat.php --baseline` reproduced five Mission 001 behaviors on PHP **8.4.28**: the old numeric output, its `strftime` deprecation, lost `Time: 0`, lost YAML epoch `Date`, and the invalid `Time` `TypeError`. That mode is for the pre-migration core, not an expected result on the candidate. It can also preload the exact accepted Mission 001 core while using the current installed parser libraries:

```sh
git show e21d750:lib/Pico.php > artifacts/date-baseline-core.php
PICO_DATE_BASELINE_CORE="$PWD/artifacts/date-baseline-core.php" php tests/date-compat.php --baseline
```

At the M002 date change, `php tests/date-compat.php` passed **45 assertions** under `E_ALL`, with every warning/deprecation converted to an exception. It exercises default and explicit formats, the actual loaded default, YAML/text dates, timestamp zero/negative values, explicit display overrides, invalid metadata/configuration, Unicode/literal escapes, ISO week boundaries, English names, Madrid summer/winter offsets, and requested/nonrequested error context with preserved YAML behavior. The 13 original core regressions, 14 Markdown checks and 8 real HTTP routes also passed locally.

M003 adds seven practical migration cases, bringing this suite to **52 assertions**;
see the [date migration exercise](DATE-MIGRATION-EXERCISE.md). It separately
restores historical automatic formatting for empty false/integer-zero/array
`Formatted Date` values while preserving the explicit display string `'0'`.
The [bounded regression review](M003-REVIEW.md) records the 12 targeted metadata
checks. The [M003 evidence record](MISSION003.md) links successful PHP
8.3/8.4/8.5 and artifact/server checks on accepted integration `b506788`.

The core no longer invokes `strftime()` or suppresses its diagnostic. Historical audit notes from Mission 001 describe the previous accepted state and remain dated evidence.
