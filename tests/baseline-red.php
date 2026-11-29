<?php
declare(strict_types=1);

// Run only against the pinned, unmodified upstream core in the temporary checkout.
require dirname(__DIR__) . '/vendor/autoload.php';

function expectBaseline(bool $condition, string $label): void
{
    if (!$condition) {
        throw new RuntimeException('Baseline did not reproduce: ' . $label);
    }
    echo "REPRODUCED " . $label . "\n";
}

$pico = new Pico(__DIR__ . '/fixtures/site', 'config/', 'plugins/', 'themes/', false);
$pico->setConfig([
    'base_url' => 'http://localhost/',
    'rewrite_url' => false,
    'debug' => false,
    'theme' => 'missing',
]);
$twig = new PicoTwigExtension($pico);
expectBaseline(PicoTwigExtension::getKeyOfVar(['zero'], 0) === null, 'F03 scalar zero returns null');
expectBaseline(
    $twig->sortByFilter(['single' => []], 'rank', 'remove') === ['single' => []],
    'F02 single missing item survives remove'
);
try {
    $pico->run();
    throw new RuntimeException('Baseline did not reproduce F01');
} catch (TypeError $error) {
    expectBaseline(strpos($error->getMessage(), 'preg_match') !== false, 'F01 absent theme API raises TypeError');
}
