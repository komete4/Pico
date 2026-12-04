# Pico documentation

[Home](../../README.md) · [Status](STATUS.md) · [Roadmap](../../ROADMAP.md) ·
[Changes](CHANGES.md)

Start with the handbook to build a site. Use the development section if you
want to build, test or maintain Pico itself.

## Handbook · Use Pico

| I want to… | Start here |
| --- | --- |
| Install Pico | [Quick installation](../../distribution/site/INSTALL.md) |
| Install the bilingual handbook | [English instructions](../../demo-site/INSTALL.md) · [Instrucciones en español](../../demo-site/INSTALAR.md) · [Package history](MANUAL.md) |
| Create my first page | [Publishing with files](PUBLISHING.md) |
| Organize pages, links and images | [Paths and metadata](PUBLISHING.md#paths-and-metadata) |
| Publish with an external AI agent | [A bounded agent request](PUBLISHING.md#a-bounded-agent-request) |
| Configure a webserver | [Deployment protection](DEPLOYMENT.md) |
| Update or restore an existing site | [Migration and rollback](MIGRATION.md) |
| Convert old date formats | [Date policy](DATES.md) · [Practice](DATE-MIGRATION-EXERCISE.md) |
| Explore a site made with Pico | [Public handbook](https://pico.gks.es/) · [Fuentes del manual](../../demo-site/README.md) |

The [experimental beta](https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1)
includes native and bilingual website packages for PHP 8.3–8.5 with DOM and mbstring.
The native package includes its runtime dependencies. The [English](https://pico.gks.es/)
and [Spanish](https://pico.gks.es/?es) handbook editions cover installation and publishing.
Since the beta, `revival` has gained [bilingual search](../../plugins/PicoSearch/README.md),
[tag archives and pagination](TAGS-PAGINATION.md) and an [optional sitemap](../../plugins/PicoRobots/README.md).

## Development · Maintain Pico

| I want to… | Start here |
| --- | --- |
| Build and verify a package | [Build and reproducibility](BUILD.md) |
| Understand libraries and compatibility | [Dependency decisions](DEPENDENCIES.md) |
| Run the tests | [Core and archive tests](../../tests/README.md) · [Browser checks](../../tests/browser/README.md) |
| Contribute a fix or improvement | [Contribution guide](../../CONTRIBUTING.md) |
| Report a vulnerability privately | [Security policy](../../SECURITY.md) |
| Review ownership and maintenance | [Governance and workflow boundaries](MAINTENANCE.md) |
| Review the published beta | [Downloads](https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1) · [Publication record](BETA.md) |
| Observe a first publication session | [Observer protocol](user-test/OBSERVER.md) · [Participant kit](user-test/PARTICIPANT.txt) · [Example](user-test/hola.md) |
| Prepare an isolated lab deployment | [K4 LAB plan](K4-LAB.md) (not deployed) |

## Evidence and history

[STATUS](STATUS.md) is the commit-bound overview; [ROADMAP](../../ROADMAP.md)
is the only ordered backlog. [CHANGES](CHANGES.md) records integrated work,
not public releases.

- M001: [audit](AUDIT.md), [core review](CORE-REVIEW.md), [dependencies](DEPENDENCIES.md).
- M002: [stabilization](STABILIZATION.md), [migration](MIGRATION.md),
  [metrics](metrics/mission002).
- M003: [validation and beta preparation](MISSION003.md),
  [regression review](M003-REVIEW.md), [metrics](metrics/mission003).
- M004/M005 optional theme: [CabrOS delivery](CABROS.md),
  [independent corrections](CABROS-VALIDATION.md#m005-independent-review-and-reconciliation),
  [design system](CABROS-DESIGN.md) and [reference provenance](cabros-references.md).
- The [change record](CHANGES.md) lists the December integrations and the
  [current status](STATUS.md) links to the evidence. The [manual acceptance record](MANUAL.md)
  preserves the measurements for the earlier Spanish handbook.
- [All committed metrics](metrics), [historical changelog](../../CHANGELOG.md),
  [archived upstream README and end-of-life notice](history/UPSTREAM-README.md).

Dated evidence retains its original scope: green tests for an earlier commit
do not establish a later artifact. No official handover, production acceptance
or stable support is implied by this documentation.
