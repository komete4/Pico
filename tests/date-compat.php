<?php
declare(strict_types=1);

// --baseline records the accepted Mission 001 behavior before the migration.
$baseline = in_array('--baseline', $argv, true);
if ($baseline && ($baselineCore = getenv('PICO_DATE_BASELINE_CORE'))) {
    require $baselineCore;
}
require dirname(__DIR__) . '/vendor/autoload.php';
error_reporting(E_ALL);
$deprecations = [];
set_error_handler(function (int $severity, string $message, string $file, int $line) use ($baseline, &$deprecations): void {
    if ($baseline && ($severity === E_DEPRECATED) && (strpos($message, 'strftime()') !== false)) {
        $deprecations[] = $message;
        return;
    }
    throw new ErrorException($message, 0, $severity, $file, $line);
});

$checks = 0;
function dateCheck($expected, $actual, string $label): void
{
    global $checks;
    if ($expected !== $actual) {
        throw new RuntimeException($label . ': expected ' . var_export($expected, true)
            . ', got ' . var_export($actual, true));
    }
    $checks++;
}

function datePico(array $config = [], bool $loadConfig = false): Pico
{
    $pico = new Pico(__DIR__ . '/fixtures/site', 'config/', 'plugins/', 'themes/', false);
    $pico->setConfig($config + ['base_url' => 'http://localhost/', 'rewrite_url' => false, 'debug' => false]);
    if ($loadConfig) {
        $pico->run();
    }
    return $pico;
}

function dateMeta(string $headers, array $config = []): array
{
    $pico = datePico($config);
    return $pico->parseFileMeta("---\n" . $headers . "\n---\nBody", $pico->getMetaHeaders());
}

function dateReject(string $headers, array $config, string $diagnostic): void
{
    try {
        dateMeta($headers, $config);
    } catch (RuntimeException $error) {
        dateCheck(true, strpos($error->getMessage(), $diagnostic) !== false, 'useful diagnostic: ' . $diagnostic);
        return;
    }
    throw new RuntimeException('Expected rejection: ' . $diagnostic);
}

function datePageDiagnostics(): void
{
    $root = str_replace('\\', '/', sys_get_temp_dir()) . '/pico-date-context-' . bin2hex(random_bytes(6));
    mkdir($root . '/sub', 0700, true);
    file_put_contents($root . '/index.md', "---\nTitle: Home\n---\n# Home\n");
    $page = $root . '/sub/problem.md';
    $make = static function (array $config = []) use ($root): Pico {
        $pico = new Pico(__DIR__ . '/fixtures/site', 'config/', 'plugins/', 'themes/', false);
        $pico->setConfig($config + ['content_dir' => $root . '/', 'base_url' => 'http://localhost/',
            'rewrite_url' => false, 'debug' => false]);
        return $pico;
    };
    $originalQuery = $_SERVER['QUERY_STRING'] ?? null;
    try {
        foreach ([['Date: not-a-date', [], 'Date'], ['Time: invalid', [], 'Time'],
                  ['Date: 2026-11-29', ['date_format' => '%Y'], 'date_format']] as [$headers, $config, $diagnostic]) {
            file_put_contents($page, "---\n" . $headers . "\n---\nBody\n");
            foreach (['sub/problem', ''] as $query) {
                $_SERVER['QUERY_STRING'] = $query;
                try {
                    $make($config)->run();
                    throw new LogicException('Invalid metadata/configuration unexpectedly rendered');
                } catch (RuntimeException $error) {
                    dateCheck(true, strpos($error->getMessage(), 'sub/problem') !== false
                        && strpos($error->getMessage(), $page) !== false, 'requested/nonrequested diagnostic identifies page and file');
                    dateCheck(true, $error->getPrevious() instanceof RuntimeException
                        && strpos($error->getPrevious()->getMessage(), $diagnostic) !== false, 'original diagnostic retained as cause');
                }
            }
        }
        file_put_contents($page, "---\nBroken: [\n---\nBody\n");
        $_SERVER['QUERY_STRING'] = 'sub/problem';
        try {
            $make()->run();
            throw new LogicException('Invalid requested YAML unexpectedly rendered');
        } catch (Symfony\Component\Yaml\Exception\ParseException $expected) {
            dateCheck(null, $expected->getPrevious(), 'requested YAML exception type and cause unchanged');
        }
        $_SERVER['QUERY_STRING'] = '';
        $pico = $make();
        $pico->run();
        dateCheck(true, isset($pico->getPages()['sub/problem']['meta']['YAML_ParseError']),
            'nonrequested YAML recovery still records parser error');
    } finally {
        if ($originalQuery === null) {
            unset($_SERVER['QUERY_STRING']);
        } else {
            $_SERVER['QUERY_STRING'] = $originalQuery;
        }
        unlink($page);
        unlink($root . '/index.md');
        rmdir($root . '/sub');
        rmdir($root);
    }
}

