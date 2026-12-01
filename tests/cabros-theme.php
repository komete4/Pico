<?php

declare(strict_types=1);

// Real Pico/Twig/Markdown acceptance; fixtures contain public synthetic data only. MIT.
require dirname(__DIR__) . '/vendor/autoload.php';
error_reporting(E_ALL);
set_error_handler(static function (int $severity, string $message, string $file, int $line): void {
    throw new ErrorException($message, 0, $severity, $file, $line);
});

$repository = str_replace('\\', '/', dirname(__DIR__));
$fixture = str_replace('\\', '/', sys_get_temp_dir()) . '/pico-cabros-' . bin2hex(random_bytes(6));
mkdir($fixture . '/config', 0700, true);
mkdir($fixture . '/plugins', 0700, true);
mkdir($fixture . '/content', 0700, true);
$checks = 0;
$failures = [];

function cabrosCheck(bool $condition, string $label): void
{
    global $checks;
    $checks++;
    if (!$condition) {
        throw new RuntimeException($label);
    }
}

function cabrosCase(string $label, callable $test): void
{
    global $failures;
    try {
        $test();
    } catch (Throwable $error) {
        $failures[] = $label . ': ' . get_class($error) . ': ' . $error->getMessage();
    }
}

function cabrosRender(string $contentDirectory, string $route, array $config = []): array
{
    global $repository, $fixture;
    $_SERVER['QUERY_STRING'] = $route;
    $_SERVER['SCRIPT_NAME'] = '/journal/index.php';
    $_SERVER['REQUEST_URI'] = '/journal/';
    $_SERVER['SERVER_PROTOCOL'] = 'HTTP/1.1';
    // Each render represents a fresh request. Match Pico's explicit status-line API;
    // PHP 8.5 diagnoses mixing it with the http_response_code($code) setter.
    header('HTTP/1.1 200 OK');
    $pico = new Pico($fixture, 'config/', 'plugins/', $repository . '/themes/', false);
    $pico->setConfig($config + [
        'base_url' => 'http://localhost/journal/',
        'rewrite_url' => false,
        'theme' => 'cabros',
        'debug' => false,
        'content_dir' => $contentDirectory . '/',
        'themes_url' => 'http://localhost/journal/themes/',
        'assets_url' => 'http://localhost/journal/assets/',
        'site_title' => 'Pico acceptance',
        'language' => 'es',
        'date_format' => 'php:Y-m-d',
    ]);
    $html = $pico->run();
    $document = new DOMDocument();
    $previous = libxml_use_internal_errors(true);
    $document->loadHTML('<?xml encoding="utf-8" ?>' . $html);
    libxml_clear_errors();
    libxml_use_internal_errors($previous);
    return [$pico, $html, new DOMXPath($document)];
}

