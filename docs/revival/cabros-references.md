# CabrOS for Pico: references and decisions

Read-only inspection on 30 November 2026, WIN11-WORK. The review covered design
styles, components and documentation. It used no task records, customer data,
account details, orders or screenshots from private applications. Reference
projects were neither modified nor added as dependencies.

## Verified sources

| Reference | Local source and revision | Design evidence |
| --- | --- | --- |
| CabrOS | Repository `C:/Users/komet/Documents/Maia`; local ref `origin/codex/1148-cabros-global`, commit `5a6f1ab731b992b229ffe29ef167facb10985efc`; file `web/maia-panel/app/cabros.css` | Neutral surfaces, `#161616` text, white and grey, 2 px corners, no shadows, black header with a grid. |
| FOCO | Same repository; local ref `origin/ui/foco-958-cabros-visual`, commit `c6853c0591b1b660763d664cb5a5588e84308b36`; file `web/maia-panel/components/focus-task-editor.tsx` | Black header, uppercase monospace labels, fine dividers, one/two-column grid, history presented as divided rows, equivalent light/dark surfaces. |
| Later MAIA FOCUS / CabrOS | Same repository; local ref `origin/codex/958-focus-acceptance-20261128`, commit `9877091c0b04016ebecedb2f5f0dec7e4de0863d`; files `web/maia-panel/app/cabros.css`, `components/area-focus-summary.tsx`, `components/panel-theme-selector.tsx` and `components/panel-theme-provider.tsx` | 1 px outlines, square surfaces, weight-750 headings with negative tracking, quiet metadata and dates, current navigation state, sun/moon appearance controls with accessible names. |
| Maia typography | Local main working tree at commit `35655ba4a61996f9ad4299c10447448d8c538d5d`; file `web/maia-panel/app/globals.css` | `Segoe UI`, `Helvetica Neue`, Arial; `Cascadia Code`, `SFMono-Regular`, Consolas for code and metadata. No font download required. |
| Documented evolution | Earlier `origin/codex/1148-cabros-global` ref above; file `docs/design/MAIA_DESIGN_SYSTEM_2026-10-10.md` | Readable hierarchy, 4/8/12/16/24/32 px spacing, light/dark parity, visible focus, semantic tables and contained mobile scrolling. This earlier direction includes radii and colours that this mission does not adopt. |
| Cabral.es | `C:/Users/komet/Documents/ChatGPT/Cabral.es` | Existing directory, repository without commits or a configured remote, and no implemented website to inspect. No visual design is attributed to this empty source. |

Git objects were read directly without changing branches or fetching additional
content. Ref names identify locally available evidence; they do not establish
deployment or final owner approval.

## Translating the references into a content website

- Keep white, black and neutral greys. Carry CabrOS precision into publishing
  without importing an administrative application shell.
- Establish identity through contrast and typography: a compact wordmark, strong
  headings, brief labels and a constrained reading width.
- Use fine lines, deliberate alignment and measured space. Separate sections with
  space or a divider without turning every block into a card.
- Reserve monospace for code, numbering and metadata. Labels should orient the
  reader; metrics must come from supplied content.
- Give home, article and documentation pages distinct compositions within one
  language. Hierarchical navigation and current-page indication serve a long
  handbook better than repeated marketing headers.
- Constrain tables, code and images to their container. A technical block must
  not make the whole page scroll horizontally.
- Keep controls functional, named and keyboard accessible. Maia's appearance
  selector uses application state and persistence; copying only its buttons into
  a template without mandatory JavaScript would create a false affordance.

Decorative grids and gradients found in some historical headers are not carried
over: Pico's specific direction calls for clean surfaces. Large radii, sage
accents and shadows from the earlier dossier are also excluded. The continuity
lies in precision, contrast, structure and typography, without sharing code or
infrastructure.

## Evidence boundary

These are code and documentation references, not authenticated production views
of Maia. Delivery screenshots must show only Pico running with public or
synthetic content. Final identity approval and any replacement of the primary
theme remain decisions for the owner.
