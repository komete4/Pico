<?php
declare(strict_types=1);

// Isolate the real sort_by filter from filesystem and parser timing noise.
$source = $argv[1] ?? dirname(__DIR__);
$count = (int) ($argv[2] ?? 1000);
require $argv[3] ?? dirname(__DIR__) . '/vendor/autoload.php';
require_once $source . '/lib/Pico.php';
require_once $source . '/lib/PicoTwigExtension.php';
error_reporting(E_ALL);
set_error_handler(function (int $severity, string $message, string $file, int $line): void {
    throw new ErrorException($message, 0, $severity, $file, $line);
});
$extension = new PicoTwigExtension(new Pico(__DIR__, 'config/', 'plugins/', 'themes/', false));
$pages = [];
for ($i = 0; $i < $count; $i++) {
    $pages[sprintf('page-%05d', $i)] = ['author' => 'Writer ' . ($i % 20)];
}
$runs = [];
$digest = null;
for ($i = 0; $i < 8; $i++) {
    memory_reset_peak_usage();
    $start = hrtime(true);
    $sorted = $extension->sortByFilter($pages, 'author');
    $elapsed = (hrtime(true) - $start) / 1000000;
    $hash = hash('sha256', implode("\n", array_keys($sorted)));
    if ($digest !== null && $hash !== $digest) {
        throw new RuntimeException('Sort order changed between repetitions');
    }
    $digest = $hash;
    $runs[] = ['ms' => round($elapsed, 3), 'peak_bytes' => memory_get_peak_usage(true)];
    unset($sorted);
}
$warm = array_column(array_slice($runs, 1), 'ms');
sort($warm);
echo json_encode(['php' => PHP_VERSION, 'os' => PHP_OS_FAMILY, 'pages' => $count, 'author_groups' => 20,
    'extension_sha256' => hash_file('sha256', $source . '/lib/PicoTwigExtension.php'),
    'cold' => $runs[0], 'warm_median_ms' => $warm[3], 'runs' => $runs, 'order_sha256' => $digest],
    JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES) . "\n";
