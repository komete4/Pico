<?php
declare(strict_types=1);

// Real complete rendering, shared installed dependencies, isolated temporary content.
// First render = fresh process (not flushed OS caches); subsequent = warm process.
$source = str_replace('\\', '/', realpath($argv[1] ?? dirname(__DIR__)));
$count = (int) ($argv[2] ?? 100);
$autoload = $argv[3] ?? dirname(__DIR__) . '/vendor/autoload.php';
$themeFile = $argv[4] ?? dirname(__DIR__) . '/tests/fixtures/benchmark/index.twig';
require $autoload;
foreach (['PicoPluginInterface', 'Pico', 'AbstractPicoPlugin', 'PicoTwigExtension'] as $class) {
    require_once $source . '/lib/' . $class . '.php';
}

// Inclusive phase timing: getFiles is also included in readPages. Twig setup is
// timed separately; remaining time includes Markdown, config, hooks and Twig render.
class ProfiledPico extends Pico
{
    public $phaseMs = [];
    private $twigRenderStart;

    private function measure(string $phase, callable $call)
    {
        $start = hrtime(true);
        try {
            return $call();
        } finally {
            $this->phaseMs[$phase] = ($this->phaseMs[$phase] ?? 0) + (hrtime(true) - $start) / 1000000;
        }
    }

    public function getFiles(string $directory, string $extension = '', int $order = self::SORT_ASC): array
    {
        // Only the outer enumeration contributes; nested recursion is included in it.
        static $depth = 0;
        $depth++;
        try {
            if ($depth === 1) {
                return $this->measure('getFiles', fn() => parent::getFiles($directory, $extension, $order));
            }
            return parent::getFiles($directory, $extension, $order);
        } finally {
            $depth--;
        }
    }

    protected function readPages(): void
    {
        $this->measure('readPages', fn() => parent::readPages());
    }

    protected function sortPages(): void
    {
        $this->measure('sortPages', fn() => parent::sortPages());
    }

    protected function buildPageTree(): void
    {
        $this->measure('buildPageTree', fn() => parent::buildPageTree());
    }

    public function getTwig(): Twig\Environment
    {
        return $this->measure('getTwig', fn() => parent::getTwig());
    }

    public function triggerEvent(string $event, array $params = []): void
    {
        if (($event === 'onPageRendered') && ($this->twigRenderStart !== null)) {
            $this->phaseMs['twigRender'] = (hrtime(true) - $this->twigRenderStart) / 1000000;
        }
        parent::triggerEvent($event, $params);
        if ($event === 'onPageRendering') {
            $this->twigRenderStart = hrtime(true);
        }
    }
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
copy($themeFile, $root . '/themes/default/index.twig');
for ($i = 0; $i < $count; $i++) {
    $id = $i === 0 ? 'index' : sprintf('section-%03d/page-%05d', intdiv($i, 50), $i);
    $file = $root . '/content/' . $id . '.md';
    if (!is_dir(dirname($file))) {
        mkdir(dirname($file), 0700, true);
    }
    $author = 'Writer ' . ($i % 20);
    file_put_contents($file, "---\nTitle: Page $i\nDescription: Reproducible benchmark page\nAuthor: $author\n---\n\n# Page $i\n\nA **small** Markdown page with [a link](%base_url%?index).\n");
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
        $pico = new ProfiledPico($root, 'config/', 'plugins/', 'themes/', false);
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
        $runs[] = ['ms' => round($elapsed, 3), 'peak_bytes' => memory_get_peak_usage(true),
            'phase_ms' => array_map(fn($ms) => round($ms, 3), $pico->phaseMs)];
        unset($pico, $html);
    }
    $warm = array_column(array_slice($runs, 1), 'ms');
    sort($warm);
    echo json_encode(['php' => PHP_VERSION, 'os' => PHP_OS_FAMILY, 'pages' => $count,
        'core_sha256' => hash_file('sha256', $source . '/lib/Pico.php'),
        'theme_sha256' => hash_file('sha256', $themeFile),
        'phase_definition' => 'inclusive readPages includes getFiles; twigRender includes getTwig setup; total includes profiler overhead',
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
