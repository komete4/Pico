<?php
declare(strict_types=1);

require dirname(__DIR__) . '/vendor/autoload.php';

error_reporting(E_ALL);
set_error_handler(function (int $severity, string $message, string $file, int $line): void {
    throw new ErrorException($message, 0, $severity, $file, $line);
});

// Exercise the public core against real files and parsers, collecting independent failures.
$failures = [];
$checks = 0;
function edgeCheck(string $label, callable $check): void
{
    global $failures, $checks;
    $checks++;
    try {
        $check();
    } catch (Throwable $error) {
        $failures[] = $label . ': ' . $error->getMessage();
    }
}
function edgeEquals($expected, $actual): void
{
    if ($expected !== $actual) {
        throw new RuntimeException('expected ' . var_export($expected, true) . ', got ' . var_export($actual, true));
    }
}

class EdgeCasePico extends Pico
{
    public function evaluateRequest(): void
    {
        $this->evaluateRequestUrl();
    }
}

class EdgeRequiredPlugin extends AbstractPicoPlugin
{
    public const API_VERSION = 4;
}
class EdgeDependentPlugin extends AbstractPicoPlugin
{
    public const API_VERSION = 4;
    protected $dependsOn = ['EdgeRequiredPlugin'];
}
class EdgeMissingDependencyPlugin extends AbstractPicoPlugin
{
    public const API_VERSION = 4;
    protected $dependsOn = ['EdgePluginThatDoesNotExist'];
}
class EdgeFuturePlugin extends AbstractPicoPlugin
{
    public const API_VERSION = 5;
}

$fixture = str_replace('\\', '/', sys_get_temp_dir()) . '/pico-edges-' . bin2hex(random_bytes(6));
foreach (['config', 'plugins', 'themes/default', 'content/0'] as $directory) {
    mkdir($fixture . '/' . $directory, 0777, true);
}
file_put_contents($fixture . '/themes/default/pico-theme.yml', "api_version: 4\n");
file_put_contents($fixture . '/themes/default/index.twig', '{{ content }}|{{ current_page.id }}');
file_put_contents($fixture . '/content/index.md', "---\nTitle: Home\n---\nHome\n");
file_put_contents($fixture . '/content/0.md', "---\nTitle: Zero\n---\nZero %page_id%\n");
file_put_contents($fixture . '/content/123.md', "---\nTitle: Numeric\n---\nNumeric\n");
file_put_contents($fixture . '/content/0/child.md', "---\nTitle: Child\n---\nChild\n");

function edgePico(array $config = []): EdgeCasePico
{
    global $fixture;
    $pico = new EdgeCasePico($fixture, 'config/', 'plugins/', 'themes/', false);
    $pico->setConfig($config + [
        'base_url' => 'http://localhost/',
        'rewrite_url' => false,
        'debug' => false,
        'content_dir' => $fixture . '/content/',
        'content_ext' => '.md',
    ]);
    return $pico;
}

