<?php
declare(strict_types=1);

require dirname(__DIR__) . '/vendor/autoload.php';

function check($expected, $actual, string $label): void
{
    if ($expected !== $actual) {
        throw new RuntimeException($label . ': expected ' . var_export($expected, true)
            . ', got ' . var_export($actual, true));
    }
}

function makePico(string $theme = 'default'): Pico
{
    $pico = new Pico(__DIR__ . '/fixtures/site', 'config/', 'plugins/', 'themes/', false);
    $pico->setConfig([
        'base_url' => 'http://localhost/',
        'rewrite_url' => false,
        'debug' => false,
        'theme' => $theme,
    ]);
    return $pico;
}

$twig = new PicoTwigExtension(makePico());
check('zero', PicoTwigExtension::getKeyOfVar(['zero'], 0), 'integer zero');
check('zero', PicoTwigExtension::getKeyOfVar(['zero'], '0'), 'string zero');
check('zero', PicoTwigExtension::getKeyOfVar(['zero'], [0]), 'array key path');
check(null, PicoTwigExtension::getKeyOfVar(['zero'], []), 'empty path');
check([], $twig->sortByFilter(['single' => []], 'rank', 'remove'), 'single missing sort key');
check([], $twig->sortByFilter(['single' => ['rank' => null]], 'rank', 'remove'), 'single null sort key');
$items = [
    'missing' => [],
    'second' => ['rank' => 2],
    'first' => ['rank' => 0],
    'tie' => ['rank' => 2],
    'null' => ['rank' => null],
];
check(['first', 'second', 'tie'], array_keys($twig->sortByFilter($items, 'rank', 'remove')), 'remove, zero, stable ties');
check(['first', 'second', 'tie', 'missing', 'null'], array_keys($twig->sortByFilter($items, 'rank')), 'bottom fallback');
check(['missing', 'null', 'first', 'second', 'tie'], array_keys($twig->sortByFilter($items, 'rank', 'top')), 'top fallback');
check(['b', 'a'], array_keys($twig->sortByFilter(new ArrayIterator(['a' => [2], 'b' => [1]]), 0)), 'iterable and numeric key');

foreach (['missing', 'invalid', 'invalid-array'] as $theme) {
    try {
        makePico($theme)->run();
        throw new LogicException('Expected incompatible theme diagnostic: ' . $theme);
    } catch (RuntimeException $e) {
        if (strpos($e->getMessage(), 'uses API version 0') === false) {
            throw $e;
        }
    }
}
echo "13 core regression checks passed\n";
