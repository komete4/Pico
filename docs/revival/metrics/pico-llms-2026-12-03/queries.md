# Pico Lab llms.txt receipt · 3 December 2026

Issue [#44](https://github.com/komete4/Pico/issues/44). This records a bounded
discovery experiment, not an SEO score or a guarantee about other assistants.

## Input and HTTP checks

The single editorial [llms.txt](../../../../cabros-demo/manual/llms.txt) is
1,328 bytes of UTF-8 Markdown, SHA-256
`55362eb6d84c17f60b535453d1f6b38137fb2707b230c6460fac48abf560eb2b`.
It names the independent fork and public beta, without copying installation
procedures from the maintained guides.

The initial Windows PHP 8.4.28 check built an editorial ZIP from the unchanged
published native beta (`1c9f353265ce14dcf42542e1afa43c612c9d66a1`, archive
SHA-256 `d7b859648a19dc108c164652e0559ae23f7468f5bb223bb1d54b7a75d726f811`).
Only the separate editorial overlay adds this file. The actual unpacked ZIP
served `/llms.txt` with HTTP **200**, `text/plain` and exactly those bytes. A
separate native installation without it returned HTTP **404**, `text/plain`,
`Not found`. No native engine/default-theme bytes changed; the editorial ZIP
was byte-reproducible on a second build.

All five index links were fetched by HTTPS on 3 December 2026. Each returned
HTTP 200 without changing its final URL. The four guides declared the listed
HTML language and the exact linked canonical URL:

| Resource | URL | Language |
| --- | --- | --- |
| Install | <https://pico.gks.es/?en%2Finstall> | `en` |
| First page | <https://pico.gks.es/?en%2Flearn%2Ffirst-page> | `en` |
| Instalar | <https://pico.gks.es/?instalar> | `es` |
| Primera página | <https://pico.gks.es/?aprender%2Fprimera-pagina> | `es` |
| Public beta | <https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1> | Release page |

GitHub also identified the release as a prerelease with the prepared native,
website, Compose and checksum assets. The index does not point to a source ZIP
as an installation package. The automated
[editorial-package regression](../../../../tests/editorial-package.py) checks
the four guide links against its actual local copy, including language and
canonical, without adding an external-network dependency to CI.

## Fresh assistant sessions

Two new projectless Codex chats were created outside the Pico workspace, each
with one initial user turn and no earlier Pico conversation. Both explicitly
confirmed that they had received no prior Pico context and read no project
files. Each received only its question, the initial URL
`http://127.0.0.1:8144/llms.txt`, and the instruction to answer from that index
and links followed from it, cite its guides and not read workspace files or
prior context. The initial URL served the exact index from the built ZIP;
its links led to the maintained public guides above. This local URL does not
claim that the public site has deployed the file.

| Exact question | Response language | Primary guide found and cited | Outcome |
| --- | --- | --- | --- |
| ¿Cómo instalo la beta pública de Pico? | Spanish | [Guía completa de instalación](https://pico.gks.es/?instalar) | Identified beta `0.1.0-beta.1`, the prepared native/website ZIPs and checksum, and distinguished the hosting and Docker paths. |
| How do I publish my first Markdown page? | English | [First-page guide](https://pico.gks.es/?en%2Flearn%2Ffirst-page) | Explained editing the installed content folder, Markdown/UTF-8, refreshing, query/rewrite routes and persistence without a publish button. |

The Spanish answer also cited the
[release](https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1),
the [maintained Spanish Docker installer guide](https://github.com/komete4/Pico/blob/revival/docs/revival/UN-COMANDO.md)
followed from installation, and the release's `SHA256SUMS` and
`delivery-manifest.json`. The English answer also cited the
[English installation guide](https://pico.gks.es/?en%2Finstall) if Pico was not
installed yet, and [Files and routes](https://pico.gks.es/?en/learn/files-and-routes)
followed from the first-page guide. Neither answer switched to the wrong-language
guide or offered GitHub's source archive as the prepared installable. Both
final clean-chat queries met these discovery/citation criteria without changing
the index. We did not execute the assistants' generated commands or treat their
answers as replacement installation instructions.

Earlier worker answers were excluded after the workers disclosed inherited
M006 context despite the requested non-inherited setup. A read-only ephemeral
CLI harness also failed to fetch the loopback URL due to its tool policy and
was excluded as a harness failure. The two fresh chats above replaced those
attempts; only their observed answers are reported in the table. Web-tool
attempts to open query URLs also failed, after which the chats fetched the
exact URLs successfully by HTTP. These are tool limits, not index changes.

## Reproduce / repetir

Build the editorial copy using the existing `scripts/build-lab.py --theme
cabros --editorial` workflow, then run `tests/editorial-package.py` with that
ZIP and its native input ZIP. Serve the extracted `pico/` directory with the
loopback `scripts/preview.php` router. Give each new assistant only the index
URL and one exact question above, then record its actual citations and language.
See the commands in the existing beta-preparation workflow; no new builder or
runtime dependency is required.

Se probaron dos sesiones nuevas, no una prueba con principiantes ni todos los
asistentes. El índice solo forma parte del paquete editorial. No se desplegó
en `pico.gks.es`, no se publicó otro ZIP y la #46 queda fuera de este encargo.
