#!/usr/bin/env python3
"""Verify localized SVG variants preserve source geometry and factual numeric labels."""
from pathlib import Path
import xml.etree.ElementTree as ET
import json, hashlib, re
ROOT=Path(__file__).resolve().parents[1]
manifest=json.loads((ROOT/'editorial/international-2/visual-assets.json').read_text())
ns='{http://www.w3.org/2000/svg}'
def geometry(node):
    if node.tag in (ns+'title',ns+'desc'):
        return None
    return (node.tag, sorted(node.attrib.items()), '' if node.tag==ns+'text' else (node.text or '').strip(), [v for c in node if (v:=geometry(c)) is not None])
seen=set()
for v in manifest['variants']:
    source=(ROOT/v['source']).read_bytes()
    target=(ROOT/v['path']).read_bytes()
    assert hashlib.sha1(f'blob {len(source)}\0'.encode()+source).hexdigest()==v['source_blob'], v['source']
    s,t=ET.fromstring(source),ET.fromstring(target)
    assert geometry(s)==geometry(t),v['path']
    assert v['path'] not in seen;seen.add(v['path'])
    assert t.find(ns+'title') is not None and t.find(ns+'desc') is not None,v['path']
    if v['mode']=='metadata-only':
        assert [x.text for x in s.iter(ns+'text')]==[x.text for x in t.iter(ns+'text')],v['path']
    if '02-provvisoria' in v['path']:
        def percent(x):
            return [z.replace(',','.') for n in x.iter(ns+'text') for z in re.findall(r'[+−-]?\d+[.,]\d+%', n.text or '')]
        assert percent(s)==percent(t),v['path']
    assert not list(t.iter(ns+'script')),v['path']
print('SVG geometry, source hashes and numeric labels PASS:',len(seen))
