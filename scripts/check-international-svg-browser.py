#!/usr/bin/env python3
"""Check that each localized SVG loads and visible labels fit its viewport."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'editorial/international-2/visual-assets.json').read_text())
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    for v in data['variants']:
        page=browser.new_page(viewport={'width':1280,'height':720})
        page.goto((root/v['path']).as_uri())
        measure="""() => {const svg=document.documentElement;const b=svg.viewBox.baseVal;return [...svg.querySelectorAll('text')].map(t=>{const r=t.getBBox(),m=svg.getScreenCTM().inverse().multiply(t.getScreenCTM());const pts=[[r.x,r.y],[r.x+r.width,r.y],[r.x,r.y+r.height],[r.x+r.width,r.y+r.height]].map(([x,y])=>new DOMPoint(x,y).matrixTransform(m));const x=Math.min(...pts.map(p=>p.x)),y=Math.min(...pts.map(p=>p.y)),right=Math.max(...pts.map(p=>p.x)),bottom=Math.max(...pts.map(p=>p.y));return {text:t.textContent,x,y,right,bottom,ok:x>=b.x-1&&y>=b.y-1&&right<=b.x+b.width+1&&bottom<=b.y+b.height+1}})}"""
        result=page.evaluate(measure)
        if v['mode']=='metadata-only':
            # Decorative glyphs can intentionally extend outside the original viewBox.
            # Metadata-only changes must preserve their actual rendered bounding boxes.
            page.goto((root/v['source']).as_uri())
            original=page.evaluate(measure)
            assert result==original,(v['path'],original,result)
        else:
            assert all(x['ok'] for x in result),(v['path'],result)
        page.close()
    browser.close()
print('Browser SVG viewport checks PASS:',len(data['variants']))
