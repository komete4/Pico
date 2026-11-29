<?php
declare(strict_types=1);

$context = stream_context_create(['http' => [
    'timeout' => 2,
    'ignore_errors' => true,
    'header' => "Host: pico.gks.es\r\n",
]]);
$body = @file_get_contents('http://127.0.0.1:8080/', false, $context);
$status = $http_response_header[0] ?? '';
exit(is_string($body) && preg_match('/^HTTP\/\S+ 200\b/', $status)
    && stripos($body, '<!doctype html') !== false && strpos($body, 'Fatal error:') === false ? 0 : 1);
