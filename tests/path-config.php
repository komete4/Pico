<?php
declare(strict_types=1);

require dirname(__DIR__) . '/vendor/autoload.php';
error_reporting(E_ALL);
set_error_handler(function (int $severity, string $message, string $file, int $line): void {
    throw new ErrorException($message, 0, $severity, $file, $line);
});

class PathConfigPico extends Pico
{
    public $directoryCalls = 0;
    public $failAt;

    public function getFiles(string $directory, string $extension = '', int $order = self::SORT_ASC): array
    {
        if (++$this->directoryCalls > 24) {
            throw new RuntimeException('Directory cycle was not stopped');
        }
        if (($this->failAt !== null) && (basename($directory) === $this->failAt)) {
            throw new RuntimeException('Injected traversal exception');
        }
        return parent::getFiles($directory, $extension, $order);
    }
}

$root = str_replace('\\', '/', sys_get_temp_dir()) . '/pico-paths-' . bin2hex(random_bytes(6));
foreach (['config', 'content/nested', 'plugins', 'themes/default', 'shared', '0'] as $directory) {
    mkdir($root . '/' . $directory, 0777, true);
}
file_put_contents($root . '/themes/default/pico-theme.yml', "api_version: 4\n");
file_put_contents($root . '/themes/default/index.twig', '{{ content }}');
file_put_contents($root . '/content/index.md', "---\nTitle: Home\n---\n# Home\n");
file_put_contents($root . '/content/nested/page.md', "---\nTitle: Nested\n---\n# Nested\n");
file_put_contents($root . '/shared/note.md', "---\nTitle: Shared\n---\n# Shared\n");
file_put_contents($root . '/outside.md', "PRIVATE_OUTSIDE_SENTINEL\n");
file_put_contents($root . '/0/index.md', "---\nTitle: Zero directory\n---\n# Zero directory\n");

function pathsPico(array $config = []): PathConfigPico
{
    global $root;
    $pico = new PathConfigPico($root, 'config/', 'plugins/', 'themes/', false);
    $pico->setConfig($config + ['base_url' => 'http://localhost/', 'rewrite_url' => false,
        'debug' => false, 'content_dir' => 'content/']);
    return $pico;
}
function pathsEqual($expected, $actual, string $label): void
{
    if ($expected !== $actual) {
        throw new RuntimeException($label . ': expected ' . var_export($expected, true) . ', got ' . var_export($actual, true));
    }
}
$failures = [];
$checks = 0;
function pathsCheck(string $label, callable $check): void
{
    global $checks, $failures;
    $checks++;
    try {
        $check();
    } catch (Throwable $error) {
        $failures[] = $label . ': ' . get_class($error) . ': ' . $error->getMessage();
    }
}

$links = [];
function pathsLink(string $target, string $link): void
{
    global $links;
    if (DIRECTORY_SEPARATOR === '\\') {
        $command = "New-Item -ItemType Junction -Path '" . str_replace("'", "''", $link)
            . "' -Target '" . str_replace("'", "''", $target) . "' -ErrorAction Stop | Out-Null";
        $process = proc_open(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', $command],
            [1 => ['pipe', 'w'], 2 => ['pipe', 'w']], $pipes,
            null, null, ['bypass_shell' => true]);
        $output = stream_get_contents($pipes[1]) . stream_get_contents($pipes[2]);
        fclose($pipes[1]);
        fclose($pipes[2]);
        if (proc_close($process) !== 0) {
            throw new RuntimeException('Unable to create test junction: ' . $output);
        }
    } elseif (!symlink($target, $link)) {
        throw new RuntimeException('Unable to create test symlink');
    }
    $links[] = $link;
}

