# Representative migration and directory rollback

The acceptance test migrates a **synthetic representative site** from the real historical composition to a separate candidate directory, then switches the same running HTTP server back to the original directory. This verifies technical behavior; it is not adoption by a real user, a beginner usability study or evidence of compatibility with every Pico site.

## Upgrade an existing site

Keep publication paused while making the backup and switching directories. Back up the entire current installation, including site configuration, content, public assets, custom themes/plugins and the working dependencies. Keep that directory available unchanged as the rollback target.

Extract the new candidate into a different directory. Keep its new `lib/`, `vendor/`, `index.php` and `.htaccess`; copying old engine files over them would undo the fixes. Move site-owned files into their own `content/`, `config/`, `assets/`, `themes/` and `plugins/` directories. Replace the candidate's sample content rather than overlaying it, so demonstration pages cannot become part of the site accidentally. This is ordinary file preparation, with no new installer or write endpoint in the engine.

Preserve the site's custom configuration, its complete public `base_url`, and its publishing files. Review non-default `content_dir`, `assets_dir`, `themes_url` and `plugins_url`: an absolute path can still point at the old directory and make an upgrade appear successful while reading old files. This fixture covers the conventional directory layout; custom external directories need a separate preview. Convert dated-page `date_format` settings explicitly using [the date guide](DATES.md), and keep debug disabled.

Choose the theme deliberately. To retain the historical appearance, copy the old theme unchanged and keep its configured name; this may replace the candidate's sample `themes/default/`. An API 3 theme also needs the optional, matching PicoDeprecated adapter and its working autoloader. Prepare that compatibility profile on a machine with Composer, outside the web runtime, and test it before switching. The minimal archive does not install the adapter automatically. To adopt the native API 4 theme instead, preserve the old custom theme under a separate name as a backup and preview the new theme against the site's own content. Theme code and the adapter remain outside the core in both cases.

Preview representative pages, nested URLs, UTF-8 paths, 404s, metadata, dates, public assets and plugin behavior. Check source/config denial using the host's real Apache/Nginx rules. Plugins with their own direct HTTP PHP endpoints need a separate review because this deployment profile permits only the root `index.php` as a PHP entry point. Change the server's web-root directory or its deployment pointer only after those checks pass. Follow the host's cache/opcache procedure when switching an existing long-running PHP service.

To roll back, switch the web root or deployment pointer to the untouched previous directory, then repeat the key page checks. Do not rebuild the old installation from partial copies. Resume publication only after accepting the chosen directory; if editors published files after the upgrade, preserve and reconcile those edits before returning to an older content snapshot. The automatic test below exercises an idle switch and unchanged-content rollback, not simultaneous editing.

## Tested composition and site

The historical composition comes from `scripts/baseline-size.py`: core `da78ecc3177e9435191ff100a63aa298ad27c22d`, default API 3 theme `fbee9f7eb7400d2e04428ae38c24027d094e1e80`, PicoDeprecated `0edf3854590adb264635b61aa758968351a9e273`, and their real Composer installation. All four historical core files are compared with their pinned Git blobs, normalizing only CRLF/LF for the source comparison. Full installation hashes retain the actual original bytes.

The synthetic site fixture adds UTF-8 titles and paths, Japanese/Spanish content, nested pages and errors, hidden content, links, an asset, Markdown Extra tables, author/description/custom nested metadata, dates with timezone offsets and an explicit translated `Formatted Date`. A small API 4 probe plugin observes real parsed content, metadata, pages and configuration after rendering; it represents the plugin API contract, not an audit of third-party plugins. The historical API 3 theme and PicoDeprecated are retained unchanged in the migrated site; their CSS and JavaScript are requested and checked against file hashes.

## Migration procedure exercised

1. Copy the historical installation into `release-old` and hash every file. Keep the original source installation untouched.
2. Extract the candidate into a separate `release-new`. Replace its sample `content`, `config`, `themes`, `plugins` and `assets` directories with the site's own complete directories. An overlay can accidentally retain candidate demonstration pages; replacing the sample directories avoids that.
3. Apply the explicit date-format migration: this fixture changes `%Y-%m-%d %H:%M` to `php:Y-m-d H:i`. Every other configuration byte is preserved. This is a known-format conversion, not a general converter for localized `strftime` directives. See [date compatibility](DATES.md).
4. For this optional legacy profile, register PicoDeprecated's published PSR-4 namespace mappings and run Composer `dump-autoload --no-dev --optimize --no-plugins --no-scripts` on the preparation machine. No dependency update or old core/vendor overwrite takes place. Simply copying the adapter's source directory into a Composer-free minimal installation does not supply its autoloader.
5. Preview the new directory, compare content, metadata, dates, navigation, links, status codes and assets, then switch the `current` directory junction/symlink from old to new. Switch it back to roll back. The original release directory is checked byte-for-byte after rollback, and its original rendered HTML is compared again.

