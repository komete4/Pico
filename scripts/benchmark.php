<?php
declare(strict_types=1);

// Real complete rendering, shared installed dependencies, isolated temporary content.
// First render = fresh process (not flushed OS caches); subsequent = warm process.
$source = str_replace('\\', '/', realpath($argv[1] ?? dirname(__DIR__)));
$count = (int) ($argv[2] ?? 100);
$autoload = $argv[3] ?? dirname(__DIR__) . '/vendor/autoload.php';
require $autoload;
foreach (['PicoPluginInterface', 'Pico', 'AbstractPicoPlugin', 'PicoTwigExtension'] as $class) {
    require_once $source . '/lib/' . $class . '.php';
}
error_reporting(E_ALL);
set_error_handler(static function ($severity, $message, $file, $line): void {
    throw new ErrorException($message, 0, $severity, $file, $line);
});
$root = str_replace('\\', '/', sys_get_temp_dir()) . '/pico-benchmark-' . bin2hex(random_bytes(6));
mkdir($root . '/content', 0700, true);
mkdir($root . '/config');
mkdir($root . '/plugins');
mkdir($root . '/themes/default', 0700, true);
file_put_contents($root . '/themes/default/pico-theme.yml', "api_version: 4\n");
copy(dirname(__DIR__) . '/distribution/site/themes/default/index.twig', $root . '/themes/default/index.twig');
for ($i = 0; $i < $count; $i++) {
    $id = $i === 0 ? 'index' : sprintf('section-%03d/page-%05d', intdiv($i, 50), $i);
    $file = $root . '/content/' . $id . '.md';
    if (!is_dir(dirname($file))) {
        mkdir(dirname($file), 0700, true);
    }
    file_put_contents($file, "---\nTitle: Page $i\nDescription: Reproducible benchmark page\n---\n\n# Page $i\n\nA **small** Markdown page with [a link](%base_url%?index).\n");
}
$_SERVER['QUERY_STRING'] = '';
$_SERVER['SCRIPT_NAME'] = '/index.php';
$_SERVER['REQUEST_URI'] = '/';
$runs = [];
$digest = null;
try {
    for ($i = 0; $i < 8; $i++) {
        gc_collect_cycles();
        memory_reset_peak_usage();
        $start = hrtime(true);
        $pico = new Pico($root, 'config/', 'plugins/', 'themes/', false);
        $pico->setConfig(['base_url' => 'http://localhost/', 'rewrite_url' => false, 'debug' => false]);
        $html = $pico->run();
        $elapsed = (hrtime(true) - $start) / 1000000;
        if (count($pico->getPages()) !== $count || !str_contains($html, '<h1>Page 0</h1>')) {
            throw new RuntimeException('Invalid benchmark rendering');
        }
        $hash = hash('sha256', $html);
        if ($digest !== null && $digest !== $hash) {
            throw new RuntimeException('Output changed between repetitions');
        }
        $digest = $hash;
        $runs[] = ['ms' => round($elapsed, 3), 'peak_bytes' => memory_get_peak_usage(true)];
        unset($pico, $html);
    }
    $warm = array_column(array_slice($runs, 1), 'ms');
    sort($warm);
    echo json_encode(['php' => PHP_VERSION, 'os' => PHP_OS_FAMILY, 'pages' => $count,
        'opcache_cli' => ini_get('opcache.enable_cli'), 'jit' => ini_get('opcache.jit'),
        'twig_disk_cache' => false, 'cold_definition' => 'first render in fresh PHP process; OS cache not flushed',
        'cold' => $runs[0], 'warm_median_ms' => $warm[3], 'runs' => $runs, 'html_sha256' => $digest],
        JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES) . "\n";
} finally {
    $files = new RecursiveIteratorIterator(new RecursiveDirectoryIterator($root,
        FilesystemIterator::SKIP_DOTS), RecursiveIteratorIterator::CHILD_FIRST);
    foreach ($files as $file) {
        $file->isDir() ? rmdir($file->getPathname()) : unlink($file->getPathname());
    }
    rmdir($root);
}
