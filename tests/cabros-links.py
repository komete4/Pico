#!/usr/bin/env python3
"""Read-only loopback link/resource crawl. Standard library only; MIT.

Example:
    python tests/cabros-links.py --url http://127.0.0.1:8086/ \
        --url http://127.0.0.1:8087/ --output artifacts/http-links.json

Visits same-origin href/src links, including query routes and canonical URLs.
Checks referenced fragments against actual HTML ids/named anchors. External
navigation links are counted but never fetched; external rendering assets fail.
"""

import argparse
from collections import deque
from datetime import datetime, timezone
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import quote, unquote, urldefrag, urljoin, urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, newurl):
        return None


class Document(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs = []
        self.ids = set()
        self.base = None

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if attrs.get('id'):
            self.ids.add(attrs['id'])
        if tag == 'a' and attrs.get('name'):
            self.ids.add(attrs['name'])
        if tag == 'base' and attrs.get('href') and self.base is None:
            self.base = attrs['href']
        if attrs.get('href') and tag != 'base':
            rel = attrs.get('rel', '').lower().split()
            resource = tag not in ('a', 'area') and 'canonical' not in rel
            self.refs.append((attrs['href'], resource, tag + '[href]'))
        if attrs.get('src'):
            self.refs.append((attrs['src'], True, tag + '[src]'))
        if attrs.get('poster'):
            self.refs.append((attrs['poster'], True, tag + '[poster]'))
        if tag == 'object' and attrs.get('data'):
            self.refs.append((attrs['data'], True, 'object[data]'))
        if attrs.get('srcset'):
            # Data URLs contain commas and are self-contained, so do not split.
            if not attrs['srcset'].lstrip().startswith('data:'):
                for candidate in attrs['srcset'].split(','):
                    parts = candidate.strip().split()
                    if parts:
                        self.refs.append((parts[0], True, tag + '[srcset]'))


def origin(url):
    parts = urlsplit(url)
    return parts.scheme.lower(), parts.hostname, parts.port


def safe_url(url):
    parts = urlsplit(url)
    return urlunsplit((parts.scheme, parts.netloc,
                      quote(parts.path, safe='/%:@!$&\'()*+,;=-._~'),
                      quote(parts.query, safe='/%?:@!$&\'()*+,;=-._~'), ''))


def css_refs(text):
    refs = re.findall(r'url\(\s*[\'\"]?([^\'\"\)]+)', text, re.I)
    refs += re.findall(r'@import\s+[\'\"]([^\'\"]+)', text, re.I)
    return [(value.strip(), True, 'css') for value in refs]


def crawl(base, limit):
    parts = urlsplit(base)
    if parts.scheme not in ('http', 'https') or parts.hostname not in (
            '127.0.0.1', 'localhost', '::1') or parts.username or parts.password:
        raise ValueError('Use an HTTP(S) loopback URL without credentials')
    base = safe_url(urldefrag(base)[0])
    queue = deque([base])
    queued = {base}
    fetched = {}
    references = []
    failures = []
    external_navigation = set()
    external_resources = set()
    opener = build_opener(NoRedirect)

    while queue:
        if len(fetched) >= limit:
            failures.append({'kind': 'crawl-limit', 'limit': limit})
            break
        url = queue.popleft()
        record = {'url': url}
        fetched[url] = record
        try:
            # Redirects are not followed: even a redirect must not fetch an
            # external URL. Report them for explicit inspection instead.
            request = Request(url, headers={'User-Agent': 'Pico-local-link-check/1'})
            with opener.open(request, timeout=10) as response:
                record['status'] = response.status
                record['type'] = response.headers.get_content_type()
                data = response.read()
                record['bytes'] = len(data)
                charset = response.headers.get_content_charset() or 'utf-8'
            refs = []
            if record['type'] in ('text/html', 'application/xhtml+xml', 'image/svg+xml'):
                document = Document()
                document.feed(data.decode(charset, errors='replace'))
                record['ids'] = sorted(document.ids)
                refs = document.refs
                resolve_base = urljoin(url, document.base) if document.base else url
            else:
                resolve_base = url
                if record['type'] == 'text/css':
                    refs = css_refs(data.decode(charset, errors='replace'))
            for raw, resource, source in refs:
                target = urljoin(resolve_base, raw)
                parsed = urlsplit(target)
                if parsed.scheme not in ('http', 'https'):
                    if parsed.scheme in ('javascript', 'vbscript'):
                        failures.append({'kind': 'unsafe-link', 'page': url, 'target': raw})
                    continue
                if origin(target) != origin(base):
                    (external_resources if resource else external_navigation).add(target)
                    continue
                target, fragment = urldefrag(target)
                target = safe_url(target)
                references.append({'from': url, 'to': target, 'fragment': fragment,
                                   'source': source, 'resource': resource})
                if target not in queued:
                    queue.append(target)
                    queued.add(target)
        except HTTPError as error:
            record['status'] = error.code
            failures.append({'kind': 'http-status', 'url': url, 'status': error.code,
                             'redirect': error.headers.get('Location')})
        except (URLError, OSError, ValueError) as error:
            record['error'] = str(error)
            failures.append({'kind': 'request-error', 'url': url, 'error': str(error)})

    fragment_checks = 0
    for reference in references:
        fragment = unquote(reference['fragment']).split(':~:text=', 1)[0]
        if not fragment:
            continue
        target = fetched.get(reference['to'], {})
        if target.get('status') != 200 or 'ids' not in target:
            continue
        fragment_checks += 1
        if fragment not in target['ids']:
            failures.append({'kind': 'missing-fragment', 'page': reference['from'],
                             'target': reference['to'], 'fragment': fragment})
    for url in sorted(external_resources):
        failures.append({'kind': 'external-resource', 'url': url})
    pages = [value for value in fetched.values() if value.get('type') == 'text/html']
    return {'base': base, 'status': 'pass' if not failures else 'fail',
            'page_count': len(pages), 'resource_count': len(fetched) - len(pages),
            'reference_count': len(references), 'fragment_checks': fragment_checks,
            'external_navigation_count': len(external_navigation),
            'external_resources': sorted(external_resources),
            'requests': [{key: value for key, value in entry.items() if key != 'ids'}
                         for entry in fetched.values()], 'failures': failures}


def inspect_logs(directory):
    pattern = re.compile(r'PHP (?:Fatal error|Warning|Notice|Deprecated|Parse error)|'
                         r'Uncaught\s|Fatal error:|Warning:|Parse error:', re.I)
    records = []
    for path in sorted(Path(directory).glob('cabros-preview-*/server.*.log')):
        text = path.read_text(encoding='utf-8', errors='replace')
        errors = [{'line': number, 'text': line} for number, line in
                  enumerate(text.splitlines(), 1) if pattern.search(line)]
        records.append({'path': str(path), 'bytes': path.stat().st_size, 'errors': errors})
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', action='append', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--limit', type=int, default=250,
                        help='Maximum same-origin requests per site')
    parser.add_argument('--log-dir', type=Path,
                        help='Inspect cabros-preview-*/server.*.log under this directory')
    args = parser.parse_args()
    if args.limit < 1:
        parser.error('--limit must be positive')
    sites = [crawl(url, args.limit) for url in args.url]
    logs = inspect_logs(args.log_dir) if args.log_dir else []
    passed = all(site['status'] == 'pass' for site in sites) and not any(
        log['errors'] for log in logs)
    report = {'generated_at': datetime.now(timezone.utc).isoformat(),
              'status': 'pass' if passed else 'fail', 'sites': sites, 'logs': logs,
              'method': 'Read-only same-origin HTTP crawl; no external requests; '
                        'actual HTML id/named-anchor fragment checks; redirects reported'}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': report['status'], 'sites': [
        {key: site[key] for key in ('base', 'status', 'page_count', 'resource_count',
                                   'reference_count', 'fragment_checks', 'failures')}
        for site in sites], 'log_files': len(logs),
        'log_errors': sum(len(log['errors']) for log in logs)}, ensure_ascii=False))
    return 0 if passed else 1


if __name__ == '__main__':
    sys.exit(main())
