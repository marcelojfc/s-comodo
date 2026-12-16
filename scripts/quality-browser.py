#!/usr/bin/env python3
"""Local browser QA: all articles and three homepages; no field CWV claims."""
import json, os
from pathlib import Path
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright

BASE=os.environ.get("SCOMODO_BASE","http://127.0.0.1:8765/s-comodo").rstrip("/")
NS={"s":"http://www.sitemaps.org/schemas/sitemap/0.9"}
routes=["/","/es/","/en/"]
for item in ET.parse("_site/sitemap.xml").findall("s:url",NS):
    if item.find("s:lastmod",NS) is not None:
        routes.append(urlsplit(item.findtext("s:loc",namespaces=NS)).path.removeprefix("/s-comodo"))

# T05.06: exercise the localized labs at both desktop and mobile widths.
LAB_ROUTES = {
    "/en/the-brain-is-not-enough/": ("en", ["#######C##","WISDOM#E##","##O####R##","#HUMILITY#","##R####A##","##C####I##","##EVIDENCE","#####O#T#R","#####U#Y#R","#####B###O","##LISTEN#R"]),
    "/es/el-cerebro-no-basta/": ("es", ["##########","##########","ESCUCHA##H","##E######U","#ERROR###M","##T######I","FUENTE###L","##Z###D##D","#SABIDURIA","######D##D","#PRUEBA###"]),
}
def localized_lab(page, route):
    lang, board = LAB_ROUTES[route]
    root = page.locator("#sc015-lab")
    assert root.count() == 1, (route, "lab missing")
    assert root.locator("fieldset.lab-question").count() == 8
    assert root.locator('input[type="radio"]').count() == 24
    assert root.locator(".clue-button").count() == 8
    assert root.locator(".crossword-cell").count() == 110
    cells = root.locator(".crossword-cell input")
    assert cells.count() == 45
    assert root.locator("script").count() == 0
    assert page.locator(f'script[src$="/sc015-lab-{lang}.js"]').count() == 1
    result = root.locator("#sc015-quiz-results")
    assert result.is_hidden()
    weights = [(0,2,1),(2,0,1),(0,1,2),(2,0,1),(0,1,2),(0,2,1),(2,0,1),(0,2,1)]
    for target in (0,4,5,9,10,13,14,16):
        scores = [min(2,max(0,target-2*i)) for i in range(8)]
        for i, score in enumerate(scores):
            choice = weights[i].index(score)
            root.locator(f'input[name="sc015-q{i}"][value="{choice}"]').check()
        root.locator('button[type="submit"]').click()
        assert result.is_visible() and f"{target}/16" in result.inner_text(), (route,target,result.inner_text())
        assert result.evaluate("(el) => el === document.activeElement")
        root.locator("#sc015-quiz-reset").click()
        assert result.is_hidden() and root.locator('input[type="radio"]:checked').count() == 0
    expected = {(r,c):letter for r,row in enumerate(board) for c,letter in enumerate(row) if letter != "#"}
    assert len(expected) == 45
    for (r,c), letter in expected.items():
        cell=root.locator(f'input[data-cell="{r},{c}"]')
        assert cell.count() == 1 and cell.get_attribute("aria-label")
    root.locator(".clue-button").first.click()
    assert root.locator('.clue-button[aria-pressed="true"]').count() == 1
    assert cells.evaluate_all("(els) => els.includes(document.activeElement)")
    r,c = next(iter(expected))
    first = root.locator(f'input[data-cell="{r},{c}"]')
    first.fill("x")
    root.locator("#sc015-check-crossword").click()
    assert first.evaluate("(el) => el.parentElement.classList.contains('error')")
    root.locator("#sc015-clear-crossword").click()
    assert cells.evaluate_all("(els) => els.every(e => !e.value)")
    for (r,c), letter in expected.items():
        root.locator(f'input[data-cell="{r},{c}"]').fill(letter.lower())
    root.locator("#sc015-check-crossword").click()
    status = root.locator("#sc015-crossword-status")
    assert ("Well done!" if lang == "en" else "Enhorabuena") in status.inner_text(), (route,status.inner_text())
    root.locator("#sc015-clear-crossword").click()
    root.locator("#sc015-reveal-crossword").click()
    for (r,c), letter in expected.items():
        assert root.locator(f'input[data-cell="{r},{c}"]').input_value() == letter
    assert root.locator("#sc015-check-crossword").is_disabled()
    root.locator("#sc015-clear-crossword").click()
    assert root.locator("#sc015-check-crossword").is_enabled()
    assert cells.evaluate_all("(els) => els.every(e => !e.value)")
    return {"quiz_score_boundaries":8,"questions":8,"clues":8,"active_cells":45,"reset_reveal_check":True}