function cabrosNavigation(Pico $pico, DOMXPath $xpath): void
{
    $ids = [];
    foreach ($xpath->query('//*[@id]') as $element) {
        $ids[] = $element->getAttribute('id');
    }
    cabrosCheck(!in_array('', $ids, true) && count($ids) === count(array_unique($ids)),
        'Rendered desktop/mobile navigation retains unique nonempty HTML IDs');

    $header = $xpath->query('//header[@id="site-navigation" and @tabindex="-1"]');
    cabrosCheck($header->length === 1, 'One focusable header is the navigation target');
    $bar = $xpath->query('.//*[contains(concat(" ", normalize-space(@class), " "), " header-bar ")]', $header->item(0));
    cabrosCheck($bar->length === 1, 'One header bar contains the primary controls');
    cabrosCheck($xpath->query('.//a[contains(concat(" ", normalize-space(@class), " "), " brand ")]', $bar->item(0))->length === 1,
        'The brand is in the header bar');
    $config = $pico->getConfig();
    $meta = $pico->getFileMeta();
    // Match Twig's default for YAML values without treating the string '0' as empty.
    $withDefault = static fn($value, $fallback) => in_array($value, ['', false, null, []], true) ? $fallback : $value;
    $locale = $withDefault($meta['Language'] ?? null, $withDefault($config['language'] ?? null, 'en'));
    $cabros = $config['cabros'] ?? [];
    $labels = $withDefault($cabros['locales'][$locale] ?? null, $cabros);
    $pages = $pico->getPages();
    $expectedPrimary = [];
    foreach ($labels['top_links'] ?? [] as $link) {
        $target = $pages[$link['page'] ?? ''] ?? null;
        if ($target && !$target['hidden']) {
            $expectedPrimary[] = $target['url'];
        }
    }
    $primary = $xpath->query('.//nav[contains(concat(" ", normalize-space(@class), " "), " top-nav ")]', $bar->item(0));
    cabrosCheck($primary->length === ($expectedPrimary ? 1 : 0),
        'Primary navigation exists only when effective labels resolve visible page links');
    if ($expectedPrimary) {
        cabrosCheck(trim($primary->item(0)->getAttribute('aria-label')) !== '', 'Primary navigation is named');
        $actualPrimary = [];
        foreach ($xpath->query('.//a', $primary->item(0)) as $link) {
            $actualPrimary[] = $link->getAttribute('href');
        }
        cabrosCheck($actualPrimary === $expectedPrimary, 'Primary navigation retains exactly the configured visible destinations');
    }
    $switches = $xpath->query('//nav[contains(concat(" ", normalize-space(@class), " "), " language-switch ")]');
    cabrosCheck($switches->length <= 1, 'Language navigation is not duplicated with the directory');
    cabrosCheck($xpath->query('.//nav[contains(concat(" ", normalize-space(@class), " "), " language-switch ")]',
        $bar->item(0))->length === $switches->length, 'Any language switch remains in the header bar');

    $menus = $xpath->query('.//details[contains(concat(" ", normalize-space(@class), " "), " site-menu ")]', $header->item(0));
    cabrosCheck($menus->length === 1, 'One native header menu contains the mobile directory');
    $menu = $menus->item(0);
    cabrosCheck(!$menu->hasAttribute('open'), 'The header menu starts closed even on the current page');
    cabrosCheck($xpath->query('./summary[normalize-space(.)!=""]', $menu)->length === 1,
        'The native header menu has one named summary');
    $mobile = $xpath->query('./summary/following-sibling::*[1][self::nav and contains(concat(" ", normalize-space(@class), " "), " menu-directory ") and normalize-space(@aria-label)!=""]', $menu);
    cabrosCheck($mobile->length === 1, 'A named menu directory immediately follows the summary');
    $mobileTree = $xpath->query('.//ul[contains(concat(" ", normalize-space(@class), " "), " tree ")]', $mobile->item(0));
    cabrosCheck($mobileTree->length === 1, 'The header menu contains one complete directory tree');

    $home = $xpath->query('//body[contains(concat(" ", normalize-space(@class), " "), " home ")]')->length === 1;
    if ($home) {
        cabrosCheck($xpath->query('//aside')->length === 0, 'Editorial home has no documentation sidebar');
    } else {
        $sidebar = $xpath->query('//aside[@id="page-directory" and contains(concat(" ", normalize-space(@class), " "), " directory ")]');
        cabrosCheck($sidebar->length === 1, 'Documentation has one separate page directory');
        $desktopTree = $xpath->query('.//nav[normalize-space(@aria-label)!=""]//ul[contains(concat(" ", normalize-space(@class), " "), " tree ")]', $sidebar->item(0));
        cabrosCheck($desktopTree->length === 1, 'The documentation sidebar contains one named directory tree');
        $links = static function (DOMNode $tree) use ($xpath): array {
            $result = [];
            foreach ($xpath->query('.//a', $tree) as $link) {
                $result[] = [$link->getAttribute('href'), trim($link->textContent), $link->getAttribute('aria-current')];
            }
            return $result;
        };
        cabrosCheck($links($mobileTree->item(0)) === $links($desktopTree->item(0)),
            'Header and desktop directories preserve the same links, order and current markers');
    }
}

