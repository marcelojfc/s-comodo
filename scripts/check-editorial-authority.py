#!/usr/bin/env python3
"""Compare authority metadata to built article HTML and approved inventory."""
import json,re
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from importlib.machinery import SourceFileLoader
from collections import Counter
import xml.etree.ElementTree as ET
ROOT=Path('_site')
BASE='https://marcelojfc.github.io/s-comodo'
PUB=BASE+'/chi-siamo/#s-comodo'
EDITOR=BASE+'/chi-siamo/#curatore'
SITE=BASE+'/#website'
NS={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
helper=SourceFileLoader('authority','scripts/prepare-editorial-authority.py').load_module()
class Doc(HTMLParser):
    def __init__(self,text):
        super().__init__(convert_charrefs=True); self.schemas=[]; self.capture=None; self.ids=[]; self.links=[]; self.feed(text)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('id'): self.ids.append(a['id'])
        if tag=='a' and a.get('href'): self.links.append(a['href'])
        if tag=='script' and a.get('type')=='application/ld+json': self.capture=''
    def handle_data(self,data):
        if self.capture is not None: self.capture+=data
    def handle_endtag(self,tag):
        if tag=='script' and self.capture is not None:
            self.schemas.append(json.loads(self.capture)); self.capture=None
def file_for(url):
    assert url.startswith(BASE+'/'),url
    path=ROOT/unquote(url.removeprefix(BASE+'/'))
    return path/'index.html' if url.endswith('/') else path
def read(url): return file_for(url).read_text(encoding='utf-8')
def main():
    inv=json.loads(Path('quality-reports/editorial-inventory.json').read_text())['inventory']
    catalog=json.loads((ROOT/'editorial-index.json').read_text())
    registry=json.loads(Path('_data/editorial_sources.json').read_text())
    editions=catalog['editions']
    expected={(i,l) for i,g in inv.items() for l in g}
    pairs=[(e['article_id'],e['lang']) for e in editions]
    assert len(set(pairs))==len(pairs) and set(pairs)==expected,'catalog vs approved inventory'
    assert {(i,l) for i,g in registry.items() for l in g}==expected,'source registry vs approved inventory'
    sm=ET.parse(ROOT/'sitemap.xml').findall('s:url',NS)
    expected_urls={e.findtext('s:loc',namespaces=NS) for e in sm if e.find('s:lastmod',NS) is not None}
    assert {e['url'] for e in editions}==expected_urls,'catalog vs sitemap'
    by_pair={(e['article_id'],e['lang']):e for e in editions}
    refs=0; by_lang=Counter(); translated=0
    for e in editions:
        i,l=e['article_id'],e['lang'];url=e['url']
        m,_=helper.frontmatter(Path(inv[i][l]['path']))
        record=registry[i][l]; text=read(url); doc=Doc(text)
        schemas=[a for a in doc.schemas if a.get('@type')=='Article']
        assert len(schemas)==1,url
        a=schemas[0]
        assert a['@id']==url+'#article' and a['identifier']==i and a['inLanguage']==l,url
        assert e['title']==a['headline'] and e['date_published']==a['datePublished'],url
        assert e['date_modified']==a.get('dateModified'),url
        assert e['bibliography_url']==url+'#'+record['source_anchor'],url
        assert doc.ids.count(record['source_anchor'])==1 and doc.ids.count('article-citation-title')==1,url
        assert url in doc.links and '#'+record['source_anchor'] in doc.links,url
        visible=helper.extract_inline(text,record['source_anchor'])
        assert a.get('citation')==record['urls']==visible,(url,'citation list differs from rendered bibliography',len(visible),len(record['urls']))
        assert e['distinct_reference_links']==len(visible)>0,url
        assert a['publisher']['@id']==PUB and a['editor']['@id']==EDITOR and a['isPartOf']['@id']==SITE,url
        personal=m.get('author') in ('Marcelo Fernandez','Marcelo Fernandez · S-COMODO')
        assert a['author']['@id']==(EDITOR if personal else PUB),url
        assert a['author']['@type']==('Person' if personal else 'Organization'),url
        if m.get('source_lang') and m['source_lang']!=l:
            source=by_pair.get((i,m['source_lang']))
            if source:
                assert a['translationOfWork']['url']==source['url'],url
                translated+=1
        else: assert 'translationOfWork' not in a,url
        refs+=len(visible);by_lang[l]+=1
    for route in ('/chi-siamo/','/es/sobre-nosotros/','/en/about/'):
        doc=Doc(read(BASE+route))
        a=next(x for x in doc.schemas if x.get('@type')=='AboutPage')
        assert a['mainEntity']['@id']==PUB and a['about']['@id']==EDITOR,route
        assert doc.ids.count('s-comodo')==doc.ids.count('curatore')==1,route
    for route in ('/metodo/','/es/metodo/','/en/method/'):
        assert '/s-comodo/editorial-index.json' in Doc(read(BASE+route)).links,route
    report={'scope':'Technical authority metadata and visible bibliography parity; not a factual audit or AI visibility measurement','editions':len(editions),'article_groups':len(inv),'unique_reference_urls_per_edition_total':refs,'language_counts':dict(by_lang),'explicit_translation_provenance':translated,'institutional_identity_pages':3,'errors':[]}
    Path('quality-reports/editorial-authority.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