rows=[]
lab_results=[]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width in (390,1440):
        ctx=browser.new_context(viewport={"width":width,"height":900}, reduced_motion="reduce")
        ctx.route("**/*",lambda route: route.continue_() if route.request.url.startswith(BASE+"/") else route.abort())
        for route in routes:
            page=ctx.new_page(); errors=[]; js_errors=[]
            if route in LAB_ROUTES: page.on("pageerror", lambda exc: js_errors.append(str(exc)))
            response=page.goto(BASE+route,wait_until="load",timeout=30000)
            if not response or not response.ok:errors.append("HTTP")
            if page.locator("h1").count()!=1:errors.append("h1")
            if page.locator("main").count()!=1:errors.append("main landmark")
            page.keyboard.press("Tab")
            if not page.locator(".skip-link:focus").count():errors.append("skip link not first focus")
            else:
                page.keyboard.press("Enter")
                if not page.locator("#contenuto:focus").count():errors.append("skip target not focused")
            if route in ("/","/es/","/en/"):
                def edition(r):
                    return "/es/" if r.startswith("/es/") else "/en/" if r.startswith("/en/") else "/"
                expected=[r for r in routes[3:] if edition(r)==route][:7]
                actual=page.locator(".nsp-hero h1 a, .nsp-triple .nsp-card h3 a").evaluate_all("(els) => els.map(e => new URL(e.href).pathname.replace(/^\\/s-comodo/, ''))")
                if actual!=expected:errors.append("homepage chronology or story count: "+str(actual))
                more=page.locator(".nsp-latest h3 a").evaluate_all("(els) => els.map(e => e.href)")
                if any(urlsplit(u).path.removeprefix("/s-comodo") in actual for u in more):errors.append("duplicate home story")
                if width==1440 and len(expected)>4:
                    tops=page.locator(".nsp-triple .nsp-card").evaluate_all("(els) => els.map(e => Math.round(e.getBoundingClientRect().top))")
                    if len(set(tops[:3]))!=1 or tops[3]<=tops[0]:errors.append("desktop story row layout")
            data=page.evaluate("""() => {
              const resources=performance.getEntriesByType('resource');
              const nav=performance.getEntriesByType('navigation')[0];
              const cover=document.querySelector('.article-image img,.nsp-hero__photo img');
              return {overflow:document.documentElement.scrollWidth>innerWidth+2,
                coverLoaded:!cover||(cover.complete&&cover.naturalWidth>0),
                missingAlt:[...document.images].filter(i=>!i.hasAttribute('alt')).length,
                resourceCount:resources.length,transferBytes:resources.reduce((s,r)=>s+r.transferSize,nav?.transferSize||0),
                domContentLoadedMs:Math.round(nav?.domContentLoadedEventEnd||0),
                loadMs:Math.round(nav?.loadEventEnd||0)};
            }""")
            for key in ("overflow","missingAlt"):
                if data[key]:errors.append(key)
            if not data["coverLoaded"]:errors.append("cover failed to load")
            if route in LAB_ROUTES:
                try:
                    lab_results.append({"route":route,"width":width,**localized_lab(page,route)})
                except Exception as exc:
                    errors.append("localized SC015 lab: "+str(exc))
                errors.extend("pageerror: "+err for err in js_errors)
            rows.append({"route":route,"width":width,"metrics":data,"issues":errors})
            page.close()
        for route in ('/archivio/', '/es/archivo/', '/en/archive/'):
            page=ctx.new_page()
            page.goto(BASE+route, wait_until='load')
            search=page.locator('#archive-query')
            assert search.is_visible(), (route, 'search not available')
            total=page.locator('#archive-list .article-teaser:visible').count()
            assert total>0, (route, 'empty archive')
            search.fill('ueno')
            matches=page.locator('#archive-list .article-teaser:visible')
            assert 0<matches.count()<total, (route, 'search does not filter')
            assert all('ueno' in text.lower() for text in matches.all_text_contents()), route
            search.fill('zzzz-no-such-story-zzzz')
            assert page.locator('#archive-list .article-teaser:visible').count()==0, route
            assert page.locator('[data-search-results]').inner_text().endswith(': 0'), route
            page.locator('[data-clear-search]').click()
            assert page.locator('#archive-list .article-teaser:visible').count()==total, route
            assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2'), route
            page.close()
        ctx.close()
    browser.close()
report={"localized_lab_results":lab_results,"scope":"Local Chromium smoke tests, not Lighthouse or WCAG certification","pages":len(routes),"checks":len(rows),"clean":sum(not row["issues"] for row in rows),"results":rows}
Path("quality-browser-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in report.items() if k!="results"},indent=2))
for row in rows:
    if row["issues"]:print(row["route"],row["width"],row["issues"])
# Baseline 25 November 2026: all 70 checks passed. Fail on any regression.
raise SystemExit(any(row['issues'] for row in rows))
