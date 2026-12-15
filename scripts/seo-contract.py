#!/usr/bin/env python3
"""Validate the published sitemap, metadata, article schema and reciprocal language links."""
import json
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from collections import Counter
import xml.etree.ElementTree as ET

ROOT=Path("_site")
ORIGIN="https://marcelojfc.github.io/s-comodo/"
NS={"s":"http://www.sitemaps.org/schemas/sitemap/0.9"}
class Document(HTMLParser):
    def __init__(self):
        super().__init__(); self.canonical=[]; self.lang=""; self.alternates={}; self.meta={}; self.schemas=[]; self.current=None; self.errors=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="html": self.lang=a.get("lang","")
        if tag=="link" and a.get("rel")=="canonical": self.canonical.append(a.get("href"))
        if tag=="link" and a.get("rel")=="alternate" and a.get("hreflang"):
            k=a["hreflang"]
            if k in self.alternates: self.errors.append("duplicate hreflang "+k)
            self.alternates[k]=a.get("href")
        if tag=="meta":
            k=a.get("name") or a.get("property")
            if k: self.meta.setdefault(k,[]).append(a.get("content",""))
        if tag=="script" and a.get("type")=="application/ld+json": self.current=""
    def handle_data(self,data):
        if self.current is not None: self.current+=data
    def handle_endtag(self,tag):
        if tag=="script" and self.current is not None:
            try:self.schemas.append(json.loads(self.current))
            except ValueError as e:self.errors.append("invalid JSON-LD: "+str(e))
            self.current=None

entries=ET.parse(ROOT/"sitemap.xml").findall("s:url",NS)
urls=[e.findtext("s:loc",namespaces=NS) for e in entries]
errors=[]; docs={}; articles=set()
if len(set(urls))!=len(urls): errors.append("duplicate sitemap URLs")
for e,url in zip(entries,urls):
    if not url or not url.startswith(ORIGIN):
        errors.append("unexpected URL "+str(url)); continue
    path=ROOT/unquote(url[len(ORIGIN):])
    if path.is_dir():path=path/"index.html"
    if not path.is_file():errors.append("missing "+url);continue
    d=Document();d.feed(path.read_text(encoding="utf-8"));docs[url]=d
    def check(ok,message):
        if not ok:errors.append(url+": "+message)
    check(d.canonical==[url],"canonical mismatch")
    check(d.lang in {"it","es","en"},"invalid document language")
    check(not any("noindex" in x.lower() for x in d.meta.get("robots",[])),"noindex in sitemap")
    check(len(d.meta.get("description",[]))==1 and bool(d.meta["description"][0].strip()),"missing or duplicate description")
    for err in d.errors:errors.append(url+": "+err)
    if e.find("s:lastmod",NS) is not None:
        articles.add(url)
        s=[x for x in d.schemas if x.get("@type")=="Article"]
        check(len(s)==1,"expected one Article JSON-LD")
        if len(s)==1:
            a=s[0];check(a.get("url")==url and a.get("inLanguage")==d.lang,"schema URL/language mismatch")
            check(all(a.get(k) for k in ("headline","description","datePublished","author","publisher","image")),"incomplete Article")
        check(len(d.meta.get("og:image",[]))==1,"missing/duplicate social image")
        check(len(d.meta.get("article:published_time",[]))==1,"missing published date")
for url,d in docs.items():
    for lang,target in d.alternates.items():
        if lang=="x-default":continue
        other=docs.get(target)
        if not other or other.lang!=lang or other.alternates.get(d.lang)!=url:
            errors.append(url+": non-reciprocal hreflang "+lang)
    if d.alternates and d.alternates.get(d.lang)!=url:
        errors.append(url+": missing self hreflang")
# Cross-check against the editorial inventory, not merely reciprocal links.
inventory=json.loads(Path("quality-reports/editorial-inventory.json").read_text(encoding="utf-8"))["inventory"]
actual={}
for url in sorted(articles):
    d=docs[url]
    a=next((x for x in d.schemas if x.get("@type")=="Article"),{})
    key=(a.get("identifier"),d.lang)
    if key in actual: errors.append("duplicate built edition "+str(key))
    actual[key]=url
expected={(id,lang) for id,g in inventory.items() for lang in g}
if set(actual)!=expected:
    errors.append("built inventory mismatch: missing "+str(sorted(expected-set(actual)))+" unexpected "+str(sorted(set(actual)-expected,key=str)))
for id,group in inventory.items():
    expected_links={lang:actual[(id,lang)] for lang in group if (id,lang) in actual}
    for lang,url in expected_links.items():
        d=docs[url]
        permalink=group[lang].get("permalink")
        if permalink and url!=ORIGIN.rstrip("/")+permalink: errors.append(url+": inventory permalink mismatch")
        if d.alternates!=expected_links: errors.append(url+": incomplete or incorrect article hreflang cluster")
        if d.schemas and not any(a.get("identifier")==id for a in d.schemas): errors.append(url+": article identifier mismatch")
routes=json.loads(Path("_data/language_routes.json").read_text(encoding="utf-8"))
for group in routes:
    cluster={lang:ORIGIN.rstrip("/")+route for lang,route in group.items()}
    for lang,url in cluster.items():
        wanted=dict(cluster)
        if group["it"]=="/": wanted["x-default"]=cluster["it"]
        d=docs.get(url)
        if not d or d.lang!=lang or d.alternates!=wanted: errors.append(url+": invalid institutional hreflang cluster")
for url,d in docs.items():
    locales={"it":"it_IT","es":"es_ES","en":"en_GB"}
    wanted=sorted(locales[lang] for lang in d.alternates if lang in locales and lang!=d.lang)
    if sorted(d.meta.get("og:locale:alternate",[]))!=wanted: errors.append(url+": og:locale:alternate mismatch")
for forbidden in ("quality-reports","review-private","bozze","_drafts"):
    if (ROOT/forbidden).exists(): errors.append("non-public folder in output: "+forbidden)
print(json.dumps({"urls":len(urls),"articles":len(articles),"expected_editions":len(expected),"institutional_groups":len(routes),"errors":errors},ensure_ascii=False,indent=2))
if errors: raise SystemExit(1)
import subprocess,sys
subprocess.run([sys.executable,"scripts/check-editorial-authority.py"],check=True)
