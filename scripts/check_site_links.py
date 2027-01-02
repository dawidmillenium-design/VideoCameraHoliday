"""Validate a GitHub Pages project from the checkout, without network access."""
from collections import deque
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
import os
import sys
import xml.etree.ElementTree as ET
from lxml import html

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://dawidmillenium-design.github.io/VideoCameraHoliday/'
LIMIT = 3
PREFIX = urlsplit(SITE).path
HOST = urlsplit(SITE).hostname


def key(url):
    path = unquote(urlsplit(url).path)
    return path[:-10] if path.endswith('/index.html') else path


def sitemap(path):
    locations = [e.text.strip() for e in ET.parse(path).findall('.//{*}loc')]
    if not locations or any(not u.startswith(SITE) for u in locations):
        raise ValueError('Missing or off-site sitemap locations')
    pages = {key(u) for u in locations}
    if len(pages) != len(locations) or PREFIX not in pages:
        raise ValueError('Duplicate locations or missing homepage')
    return pages


def check(root, previous=None):
    errors = set()
    listed = sitemap(root / 'sitemap.xml')
    if previous:
        for lost in sitemap(previous) - listed:
            errors.add(f'Removed sitemap URL {lost}')
    pages, anchors, links = {}, {}, {}
    for f in root.rglob('*.html'):
        rel = f.relative_to(root)
        if any(x.startswith(('.', '_')) or x == 'node_modules' for x in rel.parts):
            continue
        page = key(SITE + rel.as_posix())
        doc = html.fromstring(f.read_bytes().decode('utf-8'))
        bases = doc.xpath('//base/@href')
        if bases:
            errors.add(f'{page} overrides document-relative links with base href')
        origin = urljoin(SITE, page)
        if bases:
            origin = urljoin(origin, bases[0])
        if page in listed:
            canon = doc.xpath('//link[@rel="canonical"]/@href')
            if len(canon) != 1 or not canon[0].startswith(SITE) or key(canon[0]) != page:
                errors.add(f'{page} incorrect canonical {canon}')
            for node in doc.xpath('//meta[@name]'):
                if node.get('name').lower() in ('robots', 'googlebot'):
                    rules = node.get('content', '').lower().replace(',', ' ').split()
                    if set(rules) & {'noindex', 'none', 'nofollow'}:
                        errors.add(f'{page} restricted by robots directive')
        pages[page] = f
        anchors[page] = set(doc.xpath('//@id|//a/@name'))
        links[page] = set()
        for href in doc.xpath('//a[@href]/@href|//area[@href]/@href'):
            dest = urlsplit(urljoin(origin, href.strip()))
            if dest.hostname != HOST or dest.scheme not in ('http', 'https'):
                continue
            if not dest.path.startswith(PREFIX):
                if not dest.path.startswith('/matcha-maya-blog/'):
                    errors.add(f'{page} escapes the project: {href}')
                continue
            links[page].add((key(dest.geturl()), unquote(dest.fragment)))

    for page, targets in links.items():
        for target, fragment in targets:
            if target not in pages:
                if target == PREFIX + 'sitemap.xml':
                    continue
                errors.add(f'{page} missing destination {target}')
            elif fragment and fragment not in anchors[target] and fragment.lower() != 'top':
                errors.add(f'{page} missing fragment {target}#{fragment}')

    depth = {PREFIX: 0}
    queue = deque(depth)
    while queue:
        page = queue.popleft()
        for target, _ in links.get(page, ()):
            if target in pages and target not in depth:
                depth[target] = depth[page] + 1
                queue.append(target)
    for page in listed:
        if page not in pages or page not in depth:
            errors.add(f'{page} unreachable sitemap page')
        elif depth[page] > LIMIT:
            errors.add(f'{page} needs {depth[page]} clicks, limit {LIMIT}')
    if PREFIX == '/coworking/':
        hubs = {p for p in listed if p.startswith(PREFIX + 'region-')}
        guides = {p for p in listed if p.endswith('-coworking-guide.html')}
        covered = {v for h in hubs for v, _ in links.get(h, ())}
        if len(hubs) < 10 or len(guides) < 213 or guides - covered:
            errors.add('Incomplete regional guide coverage')
        for page in pages:
            if page.endswith('-interview.html') and depth.get(page, 999) > 2:
                errors.add(f'{page} interview exceeds two clicks')
    print(f'{len(pages)} HTML files, {len(listed)} sitemap pages, '
          f'{len(listed - depth.keys())} unreachable, '
          f'max depth {max((depth.get(p, 0) for p in listed), default=0)}, '
          f'{len(errors)} errors')
    for message in sorted(errors)[:30]:
        print('ERROR', message)
    if root.resolve() == ROOT.resolve() and PREFIX == '/VideoCameraHoliday/':
        from check_accessibility import sitemap_paths, validate
        accessibility_errors = []
        for path in sitemap_paths():
            accessibility_errors.extend(f'{path.relative_to(ROOT)}: {e}' for e in validate(path.read_text(encoding='utf-8')))
        print(f'Keyboard bypass and ID guard: {len(accessibility_errors)} findings')
        for message in accessibility_errors[:30]:
            print('ERROR', message)
        return bool(errors or accessibility_errors)
    return bool(errors)


if __name__ == '__main__':
    sys.exit(check(ROOT, os.environ.get('PREVIOUS_SITEMAP')))
