---
Title: Project
Description: History, licensing, limits and ways to participate in the independent Pico revival.
Language: en
Translations:
  en: "en/project"
  es: "proyecto"
---

# Small by choice.

Pico is a file-based CMS. We want to preserve a small, understandable engine
that publishes Markdown with few surrounding pieces.

## History and authorship

Pico was created by **Gilbert Pellegrom** and developed by **Daniel Rudolf**
and the Pico community. Their contributions and history are preserved. The
code keeps its **MIT** license and libraries retain their own licenses.

The work in `komete4/Pico` is an independent revival. We are not the official
successors and claim no ownership of the original project. The upstream
end-of-development notice is preserved in context in the repository; it is
not a security guarantee for this revival.

## What belongs to the product

- Markdown files with YAML metadata.
- A PHP engine with seven verified libraries.
- Twig themes and optional extensions through existing interfaces.

There is no database, mandatory administration panel, account system or AI
service. This demonstration adds neither a site generator nor a client app.

## How to participate

The [revival repository](https://github.com/komete4/Pico/tree/revival) contains
the roadmap, changes and contributor instructions. The main public
documentation is English; this handbook offers English and Spanish pages
for learning and evaluating a real installation. Its
[history](%base_url%?en/history) separates original versions from the fork's work.

Read [how to contribute](https://github.com/komete4/Pico/blob/revival/CONTRIBUTING.md)
before preparing a change. The [fork's public Issues](https://github.com/komete4/Pico/issues)
are enabled and `revival` is the default branch, as verified on 30 November
2026. Revival PRs target `revival`. Do not send fork-specific problems to the
original authors. M005 verified the form chooser and private security channel;
branch protection remains a proposal.

For suspected vulnerabilities, follow this branch's
[security policy](https://github.com/komete4/Pico/blob/revival/SECURITY.md) and
the [fork's private channel](https://github.com/komete4/Pico/security/advisories/new).
Do not publish keys, personal data or real-site information in a reproduction.
We promise no response time.

## A report that lets someone reproduce the failure

Save the ZIP name, its hash and the commit in its manifest. Record PHP, server,
theme and plugins, the requested route, what you expected and what you saw.
Reduce the example to a page and configuration without private data. Include
the private log message only if it helps and you have reviewed it.
[Troubleshooting](%base_url%?en/maintain/troubleshooting) helps isolate
configuration, content and server behavior before attributing a problem to
the core.

To improve the handbook, identify the page and exact sentence. If you propose
code, prepare a branch from `revival`, a bounded change and its verification.
Historical `master` is preserved without this revival's corrections.
Contributing does not create a support schedule or authorize deployment.

## Before calling it a beta

We need passing tests, a reproducible package, clear instructions, an observed
installation and a verified way back. The site has been observed accessible
at `https://pico.gks.es/`; publishing a beta remains an explicit decision,
separate from that observation.

The owner edited `?hola`, but its Markdown is absent from this repository.
That observation does not identify the deployed commit, package hash or PHP
version. Nor does it constitute a documented beginner session or complete
R16; we do not invent its content or translation.

The [single roadmap](https://github.com/komete4/Pico/blob/revival/ROADMAP.md)
orders the work. [Current status](https://github.com/komete4/Pico/blob/revival/docs/revival/STATUS.md)
separates measured results from the human trial and outstanding gates.

R11 retains the real-site pilot; R16 the observed beginner trial. R18 addresses
compatibility and continuation commitments; R19 the publication decision;
R20 a sustainable cadence. This overview explains those topics, but their
statuses live only in the roadmap. Your first technical session will be
recorded with your prior experience and will not automatically complete
those requirements.

[Try publishing](%base_url%?en/publish) · [Read the journal](%base_url%?en/journal)
