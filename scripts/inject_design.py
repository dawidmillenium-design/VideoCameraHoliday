"""Preview Design B updates or apply them to a disposable checkout.

Only sitemap pages participate. Existing page metadata and unmarked layouts
are never rewritten. Refresh marked blocks with --previous or --refresh.
"""
import argparse
from pathlib import Path
import re

from check_site_links import ROOT, PREFIX, sitemap, check

FRAGMENT = ROOT / 'templates/design-b-fragment.html'
SECTIONS = ('HEAD', 'HEADER', 'FOOTER')
CSS = PREFIX + 'assets/design-b.css'


def marker(name, edge):
    return f'<!-- === DESIGN-B-{name}-{edge} === -->'


def section(text, name):
    start, end = marker(name, 'START'), marker(name, 'END')
    if text.count(start) != 1 or text.count(end) != 1 or text.index(start) > text.index(end):
        raise ValueError(f'Invalid {name} boundaries')
    return text[text.index(start):text.index(end) + len(end)]


def template(path):
    text = path.read_bytes().decode()
    blocks = {name: section(text, name) for name in SECTIONS}
    if re.search(r'<(?:base|meta|title|canonical)\b|\brel=["\x27]canonical', text, re.I):
        raise ValueError('Template must not override page metadata or link resolution')
    if CSS not in blocks['HEAD']:
        raise ValueError('Missing project stylesheet')
    return blocks


def update(text, blocks, refresh):
    if re.search(r'<base\b[^>]*\bhref\s*=', text, re.I):
        raise ValueError('Unexpected base href')
    if '<!-- === DESIGN-B-' in text:
        for name in SECTIONS:
            if name == 'HEAD' and 'DESIGN-B-HEAD-' not in text:
                continue
            old = section(text, name)
            if name in refresh:
                if name == 'HEAD' and CSS in text.replace(old, ''):
                    continue
                text = text.replace(old, blocks[name], 1)
        return text
    # Custom layouts without delimiters are not safe to overwrite.
    if re.search(r'<(?:header|footer)\b|id=["\x27]siteDrawer', text, re.I):
        return text
    for pattern, name, after in [(r'</head\s*>', 'HEAD', False),
                                 (r'<body\b[^>]*>', 'HEADER', True),
                                 (r'</body\s*>', 'FOOTER', False)]:
        if name == 'HEAD' and CSS in text:
            continue
        matches = list(re.finditer(pattern, text, re.I))
        if len(matches) != 1:
            raise ValueError(f'Ambiguous insertion point for {name}')
        i = matches[0].end() if after else matches[0].start()
        text = text[:i] + blocks[name] + text[i:]
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true', help='write a validated local preview')
    parser.add_argument('--previous', type=Path, help='fragment from the base commit')
    parser.add_argument('--refresh', action='store_true', help='refresh all managed blocks')
    args = parser.parse_args()
    blocks = template(FRAGMENT)
    previous = template(args.previous) if args.previous else blocks
    refresh = {k for k in blocks if args.refresh or blocks[k] != previous[k]}
    changes = {}
    for url in sorted(sitemap(ROOT / 'sitemap.xml')):
        path = ROOT / url.removeprefix(PREFIX)
        if path.is_dir():
            path /= 'index.html'
        if not path.resolve().is_relative_to(ROOT):
            raise ValueError('Page outside project')
        old = path.read_bytes().decode()
        try:
            new = update(old, blocks, refresh)
            if update(new, blocks, refresh) != new:
                raise ValueError('Second pass would change this file')
        except ValueError as error:
            raise ValueError(f'{path}: {error}') from error
        if new != old:
            changes[path] = (old, new)
    print(f'{len(changes)} proposed updates')
    if args.apply:
        try:
            for path, (_, new) in changes.items():
                path.write_bytes(new.encode())
            if check(ROOT):
                raise ValueError('Navigation check failed')
        except BaseException:
            for path, (old, _) in changes.items():
                path.write_bytes(old.encode())
            raise


if __name__ == '__main__':
    main()
