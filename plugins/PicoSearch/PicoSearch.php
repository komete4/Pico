<?php
/**
 * Optional Pico Search adaptation for the bilingual Pico Revival handbook.
 *
 * Original author: Pontus Horn af Rantzien, https://pontushorn.me
 * Upstream: https://github.com/PontusHorn/Pico-Search/tree/e82ba7204a90b08bb5ad616e011a2b58fe55f850
 * Ranking and apply_search interface adapted from upstream 40-PicoSearch.php.
 * Its MIT copyright and permission notice are preserved verbatim in LICENSE.
 *
 * @author Pontus Horn
 * @license https://opensource.org/licenses/MIT
 */

declare(strict_types=1);

use Twig\Environment;
use Twig\Loader\ChainLoader;
use Twig\Loader\FilesystemLoader;
use Twig\TwigFilter;

class PicoSearch extends AbstractPicoPlugin
{
    public const API_VERSION = 4;

    protected $enabled = false;
    private ?string $searchPage = null;
    private string $searchTerms = '';
    private ?array $searchPageIds = null;

    /** A named GET bridge survives browsers replacing a form action's query. */
    public function onRequestUrl(string &$url): void
    {
        $bridge = $_GET['pico_search_page'] ?? null;
        $target = is_string($bridge) ? $this->searchTarget($bridge) : null;
        if ($target !== null) {
            header('Location: ' . $this->getPico()->getPageUrl($target, ['q' => $this->readTerms()]), true, 302);
            exit;
        }
        $target = $this->searchTarget($url);
        if ($target !== null) {
            $this->searchPage = $target;
            $this->searchTerms = $this->readTerms();
        }
    }

    public function onMetaHeaders(array &$headers): void
    {
        $headers['Search'] = 'search';
        $headers['Sitemap'] = 'sitemap';
    }

    /** Keep navigation intact: only the explicit Twig filter returns matches. */
    public function applySearch(array $pages): array
    {
        $pico = $this->getPico();
        if ($this->searchPage === null || $this->searchTerms === '' || $pico->is404Content()) {
            return [];
        }
        $current = $pico->getCurrentPage();
        if (!$current || $current['id'] !== $this->searchPage) {
            return [];
        }
        $language = $this->pageLanguage($current);
        if ($language === '') {
            return [];
        }
        $inventory = $pico->getPages() ?? [];
        $excludes = $pico->getConfig('search_excludes', []);
        $excludes = is_array($excludes) ? $excludes : [];
        $results = [];
        foreach ($pages as $candidate) {
            $id = is_array($candidate) ? ($candidate['id'] ?? null) : null;
            // Read the final inventory, not stale snapshots retained by a caller.
            // Respect input subsets, but never restore a page another plugin removed.
            if (!is_string($id) || !isset($inventory[$id]) || in_array($id, $excludes, true)) {
                continue;
            }
            $page = $inventory[$id];
            if (!$this->isEligible($page) || $this->pageLanguage($page) !== $language) {
                continue;
            }
            $page['search_rank'] = $this->getSearchRankForPage($page);
            if ($page['search_rank'] > 0) {
                $results[$id] = $page;
            }
        }
        uasort($results, static function (array $a, array $b): int {
            return $b['search_rank'] <=> $a['search_rank'];
        });
        return $results;
    }

    /** Original ranking: exact title 5; title tokens + body tokens weighted 0.2. */
    public function getSearchRankForPage(array $page): float
    {
        $title = is_scalar($page['title'] ?? null) ? (string) $page['title'] : '';
        $escaped = preg_quote($this->searchTerms, '/');
        if ($this->searchTerms !== '' && preg_match("/\b$escaped\b/iu", $title) === 1) {
            return 5;
        }
        $terms = preg_split('/\s+/u', $this->searchTerms, -1, PREG_SPLIT_NO_EMPTY) ?: [];
        $keyTerms = array_filter($terms, fn(string $term): bool => !$this->isLowValueWord($term));
        if ($keyTerms) {
            $terms = $keyTerms;
        }
        // Same delimiters as Pico's parser, without prepareFileContent()'s
        // %meta.*% substitution: YAML values must not re-enter body matches.
        $raw = is_string($page['raw_content'] ?? null) ? $page['raw_content'] : '';
        $pattern = "/^(?:\xEF\xBB\xBF)?(\/(\*)|---)[[:blank:]]*(?:\r)?\n"
            . "(?:(.*?)(?:\r)?\n)?(?(2)\*\/|---)[[:blank:]]*(?:(?:\r)?\n|$)/s";
        $body = preg_replace($pattern, '', $raw, 1) ?? '';
        $rank = 0.0;
        foreach ($terms as $term) {
            $rank += $this->getSearchRankForString($term, $title)
                + $this->getSearchRankForString($term, $body) * 0.2;
        }
        return $rank;
    }

