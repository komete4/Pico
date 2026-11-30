# Pico Lab · English and Spanish manual

This is a real project website written in Markdown and rendered by Pico, not
another product or a static-site generator. The API 4 Lab theme uses the native
stylesheet, page metadata and ordinary HTML navigation. It needs no product
JavaScript, remote font or external visual service.

## Read or install it

- [English installation guide](INSTALL.md) · [Spanish installation guide](INSTALAR.md).
- English home: `/`; Spanish home: `?es`.
- English manual sections: `?en/learn`, `?en/reference`, `?en/maintain` and
  `?en/examples`; the original Spanish chapter routes are retained.
- [Documentation index](../docs/revival/README.md), [current evidence](../docs/revival/STATUS.md)
  and the single [roadmap](../ROADMAP.md) describe the independent recovery.

The complete sources live in `content/`. English translations are in `content/en/`
except for the English home/error pages. Shipped pages declare `Language` and
their real `Translations` counterparts. The Spanish home has moved from the
root to `?es`; the existing Spanish chapter IDs and body fragments remain.
[The route contract](../docs/revival/BILINGUAL.md) records the exact mapping.

These are theme metadata conventions, carried through Pico's existing metadata:

| Field | Meaning in the bilingual Lab/CabrOS themes |
| --- | --- |
| `Language: en` or `Language: es` | The page's real language, used for labels and language navigation. |
| `Translations` | A map from language codes to existing Pico page IDs, without `.md`; it names authored counterparts rather than translating a body. |

For example, the English YAML lesson pairs `en: en/learn/yaml` with
`es: aprender/yaml` inside `Translations`. Do not add a counterpart until its
file exists. These fields do not make Pico's core a multilingual platform or
create a translation service.

`language: es` remains the fallback for unmarked owner content. The owner's
`?hola` file is absent from the repository: this work neither replaces it nor
invents its source or an English translation. Tutorial `hello.md` snippets are
examples for a reader to create, not additional shipped pages.

## Packages and identity

[The separate manual builder](../docs/revival/MANUAL.md) prepares
`pico-lab-manual.zip` from a verified native candidate. It preserves the engine,
seven locked runtime libraries, original/third-party notices and default CSS,
then adds the versioned demo and records hashes. The native starter remains
a separate minimal option. The installed manual copy starts with
`https://example.com/` and query routes; set its real URL before use.

`config/config.yml` retains the proposed M003 address `https://pico.gks.es/`
with rewriting enabled. A public website has been observed there, but its
source commit, artifact hash and PHP version are unknown. Neither that address
nor the source configuration identifies a frozen local package, proves who
deployed it or authorizes a live change. Local copies need their own loopback URL.

Earlier package/browser/container measurements keep their recorded source
identities; they do not automatically apply to translated files or a later
commit. No beta, stable release, public tag or deployment is declared by this
translation. Preserve the archive's actual manifests and `SHA256SUMS`.

## Editing and maintenance

Use a copy: replace the native starter's content/configuration deliberately,
add `themes/lab` and local `assets`, and retain `themes/default` for shared CSS.
Keep manifests outside the document root as instructed. Do not overwrite an
original site or candidate archive merely to prepare a preview.

The theme groups visible documentation with native HTML details/summary. It
uses real page pairs for language navigation and SEO, and displays existing
date metadata without inventing timestamps. These are theme/content concerns;
the core has no translation service or AI runtime.

Human beginner/pilot, actual browser zoom/editor and assistive-technology
observations remain distinct from automated HTTP/browser checks. A reported
technical first installation is not automatically a nontechnical trial or
completion of R16. Issues are enabled and `revival` is the default branch;
use the fork's [contribution guide](../CONTRIBUTING.md) and
[private security policy](../SECURITY.md), not historical upstream support routes.

Site text and the Lab theme are MIT-licensed with the repository. Original Pico
and third-party credit remain part of the installation. This manual does not
create a second roadmap, maintenance promise or authorization to deploy.
