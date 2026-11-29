# Build and verify the independent installation candidate

This build creates local archives only. It does not create a tag, release,
deployment, upstream write or Packagist submission. It replaces the historical
publisher for the recovery line while preserving that history.

## Reproduce

Use a clean committed checkout, Python 3.12+, PHP 8.3–8.5 with DOM/native mbstring,
Composer 2 and Git. The builder intentionally refuses a dirty checkout unless
`--allow-dirty` marks a development build. Use a fresh output directory each time.

```sh
python scripts/build-dist.py
python tests/distribution.py dist/pico-revival-candidate.zip dist/pico-revival-candidate.tar.gz
python scripts/build-dist.py --output artifacts/rebuild
cmp dist/pico-revival-candidate.zip artifacts/rebuild/pico-revival-candidate.zip
cmp dist/pico-revival-candidate.tar.gz artifacts/rebuild/pico-revival-candidate.tar.gz
python tests/reproducible.py
```

On WIN11-WORK the portable PHP binary is `.tools/php84/php.exe` and Composer is
`.tools/composer.phar`; pass their absolute paths as `--php` and `--composer`.
The toolchain is ignored local setup, not distributed. PHP 8.4.28's Windows ZIP
was verified against the PHP project's SHA256; Composer 2.11.3 was installed
after verifying the official installer SHA384. Native DOM and mbstring were
checked explicitly, beyond Composer's polyfill provider resolution.

`distribution/composer.json` declares the tested PHP range; its committed lock
pins all seven dependency versions/references. Clean builds read only blobs from
the recorded commit; development builds read only versioned working-tree paths.
Ignored local files cannot enter either package. The builder stages a curated
set of core files, the fork's native API 4 theme, starter content and original
MIT license. It installs dependencies with plugins/scripts disabled and runs
strict Composer validation, actual platform checks and advisory audit. The
historical theme, adapter and installer are absent from the native archive.
They remain separately exercised by `tests/legacy-profile.sh`.

The runtime package omits only Composer's generated `vendor/bin/yaml-lint` and
`yaml-lint.bat` launchers. The YAML library, package metadata, documentation and
all licenses remain intact. The manifest records this omission; source and
archive entries are ordered identically on Windows and Unix. This removes an
install-time platform difference without adding a dependency or custom parser.

Outputs in `dist/`:

- `pico/`: directly installable tree with `index.php`, config, content and vendor.
- ZIP and tar.gz archives plus `SHA256SUMS` and `metrics.json`.
- Inside the package: full locked dependency inventory, `dependency-audit.json`,
  CycloneDX 1.6 library SBOM and `build-manifest.json` with source commit,
  source cleanliness, lock hash and SHA256 for every other file.

Archives use sorted entries, fixed modes, normalized maintained text, Git's
commit timestamp (or `SOURCE_DATE_EPOCH`), no absolute build paths and gzip
without a varying filename/time. Repeatability is checked by two complete
independent builds with the same toolchain and source.
The regression also introduces an ignored local file containing a synthetic
secret between builds and checks it cannot enter the archive. Cross-toolchain archive
identity is not assumed; Python/zlib or Composer updates can affect bytes.
An advisory database change can also change the audit JSON or block a build.
The lock and file manifest let each dependency/file be independently inspected.

`tests/distribution.py` extracts each actual archive to an empty directory,
checks the complete manifest/SBOM, starts real PHP on loopback, checks home,
subpage, missing/direct-404 routes and CSS, publishes a new Unicode Markdown
page, tests `0.md`, edits the home page and restores it. This is installation,
publication and file-restore evidence, not a user study or production switch.
Apache/Nginx/proxy acceptance runs separately against the prepared tree.

## Compatibility and remaining gates

This recovery line raises the minimum from PHP 7.2.5 to PHP 8.3; original branches
retain their original requirements. Only 8.3–8.5 are tested, and distribution
Composer resolutions are restricted to that range until its matrix is reviewed.
The prepared bootstrap checks the minimum; newer untested PHP is unsupported.
Existing sites must preview their own themes/plugins and Markdown before upgrading.
Parser rendering differences and the tested historical profile are documented
in [DEPENDENCIES.md](DEPENDENCIES.md). Use the install guide's separate-directory
upgrade/rollback procedure rather than overwriting a live vendor tree.

Date formatting uses PHP DateTime with an explicit `php:` prefix. The default
preserves the previous output without deprecations. Existing `%`-based formats
must follow the [date migration guide](DATES.md); locale names are not silently
translated. Arbitrary third-party plugins/themes, TLS,
Windows IIS, hosting panels and subdirectory deployments are outside the current
server acceptance profile. A real nontechnical user trial and pilot site remain
required before a stable/public release. No K4 LAB deployment is part of this build.
