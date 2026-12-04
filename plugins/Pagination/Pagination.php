<?php
/**
 * Pico Pagination Plugin
 *
 * @author Andrew Meyer
 * @link http://rewdy.com
 * @license http://opensource.org/licenses/MIT
 * @version 1.7
 *
 * Adapted for Pico API 4 / Twig 3 from rewdy/Pico-Pagination at
 * 1d15849f4946c62490f25c3b33a3069ddc0d5649 (10-Pagination.php).
 * The original attribution and MIT declaration above are retained. See NOTICE.md.
 */

declare(strict_types=1);

use Twig\Environment;
use Twig\TwigFilter;

class Pagination extends AbstractPicoPlugin
{
    public const API_VERSION = 4;

    protected $enabled = false;

    public function onTwigRegistered(Environment &$twig): void
    {
        $twig->addFilter(new TwigFilter('paginate', [$this, 'paginate']));
    }

    public function onPageRendering(string &$template, array &$variables): void
    {
        // A guarded method call remains valid when the plugin is absent.
        // Twig validates filter names even inside an unexecuted conditional.
        $variables['pico_pagination'] = $this;
    }

    /**
     * Count and slice only the ordered collection supplied by the template.
     * This never changes Pico's global pages or chooses an editorial filter.
     */
    public function paginate(array $pages): array
    {
        $limit = $this->limit();
        $totalItems = count($pages);
        $totalPages = $totalItems > 0 ? intdiv($totalItems - 1, $limit) + 1 : 0;
        $query = $this->queryState();
        $currentPage = $this->pageNumber($query['page'], $totalPages);
        // Clamping before multiplication bounds the offset by the collection size.
        $offset = $totalPages > 0 ? ($currentPage - 1) * $limit : 0;
        $current = $this->getPico()->getCurrentPage();
        $archive = is_array($current) && is_string($current['id'] ?? null) ? $current['id'] : null;

        return [
            'pages' => array_slice($pages, $offset, $limit, true),
            'current_page' => $currentPage,
            'total_pages' => $totalPages,
            'total_items' => $totalItems,
            'limit' => $limit,
            'next_url' => $archive !== null && $currentPage < $totalPages
                ? $this->pageUrl($archive, $currentPage + 1, $query['context']) : null,
            'previous_url' => $archive !== null && $totalPages > 0 && $currentPage > 1
                ? $this->pageUrl($archive, $currentPage - 1, $query['context']) : null,
        ];
    }

    private function limit(): int
    {
        $value = $this->getPluginConfig('limit', $this->getPico()->getConfig('pagination_limit', 5));
        if (!is_int($value) && !is_string($value)) {
            return 5;
        }
        $limit = filter_var($value, FILTER_VALIDATE_INT, ['options' => ['min_range' => 1]]);
        return $limit !== false ? $limit : 5;
    }

    /** Preserve raw context; only Pagination's own parameter is interpreted. */
    private function queryState(): array
    {
        $query = $_SERVER['QUERY_STRING'] ?? '';
        if (!is_string($query) || $query === '') {
            return ['page' => null, 'context' => ''];
        }
        $parts = explode('&', $query);
        if (!str_contains($parts[0], '=')) {
            array_shift($parts);
        }
        $page = null;
        $context = [];
        foreach ($parts as $part) {
            $pair = explode('=', $part, 2);
            $name = urldecode($pair[0]);
            if ($name === 'page') {
                $page = urldecode($pair[1] ?? '');
            } elseif (str_starts_with($name, 'page[')) {
                // Array-valued page input is invalid, as before.
                $page = null;
            } else {
                // Do not normalize dotted names, collapse duplicates or re-encode.
                $context[] = $part;
            }
        }
        return ['page' => $page, 'context' => implode('&', $context)];
    }

    /** Decimal-string comparison also safely clamps values beyond PHP_INT_MAX. */
    private function pageNumber($value, int $totalPages): int
    {
        if ($totalPages === 0 || !is_string($value) || !preg_match('/^[0-9]+$/D', $value)) {
            return 1;
        }
        $digits = ltrim($value, '0');
        if ($digits === '') {
            return 1;
        }
        $maximum = (string) $totalPages;
        if (strlen($digits) > strlen($maximum)
            || (strlen($digits) === strlen($maximum) && strcmp($digits, $maximum) > 0)) {
            return $totalPages;
        }
        return (int) $digits;
    }

    private function pageUrl(string $archive, int $page, string $context): string
    {
        $pico = $this->getPico();
        // Without an explicit query route, Pico treats a leading bare flag as
        // a page ID. Name only that first component, retaining all later bytes.
        $needsNamedContext = $pico->isUrlRewritingEnabled() || in_array($archive, ['', 'index'], true);
        if ($context !== '' && $needsNamedContext) {
            $parts = explode('&', $context, 2);
            if (!str_contains($parts[0], '=')) {
                $context = $parts[0] . '=' . (isset($parts[1]) ? '&' . $parts[1] : '');
            }
        }
        // The first page has the archive's normal canonical route.
        if ($page > 1) {
            $context .= ($context !== '' ? '&' : '') . 'page=' . $page;
        }
        // getPageUrl() otherwise drops the falsey string '0'. The explicit
        // query route makes this flag unambiguous; keep its original spelling.
        if ($context === '0') {
            return $pico->getPageUrl($archive) . '&0';
        }
        return $pico->getPageUrl($archive, $context);
    }
}