try {
    $_SERVER['QUERY_STRING'] = '';
    pathsCheck('configuration precedence stays shallow and deterministic', function () use ($root): void {
        file_put_contents($root . '/config/config.yml', "site_title: Main\ncustom: { first: main }\n");
        file_put_contents($root . '/config/a.yml', "site_title: A\ncustom: { second: a }\nextra_value: first\n");
        file_put_contents($root . '/config/z.yml', "extra_value: last\n");
        $pico = pathsPico(['site_title' => 'Override']);
        $pico->run();
        pathsEqual('Override', $pico->getConfig('site_title'), 'setConfig wins');
        pathsEqual(['first' => 'main'], $pico->getConfig('custom'), 'shallow mapping precedence');
        pathsEqual('first', $pico->getConfig('extra_value'), 'earliest file wins');
        unlink($root . '/config/config.yml');
        unlink($root . '/config/a.yml');
        unlink($root . '/config/z.yml');
    });
    foreach (['content_dir' => [], 'assets_dir' => [], 'theme' => [], 'content_ext' => '',
              'rewrite_url' => 'false', 'debug' => 'false'] as $key => $value) {
        pathsCheck('useful diagnostic for ' . $key, function () use ($key, $value): void {
            try {
                pathsPico([$key => $value])->run();
            } catch (RuntimeException $error) {
                if (strpos($error->getMessage(), 'configuration') !== false && strpos($error->getMessage(), $key) !== false) {
                    return;
                }
                throw $error;
            }
            throw new RuntimeException('Invalid configuration was silently accepted');
        });
    }
    pathsCheck('directory called zero is accepted', function (): void {
        pathsEqual('<h1>Zero directory</h1>', pathsPico(['content_dir' => '0'])->run(), 'zero content directory');
    });
    pathsCheck('malformed configuration YAML fails explicitly', function () use ($root): void {
        file_put_contents($root . '/config/config.yml', "broken: [\n");
        try {
            pathsPico()->run();
            throw new RuntimeException('Malformed config YAML accepted');
        } catch (Symfony\Component\Yaml\Exception\ParseException $expected) {
            // Invalid YAML remains distinguishable from type/configuration diagnostics.
        } finally {
            unlink($root . '/config/config.yml');
        }
    });
    pathsCheck('malformed nonrequested front matter does not break other pages', function () use ($root): void {
        file_put_contents($root . '/content/broken.md', "---\nBroken: [\n---\nBody\n");
        $pico = pathsPico();
        $pico->run();
        pathsEqual(true, isset($pico->getPages()['broken']['meta']['YAML_ParseError']), 'record parser error');
        $_SERVER['QUERY_STRING'] = 'broken';
        try {
            pathsPico()->run();
            throw new RuntimeException('Requested malformed front matter was silently accepted');
        } catch (Symfony\Component\Yaml\Exception\ParseException $expected) {
            // A requested invalid page still gives the publisher a parser diagnostic.
        } finally {
            $_SERVER['QUERY_STRING'] = '';
        }
        unlink($root . '/content/broken.md');
    });
    pathsCheck('encoded and backslash traversals remain inside content', function (): void {
        foreach (['..%2Foutside', 'nested%5C..%5C..%5Coutside', '%252e%252e%252foutside'] as $query) {
            $_SERVER['QUERY_STRING'] = $query;
            $pico = pathsPico();
            $html = $pico->run();
            pathsEqual(true, $pico->is404Content(), 'traversal route returns not-found content');
            pathsEqual(false, strpos($html, 'PRIVATE_OUTSIDE_SENTINEL') !== false, 'no outside file rendered');
        }
        $_SERVER['QUERY_STRING'] = '';
    });
    pathsLink($root . '/shared', $root . '/content/alias-one');
    pathsLink($root . '/shared', $root . '/content/alias-two');
    pathsLink($root . '/content', $root . '/content/nested/back');
    pathsCheck('cycles stop while two trusted external aliases remain separate', function () use ($root): void {
        $pico = pathsPico();
        $files = $pico->getFiles($root . '/content', '.md');
        $relative = array_map(function ($file) use ($root): string {
            return substr($file, strlen($root . '/content/'));
        }, $files);
        sort($relative);
        pathsEqual(['alias-one/note.md', 'alias-two/note.md', 'index.md', 'nested/page.md'], $relative,
            'finite traversal with logical alias paths');
        $pico->directoryCalls = 0;
        pathsEqual($files, $pico->getFiles($root . '/content', '.md'), 'active path stack is cleaned after traversal');
    });
    pathsCheck('active traversal stack is restored after exceptions', function () use ($root): void {
        $pico = pathsPico();
        $pico->failAt = 'nested';
        try {
            $pico->getFiles($root . '/content', '.md');
            throw new LogicException('Traversal exception was not injected');
        } catch (RuntimeException $expected) {
            pathsEqual('Injected traversal exception', $expected->getMessage(), 'expected exception');
        }
        $pico->failAt = null;
        $pico->directoryCalls = 0;
        pathsEqual(4, count($pico->getFiles($root . '/content', '.md')), 'complete second traversal');
    });
} finally {
    foreach (array_reverse($links) as $link) {
        DIRECTORY_SEPARATOR === '\\' ? rmdir($link) : unlink($link);
    }
    $iterator = new RecursiveIteratorIterator(new RecursiveDirectoryIterator($root,
        FilesystemIterator::SKIP_DOTS), RecursiveIteratorIterator::CHILD_FIRST);
    foreach ($iterator as $file) {
        $file->isDir() ? rmdir($file->getPathname()) : unlink($file->getPathname());
    }
    rmdir($root);
}
foreach ($failures as $failure) {
    fwrite(STDERR, "FAIL " . $failure . "\n");
}
if ($failures) {
    exit(1);
}
echo $checks . " path/configuration groups passed, including real " . (DIRECTORY_SEPARATOR === '\\' ? 'junctions' : 'symlinks') . "\n";