function cabrosCommon(Pico $pico, string $html, DOMXPath $xpath): void
{
    cabrosCheck($pico->getThemeApiVersion() === 4, 'Theme uses API 4');
    cabrosCheck($xpath->query('//main')->length === 1, 'One main landmark');
    cabrosCheck($xpath->query('//main//h1')->length === 1, 'Exactly one content h1');
    cabrosCheck($xpath->query('//title')->length === 1, 'Document title exists');
    cabrosCheck($xpath->query('//html[@lang and string-length(@lang)>0]')->length === 1, 'Document language exists');
    cabrosCheck($xpath->query('//a[@href="#content" and contains(concat(" ", normalize-space(@class), " "), " skip-link ")]')->length === 1,
        'Skip link targets main content');
    cabrosCheck($xpath->query('//main[@id="content" and @tabindex="-1"]')->length === 1, 'Skip target can receive focus');
    cabrosNavigation($pico, $xpath);
    $accessibleContent = str_replace('<table>', '<table tabindex="0">', (string) $pico->getFileContent());
    cabrosCheck(str_contains($html, $accessibleContent),
        'Full trusted Markdown HTML is retained, with only generated table keyboard focus added');
    cabrosCheck($xpath->query('//script|//*[@onload or @onclick or @onerror]')->length === 0,
        'Theme adds no JavaScript');
    cabrosCheck($xpath->query('//link[@rel="stylesheet"]')->length === 1, 'One independent theme stylesheet');
    foreach ($xpath->query('//link[@rel="stylesheet"]/@href|//img/@src|//iframe/@src|//script/@src') as $attribute) {
        cabrosCheck(!preg_match('~^(?:https?:)?//(?!localhost(?:/|:))~i', $attribute->nodeValue),
            'No external rendering resource: ' . $attribute->nodeValue);
    }
}

