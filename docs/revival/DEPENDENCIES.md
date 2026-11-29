# Dependency and historical component decisions

Evidence date: 2026-11-29. Independent `komete4/Pico` recovery; upstream ownership, MIT notices and original author credits remain intact. Package versions below were read from Packagist's Composer metadata and verified by installation. This is an inventory and tested decision record, not a security certification.

## Runtime dependency inventory

The minimal core needs four direct packages and three transitives. Installed source footprint below excludes Composer's generated autoloader, Pico, content and theme; it includes package licenses and metadata. Measured on WIN11-WORK, Windows 11 x64, PHP 8.4.28 NTS.

| Package | Resolved version | Relationship | PHP declared by package | Files | Extracted bytes | License |
| --- | --- | --- | --- | ---: | ---: | --- |
| `twig/twig` | 3.31.1 | Direct; template rendering | >=8.1.0 | 291 | 878,599 | BSD-3-Clause |
| `symfony/yaml` | 5.4.57 | Direct; config/front matter | >=7.2.5 | 18 | 150,572 | MIT |
| `erusev/parsedown` | 1.8.0 | Direct; Markdown | >=7.1 | 5 | 59,517 | MIT |
| `erusev/parsedown-extra` | 0.9.0 | Direct; Markdown Extra | >=7.1 | 6 | 22,012 | MIT |
| `symfony/deprecation-contracts` | 3.8.1 | Twig and YAML | >=8.1 | 5 | 4,272 | MIT |
| `symfony/polyfill-ctype` | 1.37.0 | Twig and YAML | >=7.2 | 6 | 12,258 | MIT |
| `symfony/polyfill-mbstring` | 1.43.3 | Twig | >=7.2; ext-iconv | 13 | 145,333 | MIT |
| **Total** | **7 packages** | **4 direct + 3 transitive** | | **344** | **1,272,563** | |

Twig and YAML share their Symfony transitives; these are not separate frameworks or services. All seven packages were reported as non-abandoned by Composer on this date. That metadata does not promise future maintenance. Retain the polyfills required by their maintainers; do not falsify `provide`/`replace` metadata to save bytes. The actual mbstring extension remains required by the entry point even though Composer can consider the polyfill a provider.

## Changes made and reasons

