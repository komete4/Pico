# Legacy Pico plugins: popularity, adoption and Revival candidates

Research snapshot, 3 December 2026. [Issue #46](https://github.com/komete4/Pico/issues/46) tracks the compatibility review. The review led to [bilingual handbook search](https://github.com/komete4/Pico/pull/51) and [paginated tag archives](https://github.com/komete4/Pico/pull/53), both integrated on `revival`. The RSS cookbook comparison remains an option if a site needs a feed.

[Browse the 116-repository CSV](metrics/plugins-2026-12-03/github.csv) · [Download the original workbook in Spanish](metrics/plugins-2026-12-03/Pico_plugins_2026-12-03.xlsx)

## What the sources measure

- **GitHub.** We followed the [original plugin catalogue](https://picocms.org/plugins/) and the [community wiki](https://github.com/picocms/Pico/wiki/Pico-Plugins). The CSV records 116 distinct GitHub repositories with readable star and fork counts. Links to the same repository were deduplicated. Separate implementations retain their own counts. Gists, other forges and unavailable repositories fall outside this sample. Wiki sections describe historical listings. Repositories such as P01contact also serve other CMSs, and collections such as HLSiira/PicoPlugins combine several plugins.
- **Packagist.** We recorded lifetime and rolling 30-day downloads for 11 optional packages with public statistics. Composer can download the same package repeatedly or as a dependency. Pico also supports [manual installation](https://picocms.org/docs/#plugins-for-users). The number of active sites per plugin is unknown.
- **Adoption.** The 13 observations below distinguish a published site report, code in a site repository, a theme or distribution dependency, a user report and an official recipe. Several observations can describe a single site.
- **Compatibility.** This survey measured historical usage. The linked search and tag archive PRs provide the later API 4 and Twig 3 test results for those adaptations. The workbook retains the source links, scope notes and original research tables.

## GitHub interest

These seven repositories had at least 20 stars in the measured sample. The CSV contains the full ranking.

| Repository | Stars | Forks |
| --- | ---: | ---: |
| [gilbitron/Pico-Editor-Plugin](https://github.com/gilbitron/Pico-Editor-Plugin) | 59 | 31 |
| [blocknotes/pico_edit](https://github.com/blocknotes/pico_edit) | 31 | 21 |
| [rewdy/Pico-Pagination](https://github.com/rewdy/Pico-Pagination) | 26 | 12 |
| [PontusHorn/Pico-Tags](https://github.com/PontusHorn/Pico-Tags) | 24 | 9 |
| [ahmet2106/pico-navigation](https://github.com/ahmet2106/pico-navigation) | 21 | 13 |
| [PontusHorn/Pico-Search](https://github.com/PontusHorn/Pico-Search) | 21 | 4 |
| [gilbitron/Pico-RSS-Plugin](https://github.com/gilbitron/Pico-RSS-Plugin) | 20 | 5 |

Gilbitron’s editor and blocknotes’ Pico Edit are separate projects. Similarly, Gilbitron’s RSS plugin (20 stars, 5 forks) and [MattByName’s RssMaker](https://github.com/MattByName/Pico-RssMaker) (7 stars, 4 forks) have distinct histories. [PicoRobots](https://github.com/PhrozenByte/pico-robots) had 8 stars and 1 fork and led the optional Composer sample.

## Composer downloads

| Optional package and source | Lifetime | Last 30 days |
| --- | ---: | ---: |
| [phrozenbyte/pico-robots](https://packagist.org/packages/phrozenbyte/pico-robots/stats) | 860 | 0 |
| [picoauth/picoauth](https://packagist.org/packages/picoauth/picoauth/stats) | 526 | 0 |
| [phrozenbyte/pico-file-prefixes](https://packagist.org/packages/phrozenbyte/pico-file-prefixes/stats) | 295 | 0 |
| [nliautaud/pico-content-editor](https://packagist.org/packages/nliautaud/pico-content-editor/stats) | 187 | 0 |
| [nliautaud/pico-pages-list](https://packagist.org/packages/nliautaud/pico-pages-list/stats) | 184 | 0 |
| [iridescent-dev/pico-toc-plugin](https://packagist.org/packages/iridescent-dev/pico-toc-plugin/stats) | 105 | 0 |
| [iridescent-dev/pico-multilanguage-plugin](https://packagist.org/packages/iridescent-dev/pico-multilanguage-plugin/stats) | 56 | 0 |
| [phrozenbyte/pico-parse-pages-content](https://packagist.org/packages/phrozenbyte/pico-parse-pages-content/stats) | 47 | 1 |
| [phrozenbyte/pico-http-params](https://packagist.org/packages/phrozenbyte/pico-http-params/stats) | 34 | 0 |
| [phrozenbyte/pico-excerpt](https://packagist.org/packages/phrozenbyte/pico-excerpt/stats) | 33 | 0 |
| [navindex/pico-html-formatter](https://packagist.org/packages/navindex/pico-html-formatter/stats) | 6 | 0 |

The official compatibility adapter [PicoDeprecated](https://packagist.org/packages/picocms/pico-deprecated/stats) recorded 33,225 lifetime downloads and 71 in the last 30 days. It is also a dependency of [Pico CMS for Nextcloud](https://github.com/nextcloud/cms_pico/blob/v1.0.21/composer.json), so it is counted separately.

## Documented uses and alternatives

| Extension | What the source establishes | Source |
| --- | --- | --- |
| Search | The author describes filtering search results to match the page language in a Spanish/English site. | [Site report · Praderas](https://blog.praderas.org/blog/reviviendo-praderas-dia-15-capa-ui-multilingue-busqueda-y-footer) |
| PicoRobots | The same author describes an index and two language sitemaps. | [Site report · Praderas](https://blog.praderas.org/blog/reviviendo-praderas-dia-16-sitemap-robots-por-idioma) |
| Search | The theme lists Pico Search as a dependency for its search template. | [Theme documentation · Pikion](https://github.com/SrGMC/pikion#dependencies) |
| Pagination | Its installation guide calls for rewdy’s plugin for the article list. | [Theme documentation · Clean Blog](https://github.com/BesrourMS/clean-blog) |
| Pagination and tags | A user describes combining pagination and tag filters in a blog. | [User report · Pico Pagination](https://github.com/rewdy/Pico-Pagination/issues/10) |
| RssMaker | A feed user asks how to include article images. | [User report · issue 6](https://github.com/MattByName/Pico-RssMaker/issues/6) |
| RssMaker | Another user supplied their feed URL as an example. | [User report · issue 2](https://github.com/MattByName/Pico-RssMaker/issues/2) |
| Pico Edit | The Dockerfile explicitly installs blocknotes’ editor. | [Docker distribution](https://github.com/guillaumeprevost/docker-picocms/blob/9864ec33865bbb7bf8e29a953c8d44473bf97ecc/Dockerfile) |
| RSS via Twig | A feed page and a theme template provide a historical alternative to a plugin. | [Official cookbook](https://picocms.org/cookbook/#rss-feed-generation) |
| Cutter and TwigGetUrl | A tester described both errors on their own site and a successful rollback. | [Revival migration report](https://github.com/komete4/Pico/issues/37) |
| Tags | The pinned personal blog revision includes Pontus Horn’s plugin. | [Site repository · brilovescoding](https://github.com/brilovescoding/personal-site-blog/blob/258c7b3c04958762d149dc905497b4742c96c7cd/plugins/PicoTags.php) |
| Tags | The pinned site revision includes a copy of the same plugin. | [Site repository · Praderas](https://github.com/laanito/praderasblog/blob/0d253c5fa8d3f87b44f58844202036164b596b06/plugins/PicoTags.php) |
| RSS by Gilbitron | The blog repository includes Gilbitron’s implementation. | [Site repository · HeartCode](https://github.com/hcode/blog.heartcode.sg/blob/57b09bbd0460d47aec713ccac0dbb3a9764af4b1/plugins/pico_rss/pico_rss.php) |

## What to test

| Candidate | Reason and first trial |
| --- | --- |
| Pico Search | The handbook supplies a real EN/ES collection. Search for a term in titles and body text in each language. Check matching results, empty results and exclusion of private pages. |
| Pico Tags and Pico Pagination | Tags adds a candidate with documented use in two site repositories. In a dated blog fixture, open a tag with enough articles for two pages. Follow next/previous and check that the tag, ordering and public page set stay consistent. |
| RSS | Try the cookbook's `feed.md` and `feed.twig` on Revival. Check the content type, dated item selection, absolute links and actual reader parsing. Compare with RssMaker if there is a gap. |
| Pico Pages List | Compare its filtering and tree output with [CabrOS navigation](../../themes/cabros/navigation.twig). Identify a missing capability before proposing an adaptation. |
| Browser-based editors | Historical star counts suggest interest. Revisit as a separate product decision if site owners request server-side content editing. |

Record the original revision, licence, test fixture, runtime and observed result for each trial in #46. [#43](https://github.com/komete4/Pico/issues/43) tracks PicoRobots, [#44](https://github.com/komete4/Pico/issues/44) tracks the editorial `llms.txt` guide, and [#45](https://github.com/komete4/Pico/issues/45) tracks the two plugins from the migration report.
