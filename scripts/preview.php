<?php
declare(strict_types=1);

// Optional loopback-only PHP development-server router. Not a production server.
// Start: php -S 127.0.0.1:8080 -t dist/pico scripts/preview.php
if (PHP_SAPI !== 'cli-server' || !in_array($_SERVER['REMOTE_ADDR'] ?? '', ['127.0.0.1', '::1'], true)) {
    http_response_code(403);
    exit;
}

$path = str_replace('\\', '/', rawurldecode(parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH) ?: '/'));
$privatePath = '~(?:^/(?:config|content|content-sample|lib|vendor|tests|docs|distribution|scripts)(?:/|$)|(?:^|/)\.)~i';
if (strpos($path, "\0") !== false || preg_match($privatePath, $path)
    || preg_match('~\.(?:php[0-9]?|phtml|phar|twig|ya?ml|ini|md|json|lock|log|bak|dist|template)(?:/|$)~i', $path)
       && $path !== '/index.php') {
    http_response_code(403);
    echo 'Private file';
    return true;
}

$root = realpath($_SERVER['DOCUMENT_ROOT']);
$file = realpath($root . $path);
$rootPrefix = str_replace('\\', '/', $root) . '/';
$normalizedFile = $file !== false ? str_replace('\\', '/', $file) : '';
$inside = $file !== false && str_starts_with($normalizedFile, $rootPrefix);
$isCrawlerDocument = in_array($path, ['/robots.txt', '/llms.txt', '/sitemap.xml'], true);
$isPublicAsset = static function (string $candidate) use ($privatePath): bool {
    return !preg_match($privatePath, $candidate)
        && preg_match('~^/(?:assets|themes|plugins)/~', $candidate)
        && preg_match('~\.(?:css|js|png|jpe?g|gif|svg|webp|avif|ico|woff2?|txt|pdf|mp4|webm|mp3|ogg)$~i', $candidate);
};
if ($file !== false && is_file($file) && ($isCrawlerDocument || $isPublicAsset($path))) {
    $canonicalPath = $inside ? '/' . substr($normalizedFile, strlen($rootPrefix)) : '';
    if (!$inside || ($isCrawlerDocument ? $canonicalPath !== $path : !$isPublicAsset($canonicalPath))) {
        http_response_code(403);
        echo 'Private file';
        return true;
    }
    return false;
}

// Match the hosting contract: optional crawler documents never fall back to HTML.
if ($isCrawlerDocument) {
    if ($path === '/sitemap.xml' && is_file($root . '/plugins/PicoRobots/endpoint.php')) {
        require $root . '/plugins/PicoRobots/endpoint.php';
        return true;
    }
    http_response_code(404);
    header('Content-Type: text/plain; charset=UTF-8');
    echo 'Not found';
    return true;
}

// The built-in server does not apply .htaccess. Translate a direct page path to
// Pico's query routing as well, so rewrite_url: false cannot turn a missing page
// into the home page. An explicit first query route keeps its usual precedence.
$query = $_SERVER['QUERY_STRING'] ?? '';
$firstQueryComponent = explode('&', $query, 2)[0];
if ($path !== '/' && $path !== '/index.php'
    && ($query === '' || strpos($firstQueryComponent, '=') !== false)) {
    $_SERVER['QUERY_STRING'] = rawurlencode(ltrim($path, '/')) . ($query !== '' ? '&' . $query : '');
}

$_SERVER['SCRIPT_NAME'] = '/index.php';
$_SERVER['SCRIPT_FILENAME'] = $root . '/index.php';
require $root . '/index.php';
