#!/usr/bin/env python3
"""Build a citation registry from approved posts, not from claims inferred by AI."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import json,re,yaml
ROOT=Path(__file__).resolve().parents[1]
def external(value):
    if not isinstance(value,str): return False
    try:
        p=urlsplit(value)
        return p.scheme in ('http','https') and bool(p.hostname) and not p.username and not p.password
    except ValueError: return False
def unique(values):
    return list(dict.fromkeys(x for x in values if external(x)))
class Bibliography(HTMLParser):
    def __init__(self,anchor):
        super().__init__(convert_charrefs=True)
        self.anchor=anchor; self.depth=0; self.item=False; self.urls=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='section':
            if self.depth: self.depth+=1
            elif a.get('id')==self.anchor: self.depth=1
        if not self.depth: return
        if tag=='li':
            self.item=bool(re.fullmatch(r'(?:fonte-|src|ref|sc019-src-)\d+',a.get('id','')))
        if tag=='a' and self.item and a.get('href'): self.urls.append(a['href'])
    def handle_endtag(self,tag):
        if tag=='li': self.item=False
        if tag=='section' and self.depth: self.depth-=1
def extract_inline(body,anchor):
    p=Bibliography(anchor); p.feed(body); return unique(p.urls)
def frontmatter(path):
    match=re.match(r'\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)',path.read_text(encoding='utf-8-sig'),re.S)
    if not match: raise ValueError(f'No front matter: {path}')
    return yaml.safe_load(match[1]),match.string[match.end():]
def main():
    registry={}
    for path in sorted((ROOT/'_posts').rglob('*')):
        if not path.is_file() or path.suffix.lower() not in {'.md','.markdown','.html'}: continue
        m,body=frontmatter(path)
        if m.get('reviewed') is not True or m.get('published') is False or m.get('editorial_status')!='pubblicato' or m.get('seo_noindex') is True: continue
        id,lang=m['article_id'],m['lang']
        entries=registry.setdefault(id,{})
        if lang in entries: raise ValueError(f'Duplicate edition {id}:{lang}')
        anchor=m.get('sources_anchor') or 'fonti'
        urls=unique([x.get('url') for x in (m.get('sources') or []) if isinstance(x,dict)]+extract_inline(body,anchor))
        if not urls: raise ValueError(f'No traceable bibliography links: {path}')
        entries[lang]={'source_anchor':anchor,'urls':urls}
    dest=ROOT/'_data/editorial_sources.json'
    dest.write_text(json.dumps(registry,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'article_groups':len(registry),'editions':sum(len(v) for v in registry.values()),'unique_urls_per_edition_total':sum(len(e['urls']) for g in registry.values() for e in g.values())}))
if __name__=='__main__': main()
