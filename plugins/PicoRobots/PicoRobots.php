<?php
/**
 * Pico robots plugin — optional automatic sitemap for Pico Revival.
 *
 * Adapted from Daniel Rudolf's PicoRobots 1.0.0 (MIT):
 * https://github.com/PhrozenByte/pico-robots/tree/c3929fc58057103080a3daf04c4b22156217aee8
 * The upstream attribution and MIT license are retained in LICENSE.
 *
 * This adaptation generates sitemap.xml only. The owner's robots.txt and
 * static crawler documents remain under the owner's control.
 *
 * @author Daniel Rudolf
 * @license https://opensource.org/licenses/MIT The MIT License
 * @version 1.1.0-revival
 */

declare(strict_types=1);

use Twig\Environment as TwigEnvironment;
use Twig\Loader\ChainLoader;
use Twig\Loader\FilesystemLoader;

class PicoRobots extends AbstractPicoPlugin
{
    public const API_VERSION = 4;

    /** Installing the plugin does not enable it. */
    protected $enabled = false;

    /** @var array[]|null Sitemap records for this request, not a disk cache. */
    protected ?array $sitemap = null;

    /** Match the upstream lifecycle: do no extra work on ordinary pages. */
    public function onRequestUrl(string &$requestUrl): void
    {
        $static = $this->getPico()->getRootDir() . 'sitemap.xml';
        if ($requestUrl !== 'sitemap.xml' || file_exists($static) || is_link($static)) {
            $this->setEnabled(false);
        }
    }

    public function onMetaHeaders(array &$headers): void
    {
        $headers['Sitemap'] = 'sitemap';
    }

    /** Keep filesystem lastmod from upstream, including the home page. */
    public function onSinglePageLoaded(?array &$pageData): void
    {
        if ($pageData === null || !$this->isEligiblePage($pageData)) {
            return;
        }

        if (!isset($pageData['modificationTime'])) {
            $file = $this->getPico()->getConfig('content_dir') . $pageData['id']
                . $this->getPico()->getConfig('content_ext');
            // A concurrent edit/removal must not put a PHP warning in the XML.
            $mtime = @filemtime($file);
            if ($mtime !== false) {
                $pageData['modificationTime'] = $mtime;
            }
        }
    }

    public function onPageRendering(string &$twigTemplate, array &$twigVariables): void
    {
        if ($this->getPico()->getRequestUrl() !== 'sitemap.xml') {
            return;
        }
        // Pico loaded the normal missing-page fallback before the inventory.
        // Replace its explicit HTTP status line, as the upstream plugin did;
        // mixing that status line with http_response_code() can retain 404.
        header(($_SERVER['SERVER_PROTOCOL'] ?? 'HTTP/1.1') . ' 200 OK', true, 200);
        header('Content-Type: application/xml; charset=utf-8');
        // The inventory is rebuilt on every HTTP request. Revalidating the
        // endpoint must not reuse a cached sitemap after a Markdown edit.
        header('Cache-Control: no-store');
        $twigTemplate = 'sitemap.twig';
        $twigVariables['sitemap'] = $this->getSitemap();
    }

    /** Theme-owned sitemap.twig still takes precedence over this fallback. */
    public function onTwigRegistered(TwigEnvironment &$twig): void
    {
        $loader = $twig->getLoader();
        if ($loader instanceof FilesystemLoader) {
            $loader->addPath(__DIR__ . '/theme');
        } else {
            $twig->setLoader(new ChainLoader([$loader, new FilesystemLoader(__DIR__ . '/theme')]));
        }
    }

    /**
     * Return upstream-shaped records, using Pico's actual canonical page URL.
     * No extra URLs are invented from translation pairs or config strings.
     *
     * @return array[]
     */
    public function getSitemap(): array
    {
        if ($this->sitemap === null) {
            $this->sitemap = [];
            $allowedUrls = [];
            foreach ($this->getPico()->getPages() ?? [] as $page) {
                if (!$this->isEligiblePage($page)) {
                    continue;
                }

                $allowedUrls[$page['url']] = true;
                $options = is_array($page['meta']['sitemap'] ?? null) ? $page['meta']['sitemap'] : [];
                $lastmod = array_key_exists('lastmod', $options)
                    ? $options['lastmod'] : ($page['modificationTime'] ?? null);
                $this->sitemap[] = $this->normalizeRecord([
                    'url' => $page['url'],
                    'modificationTime' => $lastmod,
                    'changeFrequency' => $options['changefreq'] ?? null,
                    'priority' => $options['priority'] ?? null,
                ]);
            }

            // Retain the original extension event for record metadata. Its
            // output cannot reintroduce a private or non-canonical page URL.
            $this->getPico()->triggerEvent('onSitemap', [&$this->sitemap]);
            $unique = [];
            foreach ($this->sitemap as $record) {
                if (!is_array($record) || !is_string($record['url'] ?? null)
                    || !isset($allowedUrls[$record['url']]) || isset($unique[$record['url']])) {
                    continue;
                }
                $unique[$record['url']] = $this->normalizeRecord($record);
            }
            $this->sitemap = array_values($unique);
        }

        return $this->sitemap;
    }

    protected function isEligiblePage(array $page): bool
    {
        $id = $page['id'] ?? null;
        $url = $page['url'] ?? null;
        $meta = $page['meta'] ?? [];
        $baseUrl = $this->getPico()->getBaseUrl();
        // /index aliases and plugin-added records can resolve to either XML
        // endpoint URL even when their page ID is not literally sitemap.xml.
        if (!is_string($id) || !is_string($url) || !is_array($meta)
            || $id === 'sitemap.xml' || basename($id) === '404'
            || in_array($url, [$baseUrl . 'sitemap.xml', $baseUrl . '?sitemap.xml'], true)
            || !empty($page['hidden']) || preg_match('~(?:^|/)[_.]~', $id)
            || !empty($meta['YAML_ParseError']) || ($meta['sitemap'] ?? null) === false
            || !str_starts_with($url, $baseUrl)
            || !in_array(strtolower((string) parse_url($url, PHP_URL_SCHEME)), ['http', 'https'], true)
            || preg_match('/[\x00-\x20\x7f]/', $url) || parse_url($url, PHP_URL_FRAGMENT) !== null) {
            return false;
        }

        $robots = $meta['robots'] ?? '';
        if (is_array($robots)) {
            $robots = implode(',', array_filter($robots, 'is_scalar'));
        }
        return !preg_match('/(?:^|[,\s])(?:noindex|none)(?:$|[,\s])/i', is_scalar($robots) ? (string) $robots : '');
    }

    /** Validate optional upstream lastmod/changefreq/priority fields. */
    protected function normalizeRecord(array $record): array
    {
        $lastmod = $record['modificationTime'] ?? null;
        if (!is_int($lastmod)) {
            $lastmod = is_string($lastmod) && $lastmod !== '' ? strtotime($lastmod) : false;
        }
        $frequency = $record['changeFrequency'] ?? null;
        $frequencies = ['always', 'hourly', 'daily', 'weekly', 'monthly', 'yearly', 'never'];
        $priority = $record['priority'] ?? null;
        $priority = is_numeric($priority) && is_finite((float) $priority)
            ? min(max(round((float) $priority, 1), 0), 1) : null;

        return [
            'url' => $record['url'],
            'modificationTime' => $lastmod === false ? null : $lastmod,
            'changeFrequency' => in_array($frequency, $frequencies, true) ? $frequency : null,
            'priority' => $priority,
        ];
    }
}
