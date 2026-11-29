<?php
declare(strict_types=1);

$root = $argv[1];
$route = $argv[2];
error_reporting(E_ALL);
set_error_handler(function (int $severity, string $message, string $file, int $line): bool {
    throw new ErrorException($message, 0, $severity, $file, $line);
});
require $root . '/vendor/autoload.php';
if (!is_file($root . '/vendor/pico-plugin.php') || !is_file($root . '/themes/default/pico-theme.yml')) {
    throw new RuntimeException('Composer installer did not install theme/plugin discovery');
}
$_SERVER['QUERY_STRING'] = $route;
$pico = new Pico($root, 'config/', 'plugins/', 'themes/', false);
$pico->setConfig(['base_url' => 'http://localhost/', 'rewrite_url' => false, 'debug' => false]);
$html = $pico->run();
$needle = ['' => '<h1>Hola, Pico</h1>', 'sub/page' => '<strong>Markdown</strong>', 'missing' => '<h1>Root not found</h1>'][$route];
if (strpos($html, $needle) === false || !$pico->getPlugin('PicoDeprecated')->isEnabled()
    || $pico->getThemeApiVersion() !== 3
    || strpos($html, 'Private draft') !== false || $pico->is404Content() !== ($route === 'missing')) {
    throw new RuntimeException('Legacy rendering/plugin/routing failed: ' . $route);
}
restore_error_handler();
echo 'PASS legacy theme + PicoDeprecated + installer /?' . $route . "\n";
