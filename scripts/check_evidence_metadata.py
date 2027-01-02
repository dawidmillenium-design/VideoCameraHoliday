"""Check metadata and evidence invariants on all published sitemap pages."""
import json, re, sys
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit
from lxml import etree, html

ROOT = Path(__file__).resolve().parents[1]
HOST = 'https://dawidmillenium-design.github.io/'
BASE = HOST + 'VideoCameraHoliday/'
errors = []
titles = Counter()
descriptions = Counter()
stats = Counter()

def walk(node):
    if isinstance(node, dict):
        yield node
        for child in node.values():
            yield from walk(child)
    elif isinstance(node, list):
        for child in node:
            yield from walk(child)

def local_path(url):
    path = unquote(urlsplit(url).path).removeprefix('/VideoCameraHoliday/').strip('/')
    p = ROOT / (path or 'index.html')
    return p / 'index.html' if p.is_dir() else p

for loc in etree.parse(str(ROOT / 'sitemap.xml')).xpath('//*[local-name()="loc"]/text()'):
    p = local_path(loc)
    raw = p.read_bytes().decode('utf-8')
    d = html.fromstring(raw)
    stats['pages'] += 1
    title = d.xpath('//title/text()')
    desc = d.xpath('//meta[@name="description"]/@content')
    viewport = d.xpath('//meta[@name="viewport"]/@content')
    if len(title) != 1 or len(desc) != 1 or len(viewport) > 1:
        errors.append(f'{p.name}: duplicate or missing title/description/viewport')
    elif not title[0].strip() or not desc[0].strip():
        errors.append(f'{p.name}: empty title or description')
    else:
        titles[title[0].strip()] += 1
        descriptions[desc[0].strip()] += 1
    if d.xpath('//body//title|//body//meta[@name="description" or @name="viewport"]'):
        errors.append(f'{p.name}: SEO metadata outside head')
    if d.xpath('//meta[@property="og:url"]/@content') not in ([], [loc]):
        errors.append(f'{p.name}: Open Graph URL not equal to canonical sitemap URL')
    if 'Real travel camera testing — no lab charts' in raw or 'Real travel camera testing. No lab charts.' in raw:
        errors.append(f'{p.name}: old site-wide evidence claim')
    if re.search(r'(?:&lt;){7}\s*HEAD|YOUR_[A-Z_]+_VIDEO_ID', raw):
        errors.append(f'{p.name}: conflict marker or placeholder video')
    seen = set()
    for raw_json in d.xpath('//script[@type="application/ld+json"]/text()'):
        try:
            j = json.loads(raw_json)
        except ValueError:
            errors.append(f'{p.name}: malformed JSON-LD')
            continue
        sig = json.dumps(j, ensure_ascii=False, sort_keys=True)
        if sig in seen:
            errors.append(f'{p.name}: duplicate JSON-LD block')
        seen.add(sig)
        for o in walk(j):
            if o.get('@type') == 'Offer' and not o.get('seller') and not o.get('url'):
                errors.append(f'{p.name}: offer without seller or source URL')
            if o.get('@type') == 'ImageObject' and not (o.get('url') or o.get('contentUrl')):
                errors.append(f'{p.name}: missing ImageObject URL')
            for k, v in o.items():
                if isinstance(v, str) and v.startswith(HOST) and not v.startswith(BASE):
                    errors.append(f'{p.name}: out-of-project schema URL {v}')
                if k in ('image','logo') and isinstance(v, str) and v.startswith(BASE) and not local_path(v).is_file():
                    errors.append(f'{p.name}: missing schema image {v}')
    if d.xpath('//figure[@class="vch-svg-hero"]/img'):
        stats['hero_pages'] += 1
if any(n > 1 for n in titles.values()):
    errors.append('Duplicate sitemap page titles')
if any(n > 1 for n in descriptions.values()):
    errors.append('Duplicate sitemap page descriptions')
fragment=(ROOT/'templates/design-b-fragment.html').read_text()
if 'Real travel camera testing' in fragment:
    errors.append('Outdated Design B template claim')
print(dict(stats), 'metadata/evidence errors:',len(errors))
for e in errors:
    print(e)
sys.exit(bool(errors))
