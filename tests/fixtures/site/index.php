<?php
declare(strict_types=1);

// Local test fixture only; not a production server.
require dirname(__DIR__, 3) . '/vendor/autoload.php';
$pico = new Pico(__DIR__, 'config/', 'plugins/', 'themes/', false);
$pico->setConfig([
    'base_url' => getenv('PICO_SMOKE_BASE_URL') ?: 'http://127.0.0.1:8765/',
    'rewrite_url' => false,
    'debug' => false,
]);
echo $pico->run();
