<?php
/** Optional server adapter for /sitemap.xml. MIT; see LICENSE. */
declare(strict_types=1);

// Hosting profiles invoke this adapter internally. It is not a second public
// PHP entry point, and must not accept PATH_INFO access to its own filename.
$requestPath = parse_url($_SERVER['REQUEST_URI'] ?? '', PHP_URL_PATH) ?: '';
$decodedPath = rawurldecode($requestPath);
if (basename($decodedPath) !== 'sitemap.xml' || preg_match('~\.php(?:/|$)~i', $decodedPath)) {
    http_response_code(403);
    header('Content-Type: text/plain; charset=utf-8');
    echo 'Forbidden';
    return;
}

$root = dirname(__DIR__, 2);
$_SERVER['QUERY_STRING'] = 'sitemap.xml';
$_SERVER['SCRIPT_NAME'] = substr($requestPath, 0, (int) strrpos($requestPath, '/') + 1) . 'index.php';
$_SERVER['SCRIPT_FILENAME'] = $root . '/index.php';

// A disabled/missing plugin or a Markdown page named sitemap.xml must not turn
// this crawler endpoint into a successful HTML response. Keep genuine server
// errors as errors. Buffering also covers an early exit from the bootstrap.
ob_start(static function (string $output): string {
    $status = http_response_code();
    $xml = false;
    foreach (headers_list() as $header) {
        if (preg_match('~^Content-Type:\s*application/xml(?:;|$)~i', $header)) {
            $xml = true;
        }
    }
    if (($status === 200 && $xml) || $status >= 500) {
        return $output;
    }
    // Pico uses an explicit HTTP status line. Replace it in the same way;
    // PHP 8.5 warns if a setter call to http_response_code() follows it.
    header(($_SERVER['SERVER_PROTOCOL'] ?? 'HTTP/1.1') . ' 404 Not Found', true, 404);
    header('Content-Type: text/plain; charset=utf-8');
    header('Cache-Control: no-store');
    return 'Not found';
});

require $root . '/index.php';
ob_end_flush();
