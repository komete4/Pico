# Pico Tags + Pico Pagination: isolated diagnostic pilot

Recipe for [#46](https://github.com/komete4/Pico/issues/46), based on the
validated `revival` merge
[`47356b5`](https://github.com/komete4/Pico/commit/47356b562b1efcf1bc63eee04beb5ff61c496f51).
This is a compatibility experiment, **not an installable port**. It does not
change core, install plugins in a distribution, deploy a site or publish a ZIP.

## Original sources and notices

| Component | Pinned revision | Original notice |
| --- | --- | --- |
| [Pico Tags](https://github.com/PontusHorn/Pico-Tags/tree/197b50dd3cea5fe2174381f377afcf7774f4ec32) | `197b50dd3cea5fe2174381f377afcf7774f4ec32` | [MIT LICENSE](https://github.com/PontusHorn/Pico-Tags/blob/197b50dd3cea5fe2174381f377afcf7774f4ec32/LICENSE), copyright 2015 Pontus Horn af Rantzien. |
| [Pico Pagination](https://github.com/rewdy/Pico-Pagination/tree/1d15849f4946c62490f25c3b33a3069ddc0d5649) | `1d15849f4946c62490f25c3b33a3069ddc0d5649`, version 1.7 | Andrew Meyer; [PHP header declares MIT](https://github.com/rewdy/Pico-Pagination/blob/1d15849f4946c62490f25c3b33a3069ddc0d5649/10-Pagination.php). No standalone LICENSE/COPYING or complete notice was found in that pinned repository tree. |

The recipe fetches the original files from these pinned upstream URLs and
verifies their SHA-256 before making local diagnostic copies. It preserves
the PHP attribution headers and Tags' exact license. Upstream plugin source
files are not vendored in this branch; it makes no new redistribution decision.
The Pagination header declaration is not confused with Tags' separate LICENSE.

## Oracle and controls

The blog fixture has seven `alpha` posts and four `beta` posts. Unique dates
interleave the two topics in this descending order:

```text
A1, B1, A2, B2, A3, A4, B3, A5, B4, A6, A7
```

With a limit of five, `alpha` alone must have two pages: `A1..A5`, then
`A6,A7`. The complete dated blog has three pages: 5+5+1. A forward traversal
must contain all seven alpha IDs once, no beta IDs, and preserve date order.
Returning is checked separately against the original first-page IDs; revisiting
that page is not incorrectly counted as a duplicate forward entry.

The controls distinguish a plain Pico blog, unmodified legacy plugins,
individual plugins with mechanical API 4/Twig 3 adjustments, and their
combination. Diagnostic adjustments are recorded; they do not repair
Pagination's counting, slicing or generated next/previous links.

Static tag archives use the documented `Filter` frontmatter. `?tag=` is not
silently treated as a Pico Tags feature: its upstream dynamic-tag example
filters manually in a template. The combined fixture uses
`paged_pages|apply_tag_filter`; a separate probe checks whether the documented
`paginate` filter suggested in the Tags README is actually provided by Pagination.

The browser follows the plugin's original links unchanged, with JavaScript
disabled. The report separates successful completion of the experiment from
correctness of the tag/pagination contract. HTTP probes that manually preserve
the archive path are labelled diagnostics, not successful generated navigation.

## Measured result · 3 December 2026

The final run completed 42 HTTP probes across eight control profiles and two
Chromium journeys without JavaScript, query and rewrite. PHP was 8.4.28;
Node v24.19.0, Playwright 1.65.1 and Chromium 159.0.8154.6 were observed on the
Windows development host. No clean-machine or production claim is made.

- Unmodified Tags and Pagination each return 500 on this API 4 installation
  without PicoDeprecated. Logs confirm the older-API rejection specifically.
- With the recorded mechanical compatibility changes, Tags selects all seven
  alpha and all four beta posts correctly; Pagination alone preserves all
  eleven globally dated posts, ordered, in 5+5+1.
- Combined, alpha page one contains A1,A2,A3. The generated next link opens the
  root's page two: A4,B3,A5,B4,A6, with no tag filter. Previous returns to the
  global first page, not the original alpha archive.
- The counter 1→2→1, relative date order and absence of forward duplicates
  survive. Tag retention, membership and totals fail: A7 is missing from the
  expected two-page traversal, beta
  entries leak and the total is three pages instead of two.
- A manually context-preserving second-page request still produces A4,A5,A6
  and total three. This independently demonstrates counting/slicing before
  filtering. The `paginate` probe fails specifically as an unknown Twig filter.

**Decision:** adapt Tags' API/Twig/metadata integration; Pagination also needs
pagination over the already filtered collection and archive-aware canonical
links. No such functional port was implemented in this pilot. Both HTTP and
browser contract flags are false; experiment completion is not a green
compatibility result. Input archive, native core and native theme stayed intact.

## Reproduce / repetir

Requirements: compatible PHP with DOM/mbstring, Python, and the locked
[development-only browser tools](../browser/README.md). No Docker, database,
admin panel or server access is used by this pilot.

The measured native input comes from the PHP 8.4 artifact of
[the integrated Search CI](https://github.com/komete4/Pico/actions/runs/47131714967),
not a new release. Its source is `47356b5`, SHA-256:
`5de2495c8433ea669f61dbb5fff679db31aa8681859e6267feb5836bf3ead7c7`.
Download that artifact, or run the existing native builder in a separate clean
checkout of **exactly `47356b5`**. The recipe checks that manifest source: a ZIP
built at this pilot branch's later commit is deliberately rejected. Record the
actual SHA-256 when rebuilding the same baseline with another toolchain.

```text
python tests/pilots/tags-pagination.py --archive /path/to/pico-revival-candidate.zip --sha256 ACTUAL_SHA256 --php php --browser --output artifacts/tags-pagination.json
```

The script uses newly allocated temporary copies and a loopback-only server.
It records revisions, original/diagnostic hashes, HTTP outcomes, ordered IDs,
next/previous URLs, browser versions and the input's identity. It does not
modify the input archive. Browser summaries and screenshots use the output
prefix. See the [frozen measured receipt](../../docs/revival/metrics/pico-tags-pagination-2026-12-03/windows-preview.json).

El ensayo no es un puerto listo para instalar. Distingue originales de copias
diagnósticas y registra fallos reales de navegación, sin arreglarlos para
presentar un resultado verde. No constituye una prueba humana, de tecnología
de asistencia ni de Apache/Nginx/K4. Los paquetes publicados permanecen intactos.
