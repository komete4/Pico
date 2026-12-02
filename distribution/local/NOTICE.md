# Pico Local lightweight: components and notices

This original download contains Pico and the local launcher/downloader source,
not PHP, Microsoft CRT, Node or WebAssembly binaries. It is an experimental
wrapper from the independent `komete4/Pico` fork, not an official succession
announcement from the original Pico project.

Pico and the launcher/router/packaging code are provided under the MIT license.
The original Pico copyright and full permission notice are preserved in
`LICENSE.md` and `web/LICENSE.md`. Keep those notices with copies.

The unchanged native web includes seven libraries with their original notices:

| Component | License | Included notice |
| --- | --- | --- |
| Parsedown | MIT | `web/vendor/erusev/parsedown/LICENSE.txt` |
| Parsedown Extra | MIT | `web/vendor/erusev/parsedown-extra/LICENSE.txt` |
| Symfony YAML | MIT | `web/vendor/symfony/yaml/LICENSE` |
| Symfony deprecation contracts | MIT | `web/vendor/symfony/deprecation-contracts/LICENSE` |
| Symfony ctype polyfill | MIT | `web/vendor/symfony/polyfill-ctype/LICENSE` |
| Symfony mbstring polyfill | MIT | `web/vendor/symfony/polyfill-mbstring/LICENSE` |
| Twig | BSD-3-Clause | `web/vendor/twig/twig/LICENSE` |

Composer's generated autoloader retains `web/vendor/composer/LICENSE` (MIT).
`web/sbom.cdx.json` and `web/build-manifest.json` describe the native web's
dependencies and provenance. The outer `manifest.json` hashes this local kit.

On first use the user obtains the pinned PHP archive directly from its official
HTTPS origin. The downloader checks the complete archive and selected-file
SHA-256 values before running PHP, and preserves its four upstream notices in
`runtime/php`. This does not relicense PHP or its incorporated libraries.
The compatible Microsoft runtime is an existing system prerequisite; Pico
neither distributes nor installs it in this lightweight download.

These notice/permission statements apply to the original unprepared ZIP.
Redistributing a folder after PHP has been downloaded is a different binary
redistribution and needs its own license review. Back up or move `web` as your
website; keep runtime files outside a public hosting document root.
