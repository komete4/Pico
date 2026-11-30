# EN/ES route contract · issue #17

Prepared before implementation against `bad311bc`. Existing Spanish chapter IDs and body fragments stay; only the root deliberately becomes English, with its Spanish home preserved at `?es`. IDs in the JSON are exact Pico page IDs; URLs below use the normal directory-index alias.

| Previous Spanish URL | Preserved Spanish URL | English counterpart |
| --- | --- | --- |
| `/` | `?es` | `/` |
| `?404` | `?es/404` | `?404` |
| `?cuaderno` | `?cuaderno` | `?en/journal` |
| `?historia` | `?historia` | `?en/history` |
| `?instalar` | `?instalar` | `?en/install` |
| `?proyecto` | `?proyecto` | `?en/project` |
| `?publicar` | `?publicar` | `?en/publish` |
| `?que-es-pico` | `?que-es-pico` | `?en/what-is-pico` |
| `?aprender` | `?aprender` | `?en/learn` |
| `?aprender/archivos-y-rutas` | `?aprender/archivos-y-rutas` | `?en/learn/files-and-routes` |
| `?aprender/markdown` | `?aprender/markdown` | `?en/learn/markdown` |
| `?aprender/metadatos-y-fechas` | `?aprender/metadatos-y-fechas` | `?en/learn/metadata-and-dates` |
| `?aprender/primera-pagina` | `?aprender/primera-pagina` | `?en/learn/first-page` |
| `?aprender/yaml` | `?aprender/yaml` | `?en/learn/yaml` |
| `?cuidar` | `?cuidar` | `?en/maintain` |
| `?cuidar/copias-y-migracion` | `?cuidar/copias-y-migracion` | `?en/maintain/backups-and-migration` |
| `?cuidar/diagnostico` | `?cuidar/diagnostico` | `?en/maintain/troubleshooting` |
| `?cuidar/publicar-con-agentes` | `?cuidar/publicar-con-agentes` | `?en/maintain/publish-with-agents` |
| `?cuidar/seguridad` | `?cuidar/seguridad` | `?en/maintain/security` |
| `?ejemplos` | `?ejemplos` | `?en/examples` |
| `?ejemplos/diario` | `?ejemplos/diario` | `?en/examples/journal` |
| `?ejemplos/proyecto` | `?ejemplos/proyecto` | `?en/examples/project` |
| `?ejemplos/recursos` | `?ejemplos/recursos` | `?en/examples/resources` |
| `?referencia` | `?referencia` | `?en/reference` |
| `?referencia/configuracion` | `?referencia/configuracion` | `?en/reference/configuration` |
| `?referencia/plugins` | `?referencia/plugins` | `?en/reference/plugins` |
| `?referencia/rendimiento` | `?referencia/rendimiento` | `?en/reference/performance` |
| `?referencia/seo` | `?referencia/seo` | `?en/reference/seo` |
| `?referencia/temas-twig` | `?referencia/temas-twig` | `?en/reference/themes-twig` |

`?hola` is owner-authored, not a versioned source: never replace or invent its Markdown. Keep the site fallback `language: es` for unmarked owner content; every shipped page declares `Language`. A page without a pair retains its own canonical; its language switch names the destination home and emits no invented hreflang.

Unknown unprefixed paths use English 404; `?es/...` and `?en/...` use existing nearest-directory 404 files, with correct 404 HTTP status. Error pages have no canonical/hreflang. `x-default` points to the English counterpart of each real translated page.

Query, rewritten and percent-encoded nested routes are acceptance cases. This contract does not authorize rewriting the live server or overwriting its content.

The loopback PHP router accepts encoded separators; the protected Apache profile
deliberately rejects `%2F` in a rewritten path with HTTP 404. Generated rewritten
links use normal `/` separators. Real-container checks verify both the normal
Spanish/English paths and encoded nested query URLs return 200 with the correct
language/canonical, while the encoded-slash path remains rejected. Do not weaken
Apache's policy to make it behave like the development router.

The [frozen evidence](metrics/mission006/candidates.json) records 512 HTTP and
1,512 no-JavaScript browser cases for the complete lab/CabrOS manual, plus 281
HTTP and 876 browser cases for the full editorial overlay. These checks cover
all supplied pairs, language menus, localized errors, incomplete owner metadata,
fragments, assets, keyboard focus and the defined CSS viewports. They do not
establish real zoom, human usability or assistive-technology acceptance.