try {
    edgeCheck('zero request path', function (): void {
        edgeEquals('0.md', basename(edgePico()->resolveFilePath('0')));
    });
    edgeCheck('zero page ID', function () use ($fixture): void {
        edgeEquals('0', edgePico()->getPageId($fixture . '/content/0.md'));
    });
    edgeCheck('absent zero object key returns null', function (): void {
        edgeEquals(null, PicoTwigExtension::getKeyOfVar((object) [], 0));
        $object = new class {
            public function get0(): string
            {
                return 'zero';
            }
        };
        edgeEquals('zero', PicoTwigExtension::getKeyOfVar($object, 0));
    });
    edgeCheck('zero page link', function (): void {
        edgeEquals('http://localhost/?0', edgePico()->getPageUrl('0'));
        edgeEquals('http://localhost/?0&q=yes', edgePico()->getPageUrl('0', ['q' => 'yes']));
        edgeEquals('http://localhost/0?q=yes', edgePico(['rewrite_url' => true])->getPageUrl('0', ['q' => 'yes']));
    });
    edgeCheck('zero query route', function (): void {
        foreach (['0', '0&q=yes'] as $queryString) {
            $_SERVER['QUERY_STRING'] = $queryString;
            $pico = edgePico();
            $pico->evaluateRequest();
            edgeEquals('0', $pico->getRequestUrl());
        }
    });
    edgeCheck('zero rewritten route', function (): void {
        $_SERVER['QUERY_STRING'] = '';
        $_SERVER['SCRIPT_NAME'] = '/index.php';
        $_SERVER['REQUEST_URI'] = '/0';
        $pico = edgePico(['rewrite_url' => true]);
        $pico->evaluateRequest();
        edgeEquals('0', $pico->getRequestUrl());
    });
    edgeCheck('numeric pages render and form a complete tree', function (): void {
        $_SERVER['QUERY_STRING'] = '0';
        $pico = edgePico(['content_dir' => 'content/']);
        $output = $pico->run();
        edgeEquals('<p>Zero 0</p>|0', $output);
        edgeEquals('0', $pico->getCurrentPage()['id']);
        edgeEquals('0/child', $pico->getPageTree()['/']['0']['children']['0/child']['page']['id']);
        edgeEquals(['0', '0/child'], array_column((new PicoTwigExtension($pico))->pagesFunction('0', null, 0, 0), 'id'));
    });
    edgeCheck('native plugin dependencies and manual disable remain enforced', function (): void {
        $pico = edgePico();
        $required = $pico->loadPlugin(EdgeRequiredPlugin::class);
        $dependent = $pico->loadPlugin(EdgeDependentPlugin::class);
        $dependent->setEnabled(true);
        edgeEquals(true, $required->isEnabled());
        try {
            $required->setEnabled(false, false);
            throw new LogicException('enabled dependant was ignored');
        } catch (RuntimeException $error) {
            edgeEquals(true, $required->isEnabled());
        }
        try {
            $required->setEnabled(false);
            throw new LogicException('manually enabled dependant was disabled');
        } catch (RuntimeException $error) {
            edgeEquals(true, $required->isEnabled());
            edgeEquals(true, $dependent->isEnabled());
        }
        $dependent->setEnabled(false);
        $required->setEnabled(false, false);
        edgeEquals(false, $required->isEnabled());
    });
    edgeCheck('normalized empty route resolves home', function (): void {
        edgeEquals('index.md', basename(edgePico()->resolveFilePath('a/..')));
        edgeEquals('', edgePico()->getNormalizedPath('', false, false));
    });
    edgeCheck('empty relative paths and URLs resolve their bases', function () use ($fixture): void {
        edgeEquals($fixture . '/', edgePico()->getAbsolutePath(''));
        edgeEquals('http://localhost/', edgePico()->getAbsoluteUrl(''));
    });
    edgeCheck('forwarded protocol parsing raises no notice', function (): void {
        $_SERVER['HTTP_X_FORWARDED_PROTO'] = 'https,http';
        $_SERVER['HTTP_X_FORWARDED_HOST'] = 'example.test';
        $_SERVER['HTTP_X_FORWARDED_PORT'] = '443';
        edgeEquals('https://example.test/', edgePico(['base_url' => null])->getBaseUrl());
        unset($_SERVER['HTTP_X_FORWARDED_PROTO'], $_SERVER['HTTP_X_FORWARDED_HOST'], $_SERVER['HTTP_X_FORWARDED_PORT']);
    });
    edgeCheck('disabled dependants allow nonrecursive disable', function (): void {
        $pico = edgePico();
        $required = $pico->loadPlugin(EdgeRequiredPlugin::class);
        $dependent = $pico->loadPlugin(EdgeDependentPlugin::class);
        $dependent->setEnabled(false);
        $required->setEnabled(false, false);
        edgeEquals(false, $required->isEnabled());
    });
    edgeCheck('failed enable preserves plugin state', function (): void {
        $plugin = edgePico()->loadPlugin(EdgeMissingDependencyPlugin::class);
        try {
            $plugin->setEnabled(true);
            throw new LogicException('missing dependency was accepted');
        } catch (RuntimeException $error) {
            edgeEquals(null, $plugin->isEnabled());
            edgeEquals(false, $plugin->isStatusChanged());
        }
    });
    edgeCheck('future API is rejected on every enable attempt', function (): void {
        $plugin = edgePico()->loadPlugin(EdgeFuturePlugin::class);
        for ($attempt = 0; $attempt < 2; $attempt++) {
            try {
                $plugin->setEnabled(true);
                throw new LogicException('future API was accepted on attempt ' . ($attempt + 1));
            } catch (RuntimeException $error) {
                // Compatibility must be checked even after a previous rejected attempt.
            }
        }
        edgeEquals(null, $plugin->isEnabled());
    });
    if (DIRECTORY_SEPARATOR === '\\') {
        edgeCheck('Windows absolute paths accept both separator styles', function (): void {
            $pico = edgePico();
            edgeEquals('C:/pico/content/', $pico->getAbsolutePath('C:/pico/content'));
            edgeEquals('C:/pico/content', str_replace('\\', '/', $pico->getNormalizedPath('C:/pico/./content', true, false)));
        });
        edgeCheck('Windows filesystem paths map to nested public URLs', function () use ($fixture): void {
            unset($_SERVER['SCRIPT_FILENAME']);
            $pico = new Pico(str_replace('/', '\\', $fixture), 'config/', 'plugins/', 'themes/', false);
            $pico->setConfig(['base_url' => 'http://localhost/']);
            edgeEquals('http://localhost/assets/nested/', $pico->getUrlFromPath($fixture . '/assets/nested/'));
        });
    }
} finally {
    $files = new RecursiveIteratorIterator(
        new RecursiveDirectoryIterator($fixture, FilesystemIterator::SKIP_DOTS),
        RecursiveIteratorIterator::CHILD_FIRST
    );
    foreach ($files as $file) {
        $file->isDir() ? rmdir($file->getPathname()) : unlink($file->getPathname());
    }
    rmdir($fixture);
}

foreach ($failures as $failure) {
    fwrite(STDERR, "FAIL " . $failure . "\n");
}
if ($failures) {
    exit(1);
}
echo $checks . " core edge-case checks passed\n";
