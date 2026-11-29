# Pico revival documentation

An independent, experimental continuation of Pico. English is the primary public
language; Spanish discussion and the existing evaluation demo are intentional.
[Start here](../../README.md) · [Current evidence](STATUS.md) ·
[Single roadmap](../../ROADMAP.md) · [Revival changes](CHANGES.md)

## Use Pico

| Need | Guide |
| --- | --- |
| Install a prepared package | [Quick installation](../../distribution/site/INSTALL.md) |
| Write a page, by hand or with an external agent | [Publishing contract and examples](PUBLISHING.md) |
| Update an existing site and restore it | [Migration and rollback](MIGRATION.md) |
| Convert old date formats | [Date policy](DATES.md) and [practical exercise](DATE-MIGRATION-EXERCISE.md) |
| Configure a real webserver | [Tested Apache/Nginx/proxy profiles and limits](DEPLOYMENT.md) |
| Understand package/runtime changes | [Dependency and parser decisions](DEPENDENCIES.md) |

## Maintain Pico

| Need | Guide |
| --- | --- |
| Build local ZIP/tar and verify source/hashes | [Build and reproducibility](BUILD.md) |
| Contribute or report a reproducible problem | [Contribution guide](../../CONTRIBUTING.md) |
| Report a vulnerability privately | [Fork security policy](../../SECURITY.md) |
| Understand ownership and inherited automation risks | [Maintenance and governance](MAINTENANCE.md) |
| Decide whether an experimental beta is ready | [Beta evidence and unexecuted settings proposal](BETA.md) |
| Find source/archive/browser acceptance commands | [Tests](../../tests/README.md) and [browser checks](../../tests/browser/README.md) |
| Observe first publication by a person | [Observer protocol](user-test/OBSERVER.md), [participant instructions](user-test/PARTICIPANT.txt), [example](user-test/hola.md) |

## Inspect the evidence

[STATUS.md](STATUS.md) is the current commit-bound overview. The dated records
below retain their original scope; a green historical run is not a newer artifact.

- M001: [initial audit](AUDIT.md), [core review](CORE-REVIEW.md),
  [dependency decisions](DEPENDENCIES.md).
- M002: [stabilization and measured sorting](STABILIZATION.md),
  [migration](MIGRATION.md), [metrics](metrics/mission002).
- M003: [validation and beta preparation](MISSION003.md),
  [regression review](M003-REVIEW.md), [metrics](metrics/mission003).
- [All committed metrics](metrics), [revival change record](CHANGES.md),
  [historical upstream changelog](../../CHANGELOG.md),
  [archived upstream README/end-of-life notice](history/UPSTREAM-README.md).

## Repository-owned demonstration

The [Spanish demo sources](../../demo-site/README.md) are an existing Pico site,
not a separate product. The theme reuses local native light/dark CSS. Its proposed
host is not evidence of a live website. [K4-LAB.md](K4-LAB.md) records isolated
container preparation and local CI only; deployment remains a separate decision.
No infrastructure is created by this documentation.