try {
    $manual = [];
    $files = new RecursiveIteratorIterator(new RecursiveDirectoryIterator($repository . '/demo-site/content',
        FilesystemIterator::SKIP_DOTS));
    foreach ($files as $file) {
        if ($file->getExtension() === 'md') {
            $id = substr(str_replace('\\', '/', $file->getPathname()), strlen($repository . '/demo-site/content/'), -3);
            $manual[] = $id;
        }
    }
    sort($manual);
    $routeContract = json_decode(file_get_contents($repository . '/docs/revival/i18n-routes.json'), true, 512, JSON_THROW_ON_ERROR);
    $mappedPages = array_unique(array_merge(array_column($routeContract['routes'], 'en'),
        array_column($routeContract['routes'], 'es'), ['en/404']));
    cabrosCase('complete real manual', static function () use ($manual, $mappedPages): void {
        cabrosCheck(count($manual) === count($mappedPages), 'The acceptance corpus contains every mapped EN/ES page and localized error');
    });
    foreach ($manual as $id) {
        cabrosCase('manual ' . $id, static function () use ($repository, $id): void {
            [$pico, $html, $xpath] = cabrosRender($repository . '/demo-site/content', $id === 'index' ? '' : $id);
            cabrosCommon($pico, $html, $xpath);
            $is404 = basename($id) === '404';
            cabrosCheck($pico->is404Content() === $is404, 'Only the error document is a 404');
            cabrosCheck(http_response_code() === ($is404 ? 404 : 200), 'Expected HTTP status');
            if (!$is404) {
                $canonical = $xpath->query('//link[@rel="canonical"]/@href');
                cabrosCheck($canonical->length === 1, 'One canonical for real content');
                cabrosCheck($canonical->item(0)->nodeValue === $pico->getCurrentPage()['url'],
                    'Canonical uses the routed real page URL');
                $current = $xpath->query('//nav//a[@aria-current="page"]');
                cabrosCheck($current->length >= 1, 'Current page is identified in navigation');
                foreach ($current as $link) {
                    cabrosCheck($link->getAttribute('href') === $pico->getCurrentPage()['url'],
                        'Every current marker points at this page');
                }
            }
        });
    }

    cabrosCase('bilingual header controls', static function () use ($repository): void {
        [$pico, $html, $xpath] = cabrosRender($repository . '/demo-site/content', '', [
            'cabros' => [
                'languages' => [
                    'en' => ['name' => 'English', 'home' => 'index'],
                    'es' => ['name' => 'Español', 'home' => 'es'],
                ],
                'top_links' => [
                    ['page' => 'aprender/index', 'label' => 'Manual'],
                    ['page' => 'proyecto', 'label' => 'Proyecto'],
                    ['page' => 'missing-primary-destination', 'label' => 'Must be omitted'],
                ],
            ],
        ]);
        cabrosCommon($pico, $html, $xpath);
        cabrosCheck($xpath->query('//nav[contains(concat(" ", normalize-space(@class), " "), " language-switch ")]')->length === 1,
            'Configured languages produce one switch in the shared header bar');
    });

    $documents = [
        'index' => "---\nTitle: Home\n---\n# A small site\n\nPublic demonstration.\n",
        '0' => "---\nTitle: Zero page\n---\n# A real zero page\n",
        'article' => "---\nTitle: 'Title <svg onload=alert(1)> & text'\n"
            . "Description: 'Description \" onload=alert(1) <img src=x>'\n"
            . "Author: 'Writer <script>alert(1)</script>'\nDate: 2026-11-30\n---\n"
            . "# An article\n\n<strong>Trusted author HTML.</strong>\n\n"
            . "| Column | Value |\n| --- | --- |\n| Example | 42 |\n\n```php\necho '<x>';\n```\n",
        'author-only' => "---\nTitle: Author only\nAuthor: Example writer\n---\n# Author without date\n",
        'author-zero' => "---\nTitle: Zero author\nAuthor: '0'\n---\n# Explicit author zero\n",
        'display-zero' => "---\nTitle: Zero display\nFormatted Date: '0'\n---\n# Explicit display zero\n",
        'minimal' => "# No optional metadata\n\nA single Markdown file.\n",
        'translated' => "---\nTitle: Translated\nLanguage: fr\nRobots: noindex, follow\n---\n# Bonjour\n",
        'editorial' => "---\nTitle: Your website is a folder.\nTemplate: home\nKicker: 01 / Independent publishing\n"
            . "Deck: Write Markdown. Keep your files. Publish.\nStats:\n  - label: Libraries\n    value: '07'\n"
            . "Links:\n  - page: article\n    label: Read an article\n---\nA public editorial introduction.\n",
        '404' => "---\nTitle: Missing\nRobots: index, follow\n---\n# Page not found\n",
        '_draft' => "---\nTitle: PRIVATE_NAV_SENTINEL\n---\n# Hidden draft\n",
        'guide/index' => "---\nTitle: Guide\n---\n# Guide\n",
        'guide/deep/index' => "---\nTitle: Deep section\n---\n# Deep section\n",
        'guide/deep/chapter' => "---\nTitle: Third-level chapter\n---\n# Third level\n",
        'missing-parent/nested/chapter' => "---\nTitle: Inferred parent chapter\n---\n# Inferred parents\n",
    ];
    foreach ($documents as $id => $markdown) {
        $destination = $fixture . '/content/' . $id . '.md';
        if (!is_dir(dirname($destination))) {
            mkdir(dirname($destination), 0700, true);
        }
        file_put_contents($destination, $markdown);
    }

    cabrosCase('escaping and trusted content', static function () use ($fixture): void {
        [$pico, $html, $xpath] = cabrosRender($fixture . '/content', 'article', [
            'site_title' => 'Site <svg onload=alert(1)>',
            'language' => 'es" onload="alert(1)',
        ]);
        cabrosCommon($pico, $html, $xpath);
        cabrosCheck($xpath->query('//svg|//script|//*[@onload]')->length === 0, 'Metadata cannot become HTML or attributes');
        cabrosCheck(str_contains($xpath->query('//title')->item(0)->textContent, 'Title <svg onload=alert(1)>'),
            'Escaped title retains its literal value');
        cabrosCheck($xpath->query('//meta[@name="description"]/@content')->item(0)->nodeValue
            === $pico->getFileMeta()['description'], 'Description is safely preserved');
        cabrosCheck(str_contains($xpath->query('//main')->item(0)->textContent, 'Writer <script>alert(1)</script>'),
            'Author is visible and escaped');
        cabrosCheck($xpath->query('//main//strong')->length === 1, 'Author-controlled content keeps its existing HTML trust boundary');
        cabrosCheck($xpath->query('//main//time[@datetime]')->length === 1, 'Provided date has machine-readable time');
        cabrosCheck($xpath->query('//main//table')->length === 1 && $xpath->query('//main//pre/code')->length === 1,
            'Real Markdown tables and fenced code render');
        cabrosCheck($xpath->query('//main//table[@tabindex="0"]')->length === 1,
            'Generated Markdown table is keyboard focusable without scripts');
        cabrosCheck(!str_contains($html, 'PRIVATE_NAV_SENTINEL'), 'Hidden pages are absent from every navigation');
    });

    cabrosCase('author without date', static function () use ($fixture): void {
        [, , $xpath] = cabrosRender($fixture . '/content', 'author-only');
        cabrosCheck(str_contains($xpath->query('//main')->item(0)->textContent, 'Example writer'),
            'An author does not depend on a date');
        cabrosCheck($xpath->query('//main//time')->length === 0, 'No invented date');
    });

    cabrosCase('zero page metadata', static function () use ($fixture): void {
        [$pico, , $xpath] = cabrosRender($fixture . '/content', '0');
        cabrosCheck($pico->getCurrentPage()['id'] === '0' && !$pico->is404Content()
            && http_response_code() === 200, 'Zero is a real page ID');
        $canonical = $xpath->query('//link[@rel="canonical"]/@href');
        cabrosCheck($canonical->length === 1 && $canonical->item(0)->nodeValue === $pico->getPageUrl('0'),
            'The zero page keeps its canonical URL');
        cabrosCheck($xpath->query('//meta[@name="robots"]')->length === 0, 'The zero page is not marked noindex');
        cabrosCheck($xpath->query('//main/div[contains(@class,"page-heading")]/p[contains(@class,"eyebrow")]')
            ->item(0)->textContent === '0', 'The zero page is not labelled 404');
    });

    cabrosCase('explicit author zero', static function () use ($fixture): void {
        [$pico, , $xpath] = cabrosRender($fixture . '/content', 'author-zero');
        cabrosCheck($pico->getFileMeta()['author'] === '0', 'Core preserves the explicit author string zero');
        cabrosCheck($xpath->query('//main//p[contains(@class,"page-meta")]/span[text()="0"]')->length === 1,
            'The explicit author zero is visible');
        $author = $xpath->query('//meta[@name="author"]/@content');
        cabrosCheck($author->length === 1 && $author->item(0)->nodeValue === '0',
            'The explicit author zero survives in head metadata');
    });

    cabrosCase('explicit formatted zero', static function () use ($fixture): void {
        [$pico, , $xpath] = cabrosRender($fixture . '/content', 'display-zero');
        cabrosCheck($pico->getFileMeta()['date_formatted'] === '0', 'Core preserves the explicit display string zero');
        $display = $xpath->query('//main/div[contains(@class,"page-heading")]/p[contains(@class,"page-meta")]');
        cabrosCheck($display->length === 1 && trim($display->item(0)->textContent) === '0',
            'The explicit formatted zero is visible');
        cabrosCheck($xpath->query('//main//time')->length === 0, 'A display override without a timestamp invents no time');
    });

    cabrosCase('no frontmatter', static function () use ($fixture): void {
        [$pico, $html, $xpath] = cabrosRender($fixture . '/content', 'minimal');
        cabrosCommon($pico, $html, $xpath);
        cabrosCheck($xpath->query('//main//time')->length === 0, 'No invented time on a minimal page');
        cabrosCheck($xpath->query('//meta[@name="description" or @name="author"]')->length === 0,
            'No invented optional description or author');
    });

    cabrosCase('per-page language and robots', static function () use ($fixture): void {
        [, , $xpath] = cabrosRender($fixture . '/content', 'translated');
        cabrosCheck($xpath->query('//html/@lang')->item(0)->nodeValue === 'fr', 'Language metadata overrides site language');
        cabrosCheck($xpath->query('//meta[@name="robots"]/@content')->item(0)->nodeValue === 'noindex, follow',
            'Real-page indexation metadata survives');
    });

    cabrosCase('explicit editorial home', static function () use ($fixture): void {
        [$pico, $html, $xpath] = cabrosRender($fixture . '/content', 'editorial');
        cabrosCommon($pico, $html, $xpath);
        cabrosCheck($xpath->query('//body[contains(concat(" ", normalize-space(@class), " "), " home ")]')->length === 1,
            'Explicit home template activates the editorial layout');
        cabrosCheck($xpath->query('//main//h1')->item(0)->textContent === 'Your website is a folder.',
            'Editorial title uses supplied content');
        cabrosCheck(str_contains($xpath->query('//main')->item(0)->textContent, '07'), 'Supplied editorial statistic appears');
        cabrosCheck($xpath->query('//main//a[@href="http://localhost/journal/?article"]')->length === 1,
            'Featured page uses the real routed page URL');
    });

    foreach (['not-a-real-page', '404', '_draft'] as $route) {
        cabrosCase('404 ' . $route, static function () use ($fixture, $route): void {
            [$pico, $html, $xpath] = cabrosRender($fixture . '/content', $route);
            cabrosCommon($pico, $html, $xpath);
            cabrosCheck($pico->is404Content() && http_response_code() === 404, 'Core returns a real 404');
            cabrosCheck($xpath->query('//link[@rel="canonical"]')->length === 0, 'No canonical for an error route');
            cabrosCheck($xpath->query('//nav//a[@aria-current="page"]')->length === 0, 'No current page fabricated for an error route');
            $robots = $xpath->query('//meta[@name="robots"]/@content');
            cabrosCheck($robots->length === 1 && str_contains($robots->item(0)->nodeValue, 'noindex'),
                'An error stays noindex even if its content asks for index');
        });
    }

    foreach (['guide/deep/chapter', 'missing-parent/nested/chapter'] as $route) {
        cabrosCase('recursive navigation ' . $route, static function () use ($fixture, $route): void {
            [$pico, $html, $xpath] = cabrosRender($fixture . '/content', $route);
            cabrosCommon($pico, $html, $xpath);
            $current = $xpath->query('//nav//a[@aria-current="page"]');
            cabrosCheck($current->length >= 1, 'Third-level current page is reachable');
            foreach ($current as $link) {
                cabrosCheck($link->getAttribute('href') === $pico->getPageUrl($route)
                    && str_starts_with($link->getAttribute('href'), 'http://localhost/journal/'),
                    'Navigation respects a subdirectory and query routing');
            }
            $directoryCurrent = $xpath->query('//nav[contains(concat(" ", normalize-space(@class), " "), " menu-directory ")]//a[@aria-current="page"]'
                . '|//aside[@id="page-directory"]//nav//a[@aria-current="page"]');
            cabrosCheck($directoryCurrent->length === 2, 'Both directory copies retain the third-level current page');
            foreach ($directoryCurrent as $link) {
                cabrosCheck($xpath->query('ancestor::ul', $link)->length >= 2, 'Tree hierarchy survives rendering');
            }
        });
    }
} finally {
    $files = new RecursiveIteratorIterator(new RecursiveDirectoryIterator($fixture,
        FilesystemIterator::SKIP_DOTS), RecursiveIteratorIterator::CHILD_FIRST);
    foreach ($files as $file) {
        $file->isDir() ? rmdir($file->getPathname()) : unlink($file->getPathname());
    }
    rmdir($fixture);
    restore_error_handler();
}

foreach ($failures as $failure) {
    fwrite(STDERR, 'FAIL ' . $failure . "\n");
}
echo $checks . ' CabrOS checks; ' . count($manual) . ' real manual pages; ' . count($failures) . " failures\n";
exit($failures ? 1 : 0);
