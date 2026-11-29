<?php
declare(strict_types=1);

require dirname(__DIR__) . '/vendor/autoload.php';
error_reporting(E_ALL);
set_error_handler(function (int $severity, string $message, string $file, int $line): void {
    throw new ErrorException($message, 0, $severity, $file, $line);
});

class DiscoveryProbe extends AbstractPicoPlugin
{
    public const API_VERSION = 4;
    public $seen = [];
    public $override = false;

    public function onSinglePageLoading(string $id, ?bool &$skipFile): void
    {
        $this->seen[$id] = $skipFile;
        if ($this->override && ($id === 'section')) {
            $skipFile = false;
        }
        if ($this->override && ($id === 'force-drop')) {
            $skipFile = true;
        }
    }
}

function discoveryEquals($expected, $actual, string $label): void
{
    if ($expected !== $actual) {
        throw new RuntimeException($label . ': expected ' . var_export($expected, true)
            . ', got ' . var_export($actual, true));
    }
}

$root = str_replace('\\', '/', sys_get_temp_dir()) . '/pico-discovery-' . bin2hex(random_bytes(6));
foreach (['config', 'plugins', 'themes/default', 'content/section', 'content/_private', 'content/deep/404'] as $directory) {
    mkdir($root . '/' . $directory, 0777, true);
}
file_put_contents($root . '/themes/default/pico-theme.yml', "api_version: 4\n");
file_put_contents($root . '/themes/default/index.twig',
    '{% for page in pages %}{% if not page.hidden %}{{ page.id }}|{{ page.title }};{% endif %}{% endfor %}');
$titles = [
    'index' => 'Home',
    'section' => 'Conflicting leaf',
    'section/index' => 'Section index',
    'section/page' => 'Nested page',
    'force-drop' => 'Optional page',
    '_draft' => 'Private draft',
    '_private/index' => 'Private section',
    '404' => 'Root error',
    'section/404' => 'Section error',
    'deep/404' => 'Deep error',
    'deep/404/index' => 'Index inside numeric error-named directory',
];
foreach ($titles as $id => $title) {
    file_put_contents($root . '/content/' . $id . '.md', "---\nTitle: $title\n---\n# $title\n");
}

$digests = [];
try {
    foreach ([false, true] as $override) {
        $_SERVER['QUERY_STRING'] = '';
        $pico = new Pico($root, 'config/', 'plugins/', 'themes/', false);
        $pico->setConfig(['base_url' => 'http://localhost/', 'rewrite_url' => false,
            'debug' => false, 'content_dir' => 'content/']);
        $probe = $pico->loadPlugin(DiscoveryProbe::class);
        $probe->override = $override;
        $html = $pico->run();
        $pages = $pico->getPages();

        $expected = ['index', 'deep/404/index', 'section/index', 'section/page', '_draft', '_private/index'];
        array_splice($expected, 2, 0, [$override ? 'section' : 'force-drop']);
        $actualIds = array_keys($pages);
        sort($expected);
        sort($actualIds);
        discoveryEquals($expected, $actualIds, 'complete page list, including hidden pages');
        discoveryEquals(true, $probe->seen['section'], 'conflict passed to plugin as true');
        discoveryEquals(null, $probe->seen['section/page'], 'normal page passed to plugin as null');
        discoveryEquals(null, $probe->seen['force-drop'], 'plugin can explicitly drop a normal page');
        discoveryEquals([], array_values(array_intersect(['404', 'section/404', 'deep/404'], array_keys($probe->seen))),
            'error files skipped before events');
        discoveryEquals('section/index', $pico->getPageTree()['/']['section']['page']['id'], 'index wins tree conflict');
        discoveryEquals(true, (bool) $pages['_draft']['hidden'], 'hidden filename retained as hidden page');
        discoveryEquals(true, (bool) $pages['_private/index']['hidden'], 'hidden directory retained as hidden page');
        discoveryEquals(false, strpos($html, 'Private') !== false, 'hidden pages absent from rendered navigation');
        discoveryEquals('Nested page', $pico->getPageTree()['section']['section/page']['page']['title'], 'nested tree preserved');
        $digests[] = hash('sha256', $html);
    }
} finally {
    $files = new RecursiveIteratorIterator(new RecursiveDirectoryIterator($root,
        FilesystemIterator::SKIP_DOTS), RecursiveIteratorIterator::CHILD_FIRST);
    foreach ($files as $file) {
        $file->isDir() ? rmdir($file->getPathname()) : unlink($file->getPathname());
    }
    rmdir($root);
}

echo "20 page-discovery checks passed; navigation hashes " . implode(' ', $digests) . "\n";
