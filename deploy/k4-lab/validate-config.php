<?php
declare(strict_types=1);

$root = $argv[1];
require $root . '/vendor/autoload.php';
$config = Symfony\Component\Yaml\Yaml::parseFile($root . '/config/config.yml');
$required = ['base_url' => 'https://pico.gks.es/', 'rewrite_url' => true, 'debug' => false, 'theme' => 'lab'];
foreach ($required as $name => $expected) {
    if (($config[$name] ?? null) !== $expected) {
        throw new RuntimeException('K4 LAB configuration mismatch: ' . $name);
    }
}
foreach (['debug' => false, 'cache' => false, 'autoescape' => 'html'] as $name => $expected) {
    if (($config['twig_config'][$name] ?? null) !== $expected) {
        throw new RuntimeException('K4 LAB Twig configuration mismatch: ' . $name);
    }
}
foreach (['content_dir', 'assets_dir', 'themes_url', 'plugins_url'] as $name) {
    if (!empty($config[$name])) {
        throw new RuntimeException('K4 LAB uses packaged paths; external override is not supported: ' . $name);
    }
}
$theme = Symfony\Component\Yaml\Yaml::parseFile($root . '/themes/lab/pico-theme.yml');
if ((string) ($theme['api_version'] ?? '') !== '4') {
    throw new RuntimeException('K4 LAB theme must use native API 4');
}
echo "PASS explicit public URL, native lab theme, no debug/cache/external paths\n";
