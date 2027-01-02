#!/usr/bin/env python3
"""Validate or insert a native keyboard bypass link on every sitemap HTML page.

This is a narrow regression guard, not a WCAG conformance audit.
Run --apply for new published pages after reviewing their content and layout.
"""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit
from lxml import etree, html
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
CSS = "/VideoCameraHoliday/assets/accessibility.css"
TARGET = "vch-main-content"
LABELS = {
    "en": "Skip to main content",
    "de": "Zum Hauptinhalt springen",
    "es": "Saltar al contenido principal",
    "fr": "Aller au contenu principal",
    "it": "Vai al contenuto principale",
    "ja": "メインコンテンツへ移動",
    "ko": "본문으로 건너뛰기",
    "pl": "Przejdź do głównej treści",
    "pt": "Pular para o conteúdo principal",
    "th": "ข้ามไปยังเนื้อหาหลัก",
    "zh": "跳转到主要内容",
}

def sitemap_paths():
    for loc in etree.parse(str(ROOT / "sitemap.xml")).xpath('//*[local-name()="loc"]/text()'):
        path = unquote(urlsplit(loc).path).removeprefix("/VideoCameraHoliday/")
        yield ROOT / (path + "index.html" if not path or path.endswith("/") else path)

def insert(raw):
    d = html.fromstring(raw)
    lang = d.get("lang", "en").split("-")[0].lower()
    if d.xpath(f'//*[@id="{TARGET}"]'):
        return raw
    assert lang in LABELS, lang
    assert len(re.findall(r"<h1\b[^>]*>", raw, re.I)) == 1
    heading=d.xpath("//h1")[0]
    assert heading.get("id") is None and heading.get("tabindex") is None, "Existing H1 anchor/focus attribute: integrate manually without breaking fragments"
    assert len(re.findall(r"<body\b[^>]*>", raw, re.I)) == 1
    assert len(re.findall(r"</head\s*>", raw, re.I)) == 1
    raw = re.sub(r"</head\s*>", f'<link rel="stylesheet" href="{CSS}">\n</head>', raw, count=1, flags=re.I)
    raw = re.sub(r"(<body\b[^>]*>)", lambda m: m.group(1)+f'\n<a class="vch-skip-link" href="#{TARGET}">{LABELS[lang]}</a>\n', raw, count=1, flags=re.I)
    raw = re.sub(r"<h1\b([^>]*)>", lambda m: f'<h1{m.group(1)} id="{TARGET}" tabindex="-1">', raw, count=1, flags=re.I)
    return raw

def validate(raw):
    d = html.fromstring(raw)
    lang = d.get("lang", "en").split("-")[0].lower()
    skip = d.xpath('//body/a[contains(concat(" ",normalize-space(@class)," ")," vch-skip-link ")]')
    target = d.xpath(f'//h1[@id="{TARGET}"][@tabindex="-1"]')
    body = d.xpath("//body")
    errors = []
    if len(skip) != 1 or skip[0].get("href") != f"#{TARGET}" or skip[0].text_content().strip() != LABELS.get(lang):
        errors.append("missing, untranslated or incorrect keyboard bypass")
    if not body or not len(body[0]) or (skip and body[0][0] is not skip[0]):
        # comments may precede the first element, so inspect element siblings only
        if not body or not skip or next((n for n in body[0] if isinstance(n.tag,str)),None) is not skip[0]:
            errors.append("bypass is not the first body element")
    if len(target) != 1 or len(d.xpath("//h1")) != 1:
        errors.append("bypass target is missing, duplicated or not focusable")
    if len(d.xpath(f'//link[@rel="stylesheet"][@href="{CSS}"]')) != 1:
        errors.append("bypass stylesheet missing or duplicated")
    dup=[x for x,n in Counter(d.xpath('//@id')).items() if n>1]
    if dup: errors.append("duplicate DOM IDs: "+", ".join(dup))
    if len(re.findall(r"</html\s*>",raw,re.I))!=1:
        errors.append("document contains duplicate closing HTML")
    return errors

def main():
    parser=ArgumentParser()
    parser.add_argument("--apply",action="store_true")
    args=parser.parse_args()
    failures=[];count=0
    for p in sitemap_paths():
        raw=p.read_text(encoding="utf-8")
        if args.apply:
            changed=insert(raw)
            if changed!=raw:p.write_text(changed,encoding="utf-8")
            raw=changed
        count+=1
        failures.extend(f"{p.relative_to(ROOT)}: {e}" for e in validate(raw))
    print(f"Checked {count} sitemap pages; {len(failures)} keyboard/ID findings.")
    for failure in failures:print(failure)
    return bool(failures)

if __name__=="__main__":
    sys.exit(main())
