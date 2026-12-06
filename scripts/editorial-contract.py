#!/usr/bin/env python3
"""Check published navigation and reference targets. This is not a factual verdict."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
import json

ROOT = Path('_site')
ORIGIN = 'https://marcelojfc.github.io'
BASE = '/s-comodo/'

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.hrefs, self.article, self.site, self.sources = [], [], False, False, 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = a.get('class', '').split()
        if a.get('id'): self.ids.append(a['id'])
        if tag == 'a' and a.get('href'): self.hrefs.append(a['href'])
        if tag == 'article' and 'article' in classes: self.article = True
        if 'site-masthead' in classes: self.site = True
        if tag == 'li' and a.get('id', '').startswith(('fonte-', 'src', 'sc019-src-', 'ref')): self.sources += 1

pages = {}
for path in ROOT.rglob('*.html'):
    page = Page(); page.feed(path.read_text(encoding='utf-8'))
    if page.site: pages[path] = page
issues = []
checked = 0
for path, page in pages.items():
    relative = path.relative_to(ROOT).as_posix()
    page_url = ORIGIN + BASE + relative.removesuffix('index.html')
    for duplicate in (i for i, count in Counter(page.ids).items() if count > 1):
        issues.append(f'{relative}: duplicate id {duplicate}')
    if page.article:
        if 'fonti' not in page.ids and 'sources' not in page.ids and 'sc019-references' not in page.ids:
            issues.append(f'{relative}: bibliography missing')
        if not page.sources: issues.append(f'{relative}: source entries missing')
    for href in page.hrefs:
        if href.startswith('https://github.com/manzo8b/s-comodo'):
            issues.append(f'{relative}: old correction destination {href}')
        url = urlsplit(urljoin(page_url, href))
        if url.scheme not in ('http', 'https') or url.netloc != 'marcelojfc.github.io' or not url.path.startswith(BASE): continue
        target = ROOT / unquote(url.path[len(BASE):])
        if url.path.endswith('/') or target.is_dir(): target = target / 'index.html'
        checked += 1
        if not target.is_file():
            issues.append(f'{relative}: missing target {href}')
        elif url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
            issues.append(f'{relative}: missing reference {href}')
report = {'scope': 'Technical reference integrity, not a complete fact-check', 'pages': len(pages),
          'articles': sum(p.article for p in pages.values()), 'source_entries': sum(p.sources for p in pages.values()),
          'local_links_checked': checked, 'issues': sorted(set(issues))}
Path('docs').mkdir(exist_ok=True)
Path('docs/editorial-contract-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
print(json.dumps(report, ensure_ascii=False, indent=2))
raise SystemExit(bool(issues))
