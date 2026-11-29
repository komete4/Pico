<?php
declare(strict_types=1);

require dirname(__DIR__) . '/vendor/autoload.php';
error_reporting(E_ALL);
set_error_handler(static function ($severity, $message, $file, $line): void {
    throw new ErrorException($message, 0, $severity, $file, $line);
});
$root = str_replace('\\', '/', sys_get_temp_dir()) . '/pico-theme-api-' . bin2hex(random_bytes(6));
foreach (['content', 'config', 'plugins', 'themes/default'] as $directory) {
    mkdir($root . '/' . $directory, 0700, true);
}
file_put_contents($root . '/content/index.md', "---\nTitle: Theme check\n---\n# Works\n");
file_put_contents($root . '/themes/default/index.twig', '{{ content }}');
$cases = [
    [null, 0], ["{}\n", 0], ["api_version: null\n", 0],
    ["api_version: invalid\n", 0], ["api_version: []\n", 0],
    ["api_version: true\n", 0], ["api_version: 4.0\n", 0],
    ["api_version: 4\n", 4], ["api_version: '4'\n", 4],
    ["api_version: '004'\n", 4], ["api_version: 3\n", 3],
];
try {
    foreach ($cases as [$yaml, $expectedApi]) {
        $descriptor = $root . '/themes/default/pico-theme.yml';
        if ($yaml === null) {
            if (is_file($descriptor)) {
                unlink($descriptor);
            }
        } else {
            file_put_contents($descriptor, $yaml);
        }
        $pico = new Pico($root, 'config/', 'plugins/', 'themes/', false);
        $pico->setConfig(['base_url' => 'http://localhost/', 'theme' => 'default', 'debug' => false]);
        if ($expectedApi === 4) {
            if (!str_contains($pico->run(), '<h1>Works</h1>') || $pico->getThemeApiVersion() !== 4) {
                throw new RuntimeException('Valid numeric theme API failed');
            }
        } else {
            try {
                $pico->run();
                throw new LogicException('Expected theme compatibility diagnostic');
            } catch (RuntimeException $error) {
                if (!str_contains($error->getMessage(), 'uses API version ' . $expectedApi)) {
                    throw $error;
                }
            }
        }
    }
} finally {
    $files = new RecursiveIteratorIterator(new RecursiveDirectoryIterator($root,
        FilesystemIterator::SKIP_DOTS), RecursiveIteratorIterator::CHILD_FIRST);
    foreach ($files as $file) {
        $file->isDir() ? rmdir($file->getPathname()) : unlink($file->getPathname());
    }
    rmdir($root);
}
echo count($cases) . " real theme descriptor cases passed\n";