1. Update Parsedown **1.7.4 -> 1.8.0** and Extra **0.8.1 -> 0.9.0** together, with library constraints `^1.8` and `^0.9`. Extra 0.9 explicitly requires Parsedown ^1.8 and DOM/libxml/mbstring. Its stable release addresses modern PHP deprecations; Parsedown 1.8 also addresses parser backtracking and nested safe-mode handling. No parser replacement or new dependency was introduced. See the primary [Parsedown 1.8 release](https://github.com/erusev/parsedown/releases/tag/1.8.0) and [Extra 0.9 release](https://github.com/erusev/parsedown-extra/releases/tag/0.9.0).
2. Raise the library floors to **Twig ^3.31.1** and **YAML ^5.4.57**, the already resolved and tested patches. No binaries changed in this second step. Twig 3.31.1 includes current security fixes; avoid the available Twig 4 beta. See [Twig 3.31.1](https://github.com/twigphp/Twig/releases/tag/v3.31.1) and the [Twig PHP prerequisite](https://twig.symfony.com/doc/3.x/intro.html).
3. Retain YAML **5.4**, whose security support continues through February 2029. A move to 6.4 offers no demonstrated Pico benefit and its published security support ends November 2027. Newer major versions can be considered with a YAML compatibility corpus when there is a concrete need. The Symfony-wide latest patch number differs from the YAML component's available 5.4.57 tag; use the actual component metadata. Sources: [Symfony 5.4 support](https://symfony.com/releases/5.4), [Symfony 6.4 support](https://symfony.com/releases/6.4), [YAML Composer metadata](https://repo.packagist.org/p2/symfony/yaml.json).

Retain upstream parsers and Twig. Their current package footprint does not justify the maintenance and compatibility cost of bespoke replacements. The prepared distribution must pin all seven resolved versions and source references in its own lock; the core library intentionally retains version ranges.

### Markdown compatibility evidence

`tests/markdown-compat.php` runs the real Pico core and parsers, checks default Extra registration, headings, Unicode, emphasis, escaping, links, fenced code, heading IDs, definitions, abbreviations, tables, HTML blocks and multiple footnotes/backlinks. The normal run converts every PHP warning/deprecation into an exception under `E_ALL`.

- Before update: `php tests/markdown-compat.php --baseline` passed **14 checks** with 1.7.4/0.8.1, observing **5 historical parser deprecations** on PHP 8.4.
- After pair update: normal run passed **14 checks** without warnings/deprecations; **13 core regression checks** and **8 real HTTP route checks** passed. Composer validate succeeded (retaining its historical empty PSR-4 namespace warning), platform requirements passed, and audit returned empty advisories and abandoned lists.
- After raising Twig/YAML floors: Composer changed no installed package; Markdown and core checks passed again. The full supported PHP matrix is recorded by CI separately.

The update deliberately changes some Markdown output. Different bullet/list markers create separate lists; blank-separated blockquotes remain separate; empty ATX headings become empty heading elements. Those three behaviors have explicit before/after expectations in the test. Upstream also documents sparse HTML-block changes and internal extension API changes. Existing Markdown should be previewed; third-party Parsedown extensions require separate testing. Pico still trusts content authors and permits raw HTML by default; this update does not turn content into a sandbox.

GitHub distribution archives referenced by Composer were measured in memory with Python `zipfile`: count non-directory entries and sum `ZipInfo.file_size`, and count the downloaded ZIP bytes. These package ZIP totals are not the final Pico archive size.

| Parser pair | Source files | Extracted bytes | Sum of individual ZIP bytes |
| --- | ---: | ---: | ---: |
| Parsedown 1.7.4 + Extra 0.8.1 | 24 | 70,530 | 23,382 |
| Parsedown 1.8.0 + Extra 0.9.0 | 11 | 81,529 | 21,449 |
| Difference | -13 | +10,999 | -1,933 |

Old references: Parsedown `cb17b6477dfff935958ba01325f2e8a2bfa6dab3`; Extra `91ac3ff98f0cea243bdccc688df43810f044dcef`. New references: Parsedown `96baaad00f71ba04d76e45b4620f54d3beabd6f7`; Extra `5b5b9b9d000792c7ac631aec23a6688e0b6d3dc5`. The increase in extracted bytes buys actual maintenance/security improvements rather than a new feature layer.

## Historical components

The following are separate from the seven runtime libraries. Their source archive counts include development files, not a claim about a production distribution. Branches are pinned by commit to avoid moving comparison targets.

| Component | Evidence | Decision |
| --- | --- | --- |
| Pico core | Four PHP files; native plugin/theme API 4 | Essential. Keep the engine and its plugin interface; no broad rewrite. |
| Upstream default theme | `pico-3.0` @ `fbee9f7eb7400d2e04428ae38c24027d094e1e80`; API **3**; 38 source files / 716,747 bytes / 352,697-byte ZIP | Optional compatibility profile. A theme is essential, but this particular theme and its bundled fonts are not. A small native API 4 theme avoids the adapter requirement. Preserve all theme/font licenses if redistributed. |
| PicoDeprecated | `pico-3.0` @ `0edf3854590adb264635b61aa758968351a9e273`; native API **4** adapter for older APIs; 19 source files / 86,676 bytes / 32,361-byte ZIP | Optional for old themes/plugins. Omit from the native package, preserve the existing core integration and test the adapter separately. |
| Composer installer | Stable **2.0.1**, ref `4032bff45c006ac8dee74c3f99e5c8aee36dc2c8`; Composer plugin API ^2.1, PHP >=7.2; 7 source files / 33,927 bytes / 11,686-byte ZIP | Optional developer/install-time component. Required when Composer installs `pico-plugin`/`pico-theme` packages and generates plugin discovery; unnecessary for a prepared native ZIP. Never execute it in the minimal build. |
| Composer starter | `pico-3.0` @ `ae051cd4602d7e08c7450740f8e655ffb2517535`; requires core/theme/adapter ^3.0 and installer ^2.0 | Historical assembly recipe, not an additional runtime. Replace its role in the minimal artifact with a fork-owned pinned build. |

Installer 2.0 introduced Composer 2 support; 2.0.1 fixes nullable deprecations. Its [changelog](https://github.com/picocms/composer-installer/blob/v2.0.1/CHANGELOG.md) and pinned [source](https://github.com/picocms/composer-installer/tree/4032bff45c006ac8dee74c3f99e5c8aee36dc2c8) explain the installation hook. Merely installing with `--no-scripts` omits its injected `post-autoload-dump` callback and therefore its `vendor/pico-plugin.php` discovery file; the legacy test intentionally exercises that callback in an isolated generated project.

### Historical profile execution

`bash tests/legacy-profile.sh` creates a constrained temporary directory in this workspace's `.build`, clones the two pinned historical components read-only, mirrors the actual current core, and installs them using the real **2.0.1 Composer installer** in a separate Composer project. It checks generated plugin discovery and the installed API 3 theme, then renders home, a nested Markdown page and missing-page fallback through actual PicoDeprecated. It uses `E_ALL` with warnings/deprecations as exceptions. No legacy files enter the native artifact and the main vendor tree is untouched.

At the initial local inspection, PHP **8.4.28** passed all **3 route/render checks**, confirmed PicoDeprecated enabled and API 3 active, passed Composer platform requirements and returned no dependency advisories. It resolved eleven packages including Pico and the three historical components. This proves the chosen theme/adapter/installer profile, not arbitrary old third-party plugins or all historical APIs.

Subsequent accepted-head [CI](STATUS.md) passes this historical profile on PHP
8.3/8.4/8.5, the [synthetic migration/rollback](MIGRATION.md) and the separate
[Apache/Nginx/proxy protection profile](DEPLOYMENT.md). Real-site adoption and
broader third-party/hosting compatibility remain open; the original local result
alone did not establish them.

Reproduce native checks after a clean `composer install --no-plugins --no-scripts`:

```sh
php tests/markdown-compat.php
php tests/regressions.php
bash tests/http-smoke.sh
composer validate --no-check-publish
composer check-platform-reqs
composer audit --locked
bash tests/legacy-profile.sh
```

For the portable local runtime, prepend `.tools/php84` to PATH and set `COMPOSER_PHAR` to the absolute `.tools/composer.phar` path for the legacy script. CI can use its installed `php` and `composer` directly. No ignored platform requirements, advisory exclusions or package stubs are used.

## Complete historical installation size baseline (R05)

`scripts/baseline-size.py` implements an explicit, read-only assembly of the historical Composer starter recipe. It exports the exact original core **da78ecc3177e9435191ff100a63aa298ad27c22d**, downloads the theme/adapter/starter at the commits listed above, and performs a real production Composer install with installer **2.0.1**, optimized autoloading and no development packages. It retains the original **Parsedown 1.7.4 / Extra 0.8.1** pair and pins the same current Twig/YAML/Symfony patches used in the candidate. It does not invoke the inherited publisher/build shell script.

The measured installation includes the core's sample content, original configuration template, original entry point, `.htaccess`, installed default theme/fonts, PicoDeprecated, installer, Composer metadata/autoloader, and all package licenses. The original core is installed inside vendor as in the starter model; its README/contribution/changelog/security documents are also copied to the install root, following the historical build. The default homepage was requested over an actual local PHP HTTP server and returned **200** with **Welcome to Pico**, exercising the original entry point, API 3 theme and adapter.

| Historical complete installation | Measured value |
| --- | ---: |
| Extracted regular files | 466 |
| Extracted file bytes | 2,649,128 |
| ZIP bytes | 961,173 |
| tar.gz bytes | 731,084 |
| Composer packages including Pico core | 11 |
| External packages excluding Pico core | 10 |
| External runtime packages excluding core and Composer installer | 9 |

The native candidate has seven external runtime packages; the historical package total additionally counts Pico itself as an installed Composer dependency, the old theme, adapter and install-time plugin. Compare these categories carefully.

All source references, resolved versions, downloaded archive hashes, final archive hashes, platform/audit results and scope are recorded in `artifacts/baseline-dist-metrics.json`. Two independent assemblies in fresh directories produced identical full metrics and identical ZIP/tar SHA-256 hashes:

- ZIP: `05c519d0c5df9e992d25fd4b73dfefb44f10f37f6467e67ed1e6373b20bad91d`
- tar.gz: `5fef57f2bb17f87ad3286d92bc30305a94ef3cb979a13c11e945039e917a99df`

The local archives and exact installing lock are in `.tools/baseline-dist`; the second independent output is `.tools/baseline-dist-repeat`. Reproduce from a fresh output path:

```sh
python scripts/baseline-size.py --php .tools/php84/php.exe --composer .tools/composer.phar --output .tools/baseline-dist-new
```

This is a complete, functional historical **composition baseline**, not a claim to reproduce the bytes of any previously published release. Both this script and the native builder use ZIP level 9 and USTAR/gzip level 9, normalized ownership/permissions and fixed timestamps. Source selection/content and assembly structure differ deliberately: the candidate replaces the old theme/adapter/installer composition and historical documentation bundle with its native theme, starter pages, install guidance and manifest/SBOM. Its measured artifact size should therefore be described as total installable-package size, not solely a parser or core-code improvement.

For fidelity, the baseline restores the starter's published `^3.0` constraints after installation, as the historical build did. That leaves a stale distributed lock content hash; the exact lock used for installation is retained separately. This historical defect is recorded as a limitation of the comparison and is not inherited by the candidate's pinned distribution lock. The original entry point also suppresses deprecations. Baseline HTTP success and an empty advisory database result do not establish modern PHP support or safety for the old parser pair.
