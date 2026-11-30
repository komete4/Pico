# Security policy — independent revival

## Supported Versions

The `revival` line in komete4/Pico is experimental and has no stable release yet.
Its tested runtime matrix is PHP 8.3, 8.4 and 8.5, with current security patches.
Historical branches are preserved for reference and have not been modernized.
This policy applies to this independent fork only; it makes no upstream support
or official succession claim.

On 2026-11-30 the owner selected `revival` as the default branch and enabled
Issues; both settings were read back. This is the fork's default-branch policy.
The preserved historical `master` contact and response promise do not apply to
this fork. See the [maintenance record](https://github.com/komete4/Pico/blob/revival/docs/revival/MAINTENANCE.md)
for remaining repository protection and intake verification.

## Reporting a Vulnerability

Report suspected vulnerabilities privately to this fork's maintainer using
[GitHub private vulnerability reporting](https://github.com/komete4/Pico/security/advisories/new).
This fork-owned route was rechecked on 2026-11-30: private reporting is enabled
and the public Security page shows this fork's policy and report button. No
report was submitted as part of verification. Public Issues are for ordinary
bugs and testing feedback, never vulnerability reports.
Include the affected commit/package, PHP and server versions, configuration,
reproduction steps and impact. Do not include live credentials or publish an
unresolved exploit in a public issue. Do not direct fork-specific reports to
the original authors. There is no promised response SLA.

Pico assumes trusted Markdown authors, Twig themes, PHP plugins and local
configuration. It is not an HTML sanitizer or a tenant isolation boundary.
Use an explicit public `base_url`, deny HTTP access to private files, keep code
read-only for the server, and keep secrets/drafts outside the public site tree.
See [deployment guidance](https://github.com/komete4/Pico/blob/revival/docs/revival/DEPLOYMENT.md) for the tested profiles.
