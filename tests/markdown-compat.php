<?php
declare(strict_types=1);

// Run --baseline before updating the historical parser pair. Normal mode also
// rejects parser deprecations on supported PHP versions.
$baseline = in_array('--baseline', $argv, true);
error_reporting(E_ALL);
$deprecations = [];
set_error_handler(function (int $severity, string $message, string $file, int $line) use ($baseline, &$deprecations): bool {
    if ($baseline && ($severity === E_DEPRECATED || $severity === E_USER_DEPRECATED)) {
        $deprecations[] = $message;
        return true;
    }
    throw new ErrorException($message, 0, $severity, $file, $line);
});
require dirname(__DIR__) . '/vendor/autoload.php';

$checks = 0;
function sameMarkdown($expected, $actual, string $label): void
{
    global $checks;
    if ($expected !== $actual) {
        throw new RuntimeException($label . ': expected ' . var_export($expected, true)
            . ', got ' . var_export($actual, true));
    }
    $checks++;
}

$pico = new Pico(__DIR__ . '/fixtures/site', 'config/', 'plugins/', 'themes/', false);
$pico->setConfig(['base_url' => 'http://localhost/', 'rewrite_url' => false, 'debug' => false]);
$pico->run();
$parser = $pico->getParsedown();
sameMarkdown(true, $parser instanceof ParsedownExtra, 'default Pico parser includes Markdown Extra');
sameMarkdown('<h1>Café</h1>' . "\n" . '<p>Hello <strong>world</strong> &amp; <em>Pico</em>.</p>',
    $pico->parseFileContent("# Café\n\nHello **world** & *Pico*.", false), 'real Pico rendering');
sameMarkdown('<p><a href="https://example.org/">A &amp; B</a></p>',
    $parser->text('[A & B](https://example.org/)'), 'links and escaping');
sameMarkdown('<pre><code class="language-php">&lt;?php echo 1;</code></pre>',
    $parser->text("```php\n<?php echo 1;\n```"), 'fenced code');
sameMarkdown('<h2 id="intro">Intro</h2>', $parser->text('## Intro {#intro}'), 'Extra heading IDs');
sameMarkdown('<dl>' . "\n" . '<dt>Term</dt>' . "\n" . '<dd>Definition</dd>' . "\n" . '</dl>',
    $parser->text("Term\n: Definition"), 'Extra definition lists');
sameMarkdown('<p><abbr title="Hyper Text Markup Language">HTML</abbr> works.</p>',
    $parser->text("*[HTML]: Hyper Text Markup Language\n\nHTML works."), 'Extra abbreviations');
sameMarkdown('<div>' . "\n" . '<p><strong>Inside</strong></p>' . "\n" . '</div>',
    $parser->text("<div markdown=\"1\">\n**Inside**\n</div>"), 'Markdown inside HTML');
$table = $parser->text("| Name | Value |\n| --- | ---: |\n| Café | 2 |");
sameMarkdown(true, strpos($table, '<th>Name</th>') !== false
    && strpos($table, '<td>Café</td>') !== false
    && strpos($table, '<td style="text-align: right;">2</td>') !== false, 'Extra Unicode table');
$footnotes = $parser->text("One[^a], two[^b].\n\n[^b]: Second.\n[^a]: First.");
sameMarkdown(true, strpos($footnotes, 'href="#fn:a"') !== false
    && strpos($footnotes, 'id="fn:a"') !== false
    && strpos($footnotes, 'href="#fnref1:a"') !== false
    && strpos($footnotes, 'id="fn:b"') !== false, 'multiple Extra footnotes and backlinks');
sameMarkdown('<div>Trusted author HTML</div>', $parser->text('<div>Trusted author HTML</div>'), 'trusted raw HTML retained');

// Deliberate upstream 1.8 rendering changes: record both sides explicitly.
sameMarkdown($baseline ? '<ul>' . "\n" . '<li>one</li>' . "\n" . '<li>two</li>' . "\n" . '</ul>'
    : '<ul>' . "\n" . '<li>one</li>' . "\n" . '</ul>' . "\n" . '<ul>' . "\n" . '<li>two</li>' . "\n" . '</ul>',
    $parser->text("* one\n- two"), 'mixed list markers split in 1.8');
sameMarkdown($baseline ? '<p>#</p>' : '<h1></h1>', $parser->text('#'), 'empty ATX headings in 1.8');
sameMarkdown($baseline ? '<blockquote>' . "\n" . '<p>one</p>' . "\n" . '<p>two</p>' . "\n" . '</blockquote>'
    : '<blockquote>' . "\n" . '<p>one</p>' . "\n" . '</blockquote>' . "\n" . '<blockquote>' . "\n" . '<p>two</p>' . "\n" . '</blockquote>',
    $parser->text("> one\n\n> two"), 'separate blockquotes in 1.8');

restore_error_handler();
echo $checks . ' Markdown compatibility checks passed (' . Parsedown::version . ' + Extra '
    . ParsedownExtra::version . ')' . "\n";
if ($baseline) {
    echo count($deprecations) . " historical parser deprecations observed\n";
}