    /** Preserve upstream full-word, prefix and in-word weights and caps. */
    public function getSearchRankForString(string $term, string $content): float
    {
        $value = $this->isLowValueWord($term) ? 0.2 : 1;
        $escaped = preg_quote($term, '/');
        $full = preg_match_all("/\b$escaped\b/iu", $content) ?: 0;
        if ($full > 0) {
            return min($full, 3) * $value;
        }
        $prefix = preg_match_all("/\b$escaped\B/iu", $content) ?: 0;
        if ($prefix > 0) {
            return min($prefix, 3) * 0.5 * $value;
        }
        return min(preg_match_all("/\B$escaped\B/iu", $content) ?: 0, 3) * 0.05 * $value;
    }

    public function isLowValueWord(string $word): bool
    {
        $words = $this->getPluginConfig('low_value_words', []);
        return is_array($words) && in_array(mb_strtolower($word, 'UTF-8'), $words, true);
    }

    public function onTwigRegistered(Environment &$twig): void
    {
        $twig->addFilter(new TwigFilter('apply_search', [$this, 'applySearch']));
        $loader = $twig->getLoader();
        if ($loader instanceof FilesystemLoader) {
            $loader->addPath(__DIR__ . '/theme');
        } else {
            $twig->setLoader(new ChainLoader([$loader, new FilesystemLoader(__DIR__ . '/theme')]));
        }
    }

    public function onPageRendering(string &$template, array &$variables): void
    {
        $pico = $this->getPico();
        $page = $pico->getCurrentPage();
        $variables['search_terms'] = $this->searchTerms;
        if ($this->searchPage === null || $pico->is404Content() || !$page || $page['id'] !== $this->searchPage) {
            return;
        }
        $variables['pico_search'] = [
            'page' => $this->searchPage,
            'language' => $this->pageLanguage($page),
            'query' => $this->searchTerms,
            'action' => $pico->isUrlRewritingEnabled() ? $page['url'] : $pico->getBaseUrl(),
            'bridge' => !$pico->isUrlRewritingEnabled(),
        ];
        // Examples intentionally have no Template header: without this optional
        // plugin they remain ordinary Markdown instead of failing Twig loading.
        if (!is_string($page['meta']['template'] ?? null) || $page['meta']['template'] === '') {
            $template = 'pico-search.twig';
        }
    }

    private function isEligible(array $page): bool
    {
        $id = $page['id'] ?? '';
        $meta = $page['meta'] ?? [];
        $url = $page['url'] ?? '';
        if (!is_string($id) || !is_array($meta) || !is_string($url)
            || in_array($id, $this->searchPages(), true) || basename($id) === '404'
            || preg_match('~(?:^|/)[_.]~', $id) || !empty($page['hidden'])
            || !empty($meta['YAML_ParseError']) || ($meta['search'] ?? $meta['Search'] ?? null) === false
            || ($meta['sitemap'] ?? $meta['Sitemap'] ?? null) === false
            || !str_starts_with($url, $this->getPico()->getBaseUrl())
            || preg_match('/[\x00-\x20\x7f]/', $url) || parse_url($url, PHP_URL_FRAGMENT) !== null) {
            return false;
        }
        $robots = $meta['robots'] ?? '';
        if (is_array($robots)) {
            $robots = implode(',', array_filter($robots, 'is_scalar'));
        }
        return !preg_match('/(?:^|[,\s])(?:noindex|none)(?:$|[,\s])/i', is_scalar($robots) ? (string) $robots : '');
    }

    private function pageLanguage(array $page): string
    {
        $language = $page['meta']['Language'] ?? '';
        if ($language === '') {
            $language = $this->getPico()->getConfig('language', 'en');
            if (!is_string($language) || trim($language) === '') {
                $language = 'en';
            }
        }
        return is_string($language) ? strtolower(trim($language)) : '';
    }

    private function searchPages(): array
    {
        if ($this->searchPageIds !== null) {
            return $this->searchPageIds;
        }
        $pages = $this->getPluginConfig('pages', ['es' => 'search', 'en' => 'en/search']);
        $resolved = [];
        foreach (is_array($pages) ? $pages : [] as $id) {
            if (!is_string($id) || $id === '' || $this->isPrivateId($id)) {
                continue;
            }
            $file = $this->getPico()->resolveFilePath($id);
            $actualId = $this->getPico()->getPageId($file);
            if (is_file($file) && $actualId !== null && !$this->isPrivateId($actualId)) {
                $resolved[$actualId] = $actualId;
            }
        }
        return $this->searchPageIds = array_values($resolved);
    }

    /** Match Pico's real page IDs and their directory-index route aliases. */
    private function searchTarget(string $route): ?string
    {
        if ($this->isPrivateId($route)) {
            return null;
        }
        $id = $this->getPico()->getPageId($this->getPico()->resolveFilePath($route));
        return $id !== null && in_array($id, $this->searchPages(), true) ? $id : null;
    }

    private function isPrivateId(string $id): bool
    {
        return (bool) preg_match('~(?:^|/)[_.]|[\\\\\x00\r\n]~', $id);
    }

    private function readTerms(): string
    {
        $query = $_GET['q'] ?? '';
        if (!is_string($query) || !mb_check_encoding($query, 'UTF-8') || preg_match('/[\x00-\x1f\x7f]/', $query)) {
            return '';
        }
        return mb_substr(trim($query), 0, 200, 'UTF-8');
    }
}
