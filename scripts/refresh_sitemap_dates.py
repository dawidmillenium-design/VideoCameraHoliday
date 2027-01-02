#!/usr/bin/env python3
"""Refresh lastmod only for edited published HTML; preserve sitemap URL/hreflang allowlist.
The legacy full generator can be used for a separately reviewed sitemap proposal.
Automatic deployment must never replace the vetted sitemap with its folder scan.
"""
from argparse import ArgumentParser
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET
import re, subprocess

ROOT = Path(__file__).resolve().parents[1]
SITEMAP = ROOT / "sitemap.xml"
PREFIX = "/VideoCameraHoliday/"

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()

def local_path(url):
    raw = unquote(urlsplit(url).path)
    if not raw.startswith(PREFIX):
        raise ValueError(f"Unexpected sitemap URL: {url}")
    rel=raw.removeprefix(PREFIX)
    return rel+"index.html" if not rel or rel.endswith("/") else rel

def main():
    ap=ArgumentParser()
    ap.add_argument("--base",default="",help="Previous push SHA; blank means review date from each path's history.")
    args=ap.parse_args()
    changed=None
    if args.base and set(args.base)!={"0"}:
        changed=set(subprocess.check_output(["git","diff","--name-only","-z",args.base,"HEAD","--"],cwd=ROOT).decode().rstrip("\0").split("\0"))
    raw=SITEMAP.read_text(encoding="utf-8")
    orig=ET.fromstring(raw)
    count=0
    def refresh(match):
        nonlocal count
        entry=match.group()
        url=ET.fromstring('<url xmlns:xhtml="http://www.w3.org/1999/xhtml">'+entry.removeprefix('<url>').removesuffix('</url>')+'</url>').findtext("loc")
        path=local_path(url)
        if not (ROOT/path).is_file():raise ValueError(f"Missing published HTML: {path}")
        if changed is not None and path not in changed:return entry
        stamp=git("log","-1","--format=%cI","--",path)
        if not stamp:return entry
        date=datetime.fromisoformat(stamp).astimezone(timezone.utc).date().isoformat()
        updated,n=re.subn(r"<lastmod>[^<]+</lastmod>",f"<lastmod>{date}</lastmod>",entry,count=1)
        if n==0:
            updated=entry.replace("</loc>",f"</loc><lastmod>{date}</lastmod>",1)
        if updated!=entry:count+=1
        return updated
    out=re.sub(r"<url>.*?</url>",refresh,raw,flags=re.S)
    # Compare all structure/values except lastmod before writing.
    def without_dates(xml):
        d=ET.fromstring(xml)
        for record in d.findall(".//{*}url"):
            for x in record.findall("{*}lastmod"):record.remove(x)
        for x in d.iter():
            if x.text is not None and not x.text.strip():x.text=None
            if x.tail is not None and not x.tail.strip():x.tail=None
        return ET.tostring(d)
    assert without_dates(raw)==without_dates(out)
    if out!=raw:SITEMAP.write_text(out,encoding="utf-8")
    print(f"Updated {count} dates; preserved all {len(orig.findall('.//{*}loc'))} sitemap URLs and alternate links.")

if __name__=="__main__":main()
