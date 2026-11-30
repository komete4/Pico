# CabrOS: editorial design system

`themes/cabros/` is an optional API 4 theme. It uses native Twig and CSS, system
fonts and the engine's page tree. It does not replace the native theme in
`distribution/site/themes/default/`. The [reference review](cabros-references.md)
records which existing CabrOS, FOCO and FOCUS sources informed the work.

## A publishing identity

CabrOS transfers the references' precision, contrast and clear information
hierarchy into an editorial layout. Its identity comes from strong sans-serif
headings, a compact wordmark, monospace metadata and fine rules. White space and
alignment organise content without decorating each paragraph with a card.

The ordinary page remains an article. The explicit home template adds optional
editorial metadata, supplied metrics and featured links. A documentation site
uses the same typography with a hierarchical directory. Mobile puts the reading
content first and provides a header link to that directory.

The opening CSS variables are the customisation surface: colour pairs, system
font stacks, reading and display sizes, spacing, border, reading width and grid.
The adjacent dark media query provides matching colours. See the
[theme guide](../../themes/cabros/README.md) for installation and exact token
names. Keep text, focus and code contrast when customising both modes.

## Comparison with the current native theme

| Aspect | Current native theme | Optional CabrOS theme |
| --- | --- | --- |
| Identity | Warm neutral background, earthy accent, circular mark and serif main heading. | Black/white editorial identity, compact wordmark, strong sans-serif headings and fine rules. |
| Page structure | Single reading column with a flat header link list. | Directory and reading columns on wide screens; content-first arrangement on narrow screens. |
| Long documentation | All visible pages share the header navigation. | Hierarchical directory follows Pico's real tree and indicates the current page. |
| Home | Enlarged first heading on the index page. | Explicit optional home template with supplied editorial metadata. |
| Technical content | Native CSS for code and responsive tables. | Shared contrast tokens, square technical surfaces, table hierarchy and contained widths. |
| Appearance | CSS system preference. | CSS system preference, with the same zero-script baseline. |
| Runtime | Twig, CSS and installed system fonts. | Twig, CSS and installed system fonts; no additional runtime dependency. |

The new directory and home composition require more template/CSS source than the
flat native layout. The benefit is navigation for a real handbook and a distinct
editorial home, not an added runtime or visual framework. Measured size and
executed validation belong to the delivery report. This comparison describes
source behaviour; it does not claim exhaustive browser or assistive-technology
coverage.

## Separate proposal: persistent sun/moon selection

The inspected Maia control has real state and persistence. Pico's initial theme
provides automatic system appearance and no decorative toggle. A later optional
enhancement could offer **System / Light / Dark** using a small local script,
accessible controls and non-sensitive local storage. It should:

- Keep system preference and all reading/navigation functional when JavaScript
  is unavailable or storage access fails.
- Apply a stored preference before the first paint without requiring a remote
  asset, loosening policy or changing the engine.
- Retain a System option and react to device changes only when that option is
  selected.
- Expose the current choice through accessible names and state; sun/moon symbols
  alone are insufficient.
- Add its bytes and behaviour explicitly to the optional theme's measurements
  and acceptance tests before adoption.

This proposal is not implemented by the initial theme. It needs a separate,
reviewable enhancement rather than a control that promises persistence it cannot
provide.
