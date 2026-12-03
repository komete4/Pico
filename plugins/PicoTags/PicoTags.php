<?php
/**
 * Optional Pico Tags adaptation for Pico Revival (API 4 / Twig 3).
 *
 * Original author: Pontus Horn af Rantzien, https://pontushorn.me
 * Upstream: https://github.com/PontusHorn/Pico-Tags/tree/197b50dd3cea5fe2174381f377afcf7774f4ec32
 * Retains the Tags / Filter metadata and apply_tag_filter / get_all_tags APIs.
 * The original MIT copyright and permission notice are unchanged in LICENSE.
 *
 * @author Pontus Horn
 * @license https://opensource.org/licenses/MIT
 */

declare(strict_types=1);

use Twig\Environment;
use Twig\TwigFilter;
use Twig\TwigFunction;

class PicoTags extends AbstractPicoPlugin
{
    public const API_VERSION = 4;

    protected $enabled = false;

    public function onMetaHeaders(array &$headers): void
    {
        $headers['Tags'] = 'tags';
        $headers['Filter'] = 'filter';
    }

    public function onMetaParsed(array &$meta): void
    {
        $meta['tags'] = self::parseTags($meta['tags'] ?? null);
        $meta['filter'] = self::parseTags($meta['filter'] ?? null);
    }

    /** Match any selected tag; retain the caller's subset, keys and order. */
    public function applyTagFilter(array $pages): array
    {
        $current = $this->getPico()->getCurrentPage();
        $filter = self::parseTags($current['meta']['filter'] ?? $current['meta']['Filter'] ?? null);
        if ($filter === []) {
            return $pages;
        }

        return array_filter($pages, static function ($page) use ($filter): bool {
            if (!is_array($page)) {
                return false;
            }
            $tags = self::parseTags($page['meta']['tags'] ?? $page['meta']['Tags'] ?? null);
            return array_intersect($filter, $tags) !== [];
        });
    }

    public function onTwigRegistered(Environment &$twig): void
    {
        $twig->addFilter(new TwigFilter('apply_tag_filter', [$this, 'applyTagFilter']));
        $twig->addFunction(new TwigFunction('get_all_tags', [$this, 'getAllTags']));
    }

    /** Guarding this helper lets a theme also compile without the plugin. */
    public function onPageRendering(string &$template, array &$variables): void
    {
        $variables['pico_tags'] = $this;
    }

    /** Read the final inventory, including changes made by later page plugins. */
    public function getAllTags(): array
    {
        $tags = [];
        foreach ($this->getPico()->getPages() ?? [] as $page) {
            if (is_array($page)) {
                foreach (self::parseTags($page['meta']['tags'] ?? $page['meta']['Tags'] ?? null) as $tag) {
                    if (!in_array($tag, $tags, true)) {
                        $tags[] = $tag;
                    }
                }
            }
        }
        return $tags;
    }

    /** CSV strings or YAML string sequences; an empty selection is a no-op. */
    private static function parseTags(mixed $value): array
    {
        $items = is_string($value) ? explode(',', $value)
            : (is_array($value) && array_is_list($value) ? $value : []);
        $tags = [];
        foreach ($items as $item) {
            if (!is_string($item)) {
                continue;
            }
            $tag = trim($item);
            if ($tag !== '' && !in_array($tag, $tags, true)) {
                $tags[] = $tag;
            }
        }
        return $tags;
    }
}
