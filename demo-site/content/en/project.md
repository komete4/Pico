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

This website runs **Pico Revival**, the independent, experimental fork developed
in [komete4/Pico](https://github.com/komete4/Pico). We are exploring whether a
website made from ordinary files is still useful for publishing today. Try it
with a small personal site, journal or project page and tell us what worked,
what was confusing and whether you would keep using it.

**[Explore the fork](https://github.com/komete4/Pico)** ·
**[Try the public beta](https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1)** ·
**[Share your testing experience](https://github.com/komete4/Pico/issues/new/choose)**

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
are the place for this revival's reproducible problems. PRs target `revival`.
Use its forms and do not send fork-specific problems to the original authors.
Maintenance status and repository decisions are kept in the project's status
documentation.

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

## Trying the public beta

[0.1.0-beta.1](https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1) includes the native starter, the bilingual website and checksums for both downloads. Follow the [installation guide](%base_url%?en/install) to choose a package and verify its SHA-256. The [journal](%base_url%?en/journal) records subsequent work on the development branch.

The [single roadmap](https://github.com/komete4/Pico/blob/revival/ROADMAP.md)
and [current status](https://github.com/komete4/Pico/blob/revival/docs/revival/STATUS.md)
record the work and its checks. The beta is for evaluation on a separate copy;
automated checks do not replace independent installation and publishing
experiences. If something fails, use the reporting guidance above. First
impressions about the handbook or publishing workflow are welcome too.

## Part of GKS

At [GKS](https://gks.es/) we try tools for publishing and conversation on our own
services: Pico for websites, a BBS for conversations that remain available, and
IRC for live chat. We also explore clients such as The Lounge. We want to learn
what people find useful today and what we can keep running with reasonable effort.

You can [share a project or experience in the BBS](https://bbs.gks.es/) or
[talk on IRC](https://irc.gks.es/). Use this fork's GitHub Issues for Pico bug
reports and testing results so they stay with the code.

[Try publishing](%base_url%?en/publish) · [Read the journal](%base_url%?en/journal)
