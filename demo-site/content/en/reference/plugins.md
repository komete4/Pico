---
Title: Plugins and compatibility
Description: When Pico needs a plugin, how API 4 works and the limits of historical extensions.
Language: en
Translations:
  en: "en/reference/plugins"
  es: "referencia/plugins"
---

# Extend for a reason.

A plugin is PHP code that participates in Pico's events. It can change data,
templates or output. A site of pages, images and links does not need one: the
native package already contains what publishing requires. Before adding a
plugin, write down the specific problem it solves and how you will verify
that it still works after an upgrade.

A plugin executes code with the PHP process's permissions. Review its source,
license, maintenance and dependencies before copying it. A Markdown article
does not need that capability. Having no administration panel does not reduce
the power of an extension you install yourself.

## Extensions available on `revival`

These optional API 4 extensions were added after the [0.1.0-beta.1 release](https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1). Choose a plugin for the job and follow its installation guide in a copy of your site.

| What you want to publish | Plugin and first step |
| --- | --- |
| A search page in each handbook language | [Pico Search](https://github.com/komete4/Pico/blob/revival/plugins/PicoSearch/README.md) includes English and Spanish example pages and a form that works without JavaScript. |
| A list of posts on one topic | [Pico Tags](https://github.com/komete4/Pico/blob/revival/plugins/PicoTags/README.md) matches the archive’s `Filter` against each post’s `Tags`. |
| Next and previous links in a long list | [Pagination](https://github.com/komete4/Pico/blob/revival/plugins/Pagination/README.md) divides the ordered list you give it. For a tag archive, [filter first, then paginate](https://github.com/komete4/Pico/blob/revival/plugins/Pagination/examples/archive.twig) so the reader stays on the same topic. |
| A sitemap that follows your Markdown edits | [PicoRobots](https://github.com/komete4/Pico/blob/revival/plugins/PicoRobots/README.md) generates XML from public pages. Check its server routing and the [SEO guide](%base_url%?en/reference/seo). |

Tags and Pagination also work independently. Use Tags alone for a short topic list or Pagination alone for a complete blog index.

## How Pico finds them

Local loading recognizes `plugins/Name.php` or `plugins/Name/Name.php`. The class
and file must correspond to the plugin. Composer can register extensions
separately; a local plugin does not simply replace one already registered by
Composer. The minimal native installation does not include the historical
Composer installer or require Composer on the hosting server.

Current implementations use `PicoPluginInterface`, usually through
`AbstractPicoPlugin`, and declare `API_VERSION = 4`.
[DummyPlugin.php](https://github.com/komete4/Pico/blob/revival/plugins/DummyPlugin.php)
documents the actual events and their signatures. It is a development template,
disabled by default, rather than a collection of features to enable at random.

For example, this teaching plugin modifies a variable passed to the theme:

```php
<?php
declare(strict_types=1);

class MyMotto extends AbstractPicoPlugin
{
    public const API_VERSION = 4;
    protected $enabled = false;

    public function onPageRendering(string &$templateName, array &$twigVariables): void
    {
        $twigVariables['plugin_motto'] = 'Publish with files.';
    }
}
```

To try it in a copy, save it as `plugins/MyMotto.php`, configure
`MyMotto.enabled: true` and add `{{ plugin_motto }}` to the template. Removing
that template line and the plugin reverses the exercise. For a fixed motto,
`config.motto` is simpler: this example teaches the mechanism, not a requirement
of the handbook.

Events can receive data by reference; preserve the types and signature in the
current template. If a plugin needs new metadata keys, register them in
`onMetaHeaders`. A custom key being available to a theme does not replace the
registration contract for plugins.

## Historical components need their own profile

The historical API 3 theme and PicoDeprecated have been tested in a separate
composition pinned by commits. They are not included in the native ZIP. Copying
a PicoDeprecated directory does not, by itself, prepare its autoloader: the
[repository's migration guide](https://github.com/komete4/Pico/blob/revival/docs/revival/MIGRATION.md)
explains that profile.

Do not change `api_version: 3` to `4` to bypass an error: the number declares a
contract rather than adapting the code. Nor should you conclude that every
2.x plugin works because one representative migration passed. Review each
with its real PHP version, dependencies and routes. Separate PHP endpoints
are outside the minimal profile, which allows only `index.php` to execute
directly over HTTP.

## Before accepting an extension

Record its name and version, save the previous copy and test the home page,
nested pages, 404s, metadata and content affected by the extension. Check for
unexpected external assets or JavaScript if you want to keep the site free of
them. The native package's manifest no longer describes your entire
installation after you add external code: retain your extensions' inventory
and licenses too.
