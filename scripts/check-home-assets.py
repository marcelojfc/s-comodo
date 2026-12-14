#!/usr/bin/env python3
"""Verify the bundled home cascade and generated responsive image references."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from PIL import Image
import json

root = Path('_site')
css = (root/'assets/css/home-bundle.css').read_text()
names = ['main.css','editorial-colors.css','newspaper.css','reading-edition.css','sc-newspaper-2026.css']
cursor = 0
for name in names:
    original = (Path('assets/css')/name).read_text().strip()
    found = css.find(original, cursor)
    assert found >= cursor, f'Bundled cascade missing or reordered: {name}'
    cursor = found + len(original)
data = json.loads(Path('_data/home_covers.json').read_text())
for source, variants in data.items():
    orig = Path(source.lstrip('/'))
    widths = []
    for variant in variants:
        p = root / variant['path'].lstrip('/')
        assert p.is_file(), p
        with Image.open(p) as im:
            assert im.width == variant['width'], p
        widths.append(variant['width'])
        if variant['path'] != source:
            assert p.stat().st_size < orig.stat().st_size, p
    assert widths == sorted(set(widths)), source
class Home(HTMLParser):
    def __init__(self):
        super().__init__(); self.hero=[]; self.preload=[]; self.styles=[]; self.images=[]
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=='link' and a.get('rel')=='stylesheet': self.styles.append(a)
        if tag=='link' and a.get('rel')=='preload' and a.get('as')=='image': self.preload.append(a)
        if tag=='img':
            self.images.append(a)
            if a.get('fetchpriority')=='high': self.hero.append(a)
for route in ['index.html','es/index.html','en/index.html']:
    p=Home(); p.feed((root/route).read_text())
    assert len(p.styles)==1 and 'home-bundle.css' in p.styles[0]['href'], route
    assert len(p.hero)==1 and len(p.preload)==1, route
    h=p.hero[0]; l=p.preload[0]
    assert h.get('src')==l.get('href'), route
    assert h.get('srcset','')==l.get('imagesrcset',''), route
    assert h.get('sizes','')==l.get('imagesizes',''), route
    for img in p.images:
        for entry in img.get('srcset','').split(','):
            if not entry.strip(): continue
            url=entry.strip().split()[0]; path=unquote(urlsplit(url).path)
            assert path.startswith('/s-comodo/'), path
            assert (root/path.removeprefix('/s-comodo/')).is_file(), path
    print(route, 'CSS + preload + responsive assets PASS')
print('Responsive source covers:', len(data), 'variants:', sum(len(v)-1 for v in data.values()))