The test uses a loopback PHP router that resolves `current` on every request. The same server process and port survive all three phases. On Windows the pointer is a real directory junction; on POSIX it is a real directory symlink. Switching is performed between requests; atomic replacement, zero downtime and production cache invalidation are outside this test. Apache/Nginx protection is covered separately by [deployment acceptance](DEPLOYMENT.md).

The compatibility profile is assembled for the test and includes historical components beyond the minimal candidate's SBOM. It is not a published legacy distribution. A distributable compatibility profile would need its own manifest, licenses, SBOM, lock and artifact acceptance.

## Reproduction and evidence

```sh
python scripts/baseline-size.py --php php --composer composer --output artifacts/historical
python tests/migration.py --baseline artifacts/historical/pico --candidate dist/pico --php php --composer composer --output artifacts/migration.json
```

The baseline assembler refuses an existing output directory; reuse a previously verified baseline with `--baseline` instead. The migration script works only on fresh temporary copies, verifies both input installations remain unchanged, and writes `artifacts/migration.json`. It performs **37 HTTP requests**: readiness plus old/candidate/rollback checks. Missing pages remain HTTP 404. Direct root/nested error-file routes deliberately change from the known historical HTTP 200 defect to HTTP 404 in the candidate and return to the historical behavior after rollback.

Local development acceptance on Windows/PHP 8.4.28 passed on 2026-11-29 against `artifacts/mission002-ux-dev/pico`, containing the DateTime and path fixes plus the updated native theme. All 37 requests passed: 477 files in the original release remained unchanged; content, metadata, dates, navigation and links matched across migration; original HTML matched after rollback. `artifacts/migration-ux-dev.json` records this development candidate as dirty. The migration preserves the historical theme intentionally; it does not render the candidate's native theme. Final committed-candidate acceptance must be recorded separately before marking this gate complete.

Subsequent clean-candidate acceptance passed on WIN11-WORK for committed candidate `ce4d80f` (`source_dirty: false`), with all 37 requests and 477 original files unchanged. The compact [migration evidence](metrics/mission002/migration-summary.json) records both input-tree hashes, the before/after rollback hash and scope. The [PHP 8.4 CI at `7a0620e`](https://github.com/komete4/Pico/actions/runs/46318196056) also passed with a real POSIX directory symlink and 476 original files (one fewer platform launcher). Native presentation changes do not replace the historical theme in this test.

This representative site does not cover arbitrary third-party plugins, all legacy APIs, ambiguous Markdown changed by parser upgrades, translations of every historical date pattern, TLS, proxies or production hosting. The minimal native theme has separate acceptance; this test preserves the historical theme intentionally.

## Distribution size decision

Measured from the installed Mission 001 candidate `e21d750`, without changing its files. `tests/migration-size.py` reproduces the comparison using ZIP9 and USTAR+gzip9 with Mission 002's canonical POSIX path ordering. These scenarios hold manifest bytes fixed to isolate removed files; actual builds regenerate manifests and must be measured independently. The original Mission 001 Windows tar.gz was 321,301 bytes; canonical ordering changes this isolated recompression to 321,350 bytes.

| Scenario | Files | Extracted bytes | ZIP bytes | tar.gz bytes |
| --- | ---: | ---: | ---: | ---: |
| Installed Windows files, canonical archives | 380 | 1,632,792 | 517,342 | 321,350 |
| Remove `vendor/bin` wrappers | 378 | 1,629,286 | 515,901 | 319,989 |
| Also remove vendor READMEs/changelogs/gitignore | 367 | 1,574,641 | 494,869 | 300,885 |

Remove only `vendor/bin`: its YAML CLI wrappers are unnecessary for HTTP publishing, and Composer adds a Windows `.bat` wrapper that makes otherwise equivalent installations differ between operating systems. This saves 3,506 extracted bytes and 1,441 ZIP bytes in this isolated Windows comparison. Keep dependency manifests, Composer runtime metadata, parser/template runtime code, polyfills and all nine license files (10,123 bytes). Keep package documentation for now: removing it saves comparatively little and does not simplify the engine. No custom library replacements or compatibility-code pruning are justified by these measurements.

```sh
python tests/migration-size.py --package dist/pico --output artifacts/migration-size-analysis.json
```
