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
        result=page.evaluate("""() => {const svg=document.documentElement;const b=svg.viewBox.baseVal;return [...svg.querySelectorAll('text')].map(t=>{const r=t.getBBox();return {text:t.textContent,x:r.x,y:r.y,right:r.x+r.width,bottom:r.y+r.height,ok:r.x>=b.x-1&&r.y>=b.y-1&&r.x+r.width<=b.x+b.width+1&&r.y+r.height<=b.y+b.height+1}})}""")
        assert all(x['ok'] for x in result),(v['path'],result)
        page.close()
    browser.close()
print('Browser SVG viewport checks PASS:',len(data['variants']))
