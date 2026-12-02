# External notice companion: frozen Pico Local WASM

**Publication remains pending.** These materials accompany the private ZIP
`07dfa3c9af3c05c0ee25471f570174de81d6deadcf61ec1f7d8542230399af84` externally.
They do not change that ZIP or establish a complete distribution/source route.
The experiment stays frozen, with no planned maintenance.

## Work completed

[SOURCES.json](SOURCES.json) records original-byte HTTPS copies and SHA-256 for:

- PHP core license files for the eight patch versions named in the archive:
  **5.2.17, 7.4.33, 8.0.30, 8.1.34, 8.2.36, 8.3.37, 8.4.28 and 8.5.13**.
- The PHP acknowledgement, rendered on one line in a separate text file.
- The missing MIT notice for `@nodable/entities` 3.1.0, recovered from its npm
  metadata's upstream commit `ac48e7ea591da372be023a481875c747535812b3`.
- The actual libmbfl and libbcmath LGPL texts from the PHP 8.4.28 source tag.
  These two files are not a full library-notice collection for all eight builds.

Original text is preserved, including upstream whitespace in the PHP 5.2.17
license. Node's aggregate license and the Playground GPL texts are already in
the frozen archive; they have not been replaced by these additional notices.

[MATRIX.json](MATRIX.json) identifies the archive's **16 core WASM binaries**
(Asyncify and JSPI for eight versions) and **42 extension side modules**,
including intl, Xdebug, Redis and memcached. Every recorded binary hash was
checked against the frozen manifest. Only PHP 8.4.28 was executed in the spike;
the other patch versions are disclosed by archive directory names, not new
runtime tests.

## Why these additions do not clear the ZIP for distribution

An external notice/source companion can be a valid distribution arrangement
when it actually satisfies the applicable terms. There is no general rule that
all license files must be inserted into the same ZIP. The missing notices above
were therefore technically recoverable without changing the frozen binary.
They are only part of the requirements for this complete binary matrix.

1. **Corresponding source/build coverage remains unestablished.** The GPL text
   in Playground describes source delivery and the preferred modification form,
   including compilation/installation scripts. The identified package git head
   gives us useful recipes; it does not itself identify all external checkouts
   that produced the shipped cores and side modules. No complete source/build
   companion for those 58 binary artifacts was assembled here.
2. **There is a specific provenance gap, rather than a missing licence URL.**
   The pinned Xdebug recipe shallow-clones moving branches `xdebug_3_1`,
   `xdebug_3_4` or `xdebug_3_5`, then applies patches. The exact external checkout
   used for each shipped Xdebug module is not recorded by the npm package
   identity or established by this review. Redis, memcached/libmemcached and
   intl/ICU add their own source/notice inputs. A PHP 8.4.28 source archive does
   not cover those modules or the other seven PHP versions.
3. **The LGPL route also remains incomplete.** Core PHP includes libmbfl and
   libbcmath; the pinned WASM recipe builds static libiconv 1.17. Corresponding
   library sources/changes and material enabling a modified-library relink need
   an adequate route for the exact combined builds. The earlier Windows PHP
   package/source review is a different profile and cannot establish it.
   LGPL 2.1 allows appropriate source and/or object material; neither object
   files nor a byte-identical rebuild are universally required. This review
   has not shown the available combined materials to be complete.
4. **Other incorporated notices still need coverage.** The extra PHP and MIT
   texts do not certify every extension, static library and its notices. Node's
   license is not an umbrella license for the separate WASM components.

The requirement to close is a checked binary-to-source/patch/build and notice
mapping for the frozen matrix, plus a compliant source/relink delivery method
under the selected applicable terms. Upstream confirmation or adequate
corresponding materials could establish that relationship; installing an SDK
or demanding a reproducible binary is not substituted for the license text.
Any unresolved scope/combination interpretation belongs with the license holder
or qualified adviser. No legal approval is inferred here.

**Outcome:** keep this ZIP private. The source and partial notice companion may
be inspected, but the companion is not a complete redistributable package.
No runtime modification, SDK installation, new build, release or binary upload
was performed in this review. The previous functional evidence remains valid
for its prepared Windows machine; full offline, clean Windows and CRT
independence remain separate unverified checks.

## Primary terms and recipes

- [Exact Playground GPL text, section 3 and source definition](https://github.com/WordPress/wordpress-playground/blob/c9ea18c3a1dc55bff58190cd885e61589fb76fcd/LICENSE)
- [PHP 8.4.28 license, binary notices and acknowledgement](https://github.com/php/php-src/blob/php-8.4.28/LICENSE)
- [PHP 8.4.28 libmbfl terms](https://github.com/php/php-src/blob/php-8.4.28/ext/mbstring/libmbfl/LICENSE)
- [PHP 8.4.28 libbcmath terms](https://github.com/php/php-src/blob/php-8.4.28/ext/bcmath/libbcmath/LICENSE)
- [Pinned WASM Xdebug build and moving-branch selection](https://github.com/WordPress/wordpress-playground/blob/c9ea18c3a1dc55bff58190cd885e61589fb76fcd/packages/php-wasm/compile/shared/xdebug/Dockerfile)
- [Pinned Redis source/build](https://github.com/WordPress/wordpress-playground/blob/c9ea18c3a1dc55bff58190cd885e61589fb76fcd/packages/php-wasm/compile/shared/redis/Dockerfile)
- [Pinned memcached/libmemcached source/build](https://github.com/WordPress/wordpress-playground/blob/c9ea18c3a1dc55bff58190cd885e61589fb76fcd/packages/php-wasm/compile/shared/memcached/Dockerfile)
- [Pinned intl/ICU source/build](https://github.com/WordPress/wordpress-playground/blob/c9ea18c3a1dc55bff58190cd885e61589fb76fcd/packages/php-wasm/compile/shared/intl/Dockerfile)
- [Pinned static libiconv 1.17 recipe](https://github.com/WordPress/wordpress-playground/blob/c9ea18c3a1dc55bff58190cd885e61589fb76fcd/packages/php-wasm/compile/libiconv/Dockerfile)
- [Matching entities MIT notice](https://github.com/nodable/val-parsers/blob/ac48e7ea591da372be023a481875c747535812b3/LICENSE)