$originalTimezone = date_default_timezone_get();
try {
    date_default_timezone_set('UTC');
    if ($baseline) {
        $meta = dateMeta('Date: 2026-11-29', ['date_format' => '%Y-%m-%d %H:%M:%S']);
        dateCheck('2026-11-29 00:00:00', $meta['date_formatted'], 'old custom numeric format');
        dateCheck(1, count($deprecations), 'old format emits one strftime deprecation');
        dateCheck('', dateMeta('Time: 0')['time'], 'old Time zero is lost');
        dateCheck('', dateMeta('Date: 1970-01-01')['date'], 'old YAML epoch date is lost');
        try {
            dateMeta('Time: invalid');
            throw new RuntimeException('Expected old invalid Time TypeError');
        } catch (TypeError $error) {
            dateCheck(true, strpos($error->getMessage(), 'date()') !== false, 'old invalid Time raises TypeError');
        }
        echo $checks . " pre-migration date behaviors reproduced; known strftime deprecation observed\n";
        exit(0);
    }

    $numeric = ['date_format' => 'php:Y-m-d H:i:s'];
    dateCheck('2026-11-29 00:00:00', dateMeta('Date: 2026-11-29', $numeric)['date_formatted'], 'unquoted YAML Date');
    dateCheck('2026-11-29 13:14:15', dateMeta("Date: '2026-11-29 13:14:15 UTC'", $numeric)['date_formatted'], 'quoted date and time');
    $migrationDate = "Date: '2026-11-29 13:14:15 UTC'";
    foreach ([
        ['php:Y-m-d H:i', '2026-11-29 13:14', 'numeric minute format'],
        ['php:d/m/Y', '29/11/2026', 'numeric day/month order'],
        ['php:Y-m-d\\TH:i:sO', '2026-11-29T13:14:15+0000', 'ISO-like offset shape retained'],
        ['php:c', '2026-11-29T13:14:15+00:00', 'native ISO offset choice'],
        ['php:l d F Y', 'Sunday 29 November 2026', 'English named date choice'],
        ['php:Y-m-d \\a\\t H:i', '2026-11-29 at 13:14', 'escaped English literal'],
    ] as [$format, $expected, $label]) {
        dateCheck($expected, dateMeta($migrationDate, ['date_format' => $format])['date_formatted'], $label);
    }
    dateCheck('29 de noviembre de 2026', dateMeta($migrationDate . "\nFormatted Date: '29 de noviembre de 2026'",
        ['date_format' => 'php:Y-m-d'])['date_formatted'], 'localized editorial migration choice');
    dateCheck('11/29/26 00:00:00', dateMeta('Date: 2026-11-29')['date_formatted'], 'default retains old intended output');
    dateCheck('php:m/d/y H:i:s', datePico([], true)->getConfig('date_format'), 'loaded core default uses explicit syntax');
    $epoch = dateMeta('Time: 0', $numeric);
    dateCheck(0, $epoch['time'], 'Time zero retained');
    dateCheck('1970-01-01', $epoch['date'], 'Time zero derives date');
    dateCheck('1970-01-01 00:00:00', $epoch['date_formatted'], 'Time zero formats');
    dateCheck(0, dateMeta('Date: 1970-01-01', $numeric)['time'], 'YAML epoch Date retained');
    dateCheck(0, dateMeta("Date: '1970-01-01 UTC'", $numeric)['time'], 'parsed epoch string retained');
    dateCheck('1969-12-31 23:59:59', dateMeta('Time: -1', $numeric)['date_formatted'], 'negative timestamp');
    dateCheck('1970-01-01 00:00:00', dateMeta("Date: '2026-11-29'\nTime: 0", $numeric)['date_formatted'], 'explicit Time takes precedence over date text');
    dateCheck('29 de noviembre', dateMeta("Date: 2026-11-29\nFormatted Date: 29 de noviembre",
        ['date_format' => '%A %B'])['date_formatted'], 'explicit formatted date bypasses formatter and legacy setting');
    dateCheck('0', dateMeta("Date: 2026-11-29\nFormatted Date: '0'", $numeric)['date_formatted'], 'explicit string zero remains visible');
    dateCheck('', dateMeta('Title: No date', ['date_format' => '%D'])['date_formatted'], 'no date needs no format');
    dateCheck('', dateMeta("Date: ~\nTime: ~", $numeric)['time'], 'null date/time are absent');
    dateCheck('2026-11-29 à la une', dateMeta('Date: 2026-11-29',
        ['date_format' => 'php:Y-m-d \\à \\l\\a \\u\\n\\e'])['date_formatted'], 'UTF-8 literals and PHP escaping');
    dateCheck('2026 %', dateMeta('Date: 2026-11-29', ['date_format' => 'php:Y \\%'])['date_formatted'], 'literal percent is unambiguous');
    dateCheck('2020-W53-5', dateMeta("Date: '2021-01-01 UTC'", ['date_format' => 'php:o-\\WW-N'])['date_formatted'], 'ISO week/year boundary');
    dateCheck('Sunday November', dateMeta('Date: 2026-11-29', ['date_format' => 'php:l F'])['date_formatted'], 'native textual names are English');
    dateReject('Date: 2026-11-29', ['date_format' => '%Y-%m-%d'], 'date_format');
    dateReject('Date: 2026-11-29', ['date_format' => 'Y-m-d'], 'php:');
    dateReject('Date: 2026-11-29', ['date_format' => []], 'date_format');
    dateReject('Time: invalid', $numeric, 'Time');
    dateReject("Date: 2026-11-29\nTime: invalid", $numeric, 'Time');
    dateReject("Time: '0'", $numeric, 'integer');
    dateReject('Date: not-a-date', $numeric, 'Date');
    dateReject('Date: [2026, 11, 29]', $numeric, 'Date');
    dateReject('Time: [0]', $numeric, 'Time');

    $pico = datePico(['timezone' => 'Europe/Madrid', 'date_format' => 'php:Y-m-d H:i:s P T'], true);
    $summer = $pico->parseFileMeta("---\nDate: '2026-03-29 01:30:00 UTC'\n---\n", $pico->getMetaHeaders());
    dateCheck('2026-03-29 03:30:00 +02:00 CEST', $summer['date_formatted'], 'Pico timezone applies DST');
    dateCheck('2026-11-29 01:00:00 +01:00 CET', dateMeta("Date: '2026-11-29 00:00:00 UTC'",
        ['date_format' => 'php:Y-m-d H:i:s P T'])['date_formatted'], 'winter timezone offset');
    dateCheck([], $deprecations, 'no deprecations accepted in candidate');
    datePageDiagnostics();
} finally {
    date_default_timezone_set($originalTimezone);
    restore_error_handler();
}

echo $checks . " date checks passed with E_ALL and no warnings/deprecations\n";
