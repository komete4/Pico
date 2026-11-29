<?php
declare(strict_types=1);

require dirname(__DIR__) . '/vendor/autoload.php';
error_reporting(E_ALL);
set_error_handler(function (int $severity, string $message, string $file, int $line): void {
    throw new ErrorException($message, 0, $severity, $file, $line);
});
$pico = new Pico(__DIR__ . '/fixtures/site', 'config/', 'plugins/', 'themes/', false);
$extension = new PicoTwigExtension($pico);
$pages = [];
for ($index = 0; $index < 2000; $index++) {
    $pages[sprintf('page-%04d', $index)] = ['author' => 'Writer ' . ($index % 20)];
}
$expected = $pages;
uasort($expected, fn($left, $right) => strcmp($left['author'], $right['author']));
if ($extension->sortByFilter($pages, 'author') !== $expected) {
    throw new RuntimeException('Sort order or stable author ties changed');
}
$numericKeys = [0 => ['author' => 'same'], '0e1' => ['author' => 'same'], 1 => ['author' => 'same'],
    '01' => ['author' => 'same']];
if ($extension->sortByFilter($numericKeys, 'author') !== $numericKeys) {
    throw new RuntimeException('Numeric-looking keys lost their stable identity');
}
if ($extension->sortByFilter(new ArrayIterator($pages), 'author') !== $expected) {
    throw new RuntimeException('Traversable sort changed');
}
$missing = ['missing' => []] + $pages + ['null' => ['author' => null]];
if ($extension->sortByFilter($missing, 'author', 'remove') !== $expected || count($pages) !== 2000) {
    throw new RuntimeException('Filtering stable ties changed or original input was modified');
}
echo "4 large stable-sort checks passed\n";
