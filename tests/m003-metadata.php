<?php
declare(strict_types=1);

// Core selection is independent of the explicit pre-M002 formatter/test mode.
$baselineCore = getenv('PICO_M003_BASELINE_CORE');
$preM002 = in_array('--pre-m002', $argv, true);
if ($baselineCore) {
    require $baselineCore;
}
require dirname(__DIR__) . '/vendor/autoload.php';
error_reporting(E_ALL);
set_error_handler(function (int $severity, string $message, string $file, int $line) use ($preM002): void {
    if ($preM002 && $severity === E_DEPRECATED && strpos($message, 'strftime()') !== false) {
        return;
    }
    throw new ErrorException($message, 0, $severity, $file, $line);
});

$pico = new Pico(__DIR__ . '/fixtures/site', 'config/', 'plugins/', 'themes/', false);
$pico->setConfig(['date_format' => $preM002 ? '%Y-%m-%d' : 'php:Y-m-d']);
$timezone = date_default_timezone_get();
$checks = 0;
$failures = [];
try {
    date_default_timezone_set('UTC');
    foreach (['false', '0', '[]', '~', "''"] as $value) {
        foreach ([true, false] as $dated) {
            $raw = "---\n" . ($dated ? "Date: 2026-11-29\n" : '')
                . 'Formatted Date: ' . $value . "\n---\nBody\n";
            $meta = $pico->parseFileMeta($raw, $pico->getMetaHeaders());
            $expected = $dated ? '2026-11-29' : '';
            if ($meta['date_formatted'] !== $expected) {
                $failures[] = 'Formatted Date: ' . $value . ($dated ? ' with Date' : ' without Date')
                    . ' expected ' . var_export($expected, true) . ', got ' . var_export($meta['date_formatted'], true);
            }
            $checks++;
        }
    }
    if (!$preM002) {
        foreach (["'0'" => '0', "'29 de noviembre'" => '29 de noviembre'] as $value => $expected) {
            $pico->setConfig(['date_format' => '%legacy']);
            $meta = $pico->parseFileMeta("---\nDate: 2026-11-29\nFormatted Date: " . $value . "\n---\n",
                $pico->getMetaHeaders());
            if ($meta['date_formatted'] !== $expected) {
                $failures[] = 'Explicit display string changed: ' . $value;
            }
            $checks++;
        }
    }
} finally {
    date_default_timezone_set($timezone);
    restore_error_handler();
}
foreach ($failures as $failure) {
    fwrite(STDERR, 'FAIL ' . $failure . "\n");
}
if ($failures) {
    exit(1);
}
echo $checks . " M003 metadata checks passed"
    . ($preM002 ? ' in pre-M002 mode' : ($baselineCore ? ' on alternate core' : '')) . "\n";
