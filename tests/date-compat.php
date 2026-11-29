<?php
declare(strict_types=1);

require dirname(__DIR__) . '/vendor/autoload.php';

// Retain the historic strftime date_format contract until a migration is designed.
// This is an explicit, tested compatibility debt on the supported PHP 8.3–8.5 line.
error_reporting(E_ALL);
$deprecations = [];
set_error_handler(function (int $severity, string $message, string $file, int $line) use (&$deprecations): void {
    if (($severity === E_DEPRECATED) && (strpos($message, 'strftime()') !== false)) {
        $deprecations[] = $message;
        return;
    }
    throw new ErrorException($message, 0, $severity, $file, $line);
});

try {
    date_default_timezone_set('UTC');
    $pico = new Pico(__DIR__ . '/fixtures/site', 'config/', 'plugins/', 'themes/', false);
    $pico->setConfig(['date_format' => '%Y-%m-%d %H:%M:%S']);
    $meta = $pico->parseFileMeta("---\nDate: 2026-11-29\n---\nBody", $pico->getMetaHeaders());
    if (($meta['date'] !== '2026-11-29') || ($meta['date_formatted'] !== '2026-11-29 00:00:00')) {
        throw new RuntimeException('Historic date metadata output changed');
    }
    if (count($deprecations) !== 1) {
        throw new RuntimeException('Expected exactly one known strftime deprecation');
    }
} finally {
    restore_error_handler();
}

echo "Date compatibility passed; known strftime deprecation captured explicitly\n";
