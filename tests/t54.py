"""Regression checks for the three fixes of the t54 review:
1) Extended Story progress bar visible and moving, hidden in Interactive;
2) 'Back to map' links follow the current event on scroll, arrows, keys, wheel, timeline, mode switch, filters, empty result;
3) the sticky HUD 'Interactive' button is reachable by Tab and works with Enter/Space only while the HUD is visible."""
import os
from playwright.sync_api import sync_playwright
B = os.environ.get('SITE_URL', 'http://127.0.0.1:8091').rstrip('/')
res = []
def ok(c, m): res.append(('PASS ' if c else 'FAIL ') + str(m))
BACK = "()=>[document.querySelector('.j-back').getAttribute('href'),document.querySelector('.js-outro a[href^=\"/\"]')?.getAttribute('href')]"
CUR = "()=>{const m=location.hash.slice(1);return m}"
def expect_back(pg):
    h = pg.evaluate(CUR); b = pg.evaluate(BACK)
    want = f'/?e={h}#quest'
    return b[0] == want and (b[1] is None or b[1] == want), (h, b)
with sync_playwright() as p:
    b = p.chromium.launch(**({'executable_path': os.environ['CHROME_PATH']} if os.environ.get('CHROME_PATH') else {}), args=['--no-sandbox'])
    for w, h in ((1440, 900), (390, 844)):
        ctx = b.new_context(viewport={'width': w, 'height': h}); pg = ctx.new_page(); err = []
        pg.on('pageerror', lambda e: err.append(str(e)))
        # ---- 1) progress bar
        pg.goto(B + '/journey/?mode=story', wait_until='networkidle'); pg.wait_for_timeout(800)
        pb = lambda: pg.evaluate("""()=>{const e=document.querySelector('.js-prog');const s=getComputedStyle(e);const r=e.getBoundingClientRect();
            const m=new DOMMatrixReadOnly(getComputedStyle(document.querySelector('#jsProg')).transform);
            return {display:s.display,visibility:s.visibility,opacity:s.opacity,w:Math.round(r.width),h:Math.round(r.height),top:Math.round(r.top),p:+m.a.toFixed(3),parent:e.parentElement.tagName}}""")
        a = pb()
        ok(a['display'] != 'none' and a['visibility'] == 'visible' and float(a['opacity']) > 0 and a['w'] > 0 and a['h'] > 0,
           f'{w} story progress bar visible: {a}')
        vals = [a['p']]
        for y in (0.25, 0.5, 0.9):
            pg.evaluate(f"()=>scrollTo({{top:(document.documentElement.scrollHeight-innerHeight)*{y},behavior:'instant'}})"); pg.wait_for_timeout(500)
            vals.append(pb()['p'])
        ok(vals[0] < vals[1] < vals[2] < vals[3] and vals[3] > 0.8, f'{w} progress grows while scrolling: {vals}')
        pg.click('[data-jm=deck]') if w > 500 else pg.evaluate("()=>document.querySelector('[data-jm=deck]').click()")
        pg.wait_for_timeout(500)
        d = pb(); ok(d['display'] == 'none', f'{w} progress bar hidden in Interactive: display={d["display"]}')
        pg.evaluate("()=>document.querySelector('[data-jm=story]').click()"); pg.wait_for_timeout(600)
        ok(pb()['display'] != 'none', f'{w} progress bar visible again after switching back to Story')

        # ---- 2) Back to map sync
        pg.goto(B + '/journey/?mode=story', wait_until='networkidle'); pg.wait_for_timeout(800)
        r0 = expect_back(pg); ok(r0[0], f'{w} back link at start {r0[1]}')
        ids_seen = set()
        for y in (1500, 4000, 8000, 14000):
            pg.mouse.move(w // 2, h // 2); pg.evaluate(f"()=>scrollTo({{top:{y},behavior:'instant'}})"); pg.wait_for_timeout(900)
            r = expect_back(pg); ids_seen.add(r[1][0]); ok(r[0], f'{w} plain scroll to {y}: back link matches current event {r[1]}')
        ok(len(ids_seen) >= 3, f'{w} scrolling changed the current event {len(ids_seen)} times')
        pg.evaluate("()=>document.querySelector('#jsNext').click()"); pg.wait_for_timeout(1600)
        r = expect_back(pg); ok(r[0], f'{w} HUD next {r[1]}')
        pg.evaluate("()=>document.querySelector('#jsPrev').click()"); pg.wait_for_timeout(1600)
        r = expect_back(pg); ok(r[0], f'{w} HUD prev {r[1]}')
        pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(1600)
        r = expect_back(pg); ok(r[0], f'{w} ArrowRight in story {r[1]}')
        pg.evaluate("()=>document.querySelector('#jsStart').click()"); pg.wait_for_timeout(1800)
        r = expect_back(pg); ok(r[0] and r[1][0].startswith(pg.evaluate("()=>PORTFOLIO.map.slice().sort((a,b)=>a.date.localeCompare(b.date)||0)[0].id")), f'{w} Start {r[1]}')
        pg.evaluate("()=>document.querySelector('[data-jm=deck]').click()"); pg.wait_for_timeout(600)
        pg.evaluate("()=>document.querySelector('#jdNext').click()"); pg.wait_for_timeout(800)
        r = expect_back(pg); ok(r[0], f'{w} deck arrow {r[1]}')
        pg.keyboard.press('End'); pg.wait_for_timeout(800)
        r = expect_back(pg); ok(r[0], f'{w} End key {r[1]}')
        pg.keyboard.press('Home'); pg.wait_for_timeout(800)
        pg.locator('.jm').nth(7).click(); pg.wait_for_timeout(900)
        r = expect_back(pg); ok(r[0], f'{w} mini timeline click {r[1]}')
        pg.evaluate("()=>document.querySelector('#jdStage').scrollIntoView({block:'center',behavior:'instant'})"); pg.wait_for_timeout(200)
        bb = pg.locator('#jdStage').bounding_box(); pg.mouse.move(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)
        pg.mouse.wheel(0, 300); pg.wait_for_timeout(900)
        r = expect_back(pg); ok(r[0] and r[1][0] != '', f'{w} wheel {r[1]}')
        if w < 500:
            pg.evaluate("""()=>{const s=document.querySelector('#jdStage');const y=s.getBoundingClientRect().top+s.getBoundingClientRect().height*0.7;
              const mk=(t,x)=>new PointerEvent(t,{pointerType:'touch',clientX:x,clientY:y,bubbles:true});s.dispatchEvent(mk('pointerdown',300));s.dispatchEvent(mk('pointerup',120))}""")
            pg.wait_for_timeout(800)
            r = expect_back(pg); ok(r[0], f'{w} swipe {r[1]}')
        pg.evaluate("()=>document.querySelector('[data-jm=story]').click()"); pg.wait_for_timeout(1200)
        r = expect_back(pg); ok(r[0], f'{w} mode switch deck -> story {r[1]}')
        if w < 500: pg.evaluate("()=>{const t=document.querySelector('#jTools');if(!t.classList.contains('open'))document.querySelector('#jFilt').click()}")
        pg.evaluate("()=>document.querySelector('[data-jc=video]').click()"); pg.wait_for_timeout(1200)
        r = expect_back(pg); ok(r[0], f'{w} category filter {r[1]}')
        pg.evaluate("()=>document.querySelector('[data-jy=\"2025\"]').click()"); pg.wait_for_timeout(1200)
        r = expect_back(pg); ok(r[0], f'{w} year filter {r[1]}')
        # empty result: milestone + 2025 + highlights = 0 events -> plain map link
        pg.evaluate("()=>{document.querySelector('[data-jc=milestone]').click()}"); pg.wait_for_timeout(600)
        pg.evaluate("()=>{const b=document.querySelector('[data-jh]');if(b.getAttribute('aria-pressed')!=='true')b.click()}"); pg.wait_for_timeout(900)
        n = pg.evaluate("()=>document.querySelectorAll('.js-card').length"); bk = pg.evaluate(BACK)
        ok(n == 0 and bk[0] == '/#quest' and bk[1] in (None, '/#quest'), f'{w} empty result ({n} cards): back links {bk}')
        pg.evaluate("()=>document.querySelector('#jReset').click()"); pg.wait_for_timeout(900)
        r = expect_back(pg); ok(r[0], f'{w} reset {r[1]}')
        # deep link
        pg.goto(B + '/journey/?mode=story&e=2025-08-13-my-first-3d-inj-animation', wait_until='networkidle'); pg.wait_for_timeout(2800)
        bk = pg.evaluate(BACK); ok(bk[0] == '/?e=2025-08-13-my-first-3d-inj-animation#quest', f'{w} deep link back link {bk}')

        # ---- 3) sticky HUD accessibility
        pg.goto(B + '/journey/?mode=interactive', wait_until='networkidle'); pg.wait_for_timeout(600)
        r = pg.evaluate("()=>{const m=document.querySelector('#jsMode');m.focus();return [document.activeElement===m,document.querySelector('#jsHud').hidden]}")
        ok(not r[0] and r[1], f'{w} Interactive mode: HUD hidden, #jsMode not focusable {r}')
        pg.goto(B + '/journey/?mode=story', wait_until='networkidle'); pg.wait_for_timeout(800)
        pg.evaluate("()=>scrollTo({top:0,behavior:'instant'})"); pg.wait_for_timeout(500)
        st = pg.evaluate("()=>[document.querySelector('#jsHud').classList.contains('show'),document.querySelector('#jsHud').inert]")
        if not st[0]:
            r = pg.evaluate("()=>{const m=document.querySelector('#jsMode');m.focus();return document.activeElement===m}")
            ok(not r and st[1], f'{w} Story, HUD not yet shown: #jsMode not focusable (inert={st[1]})')
        pg.evaluate("()=>scrollTo({top:3000,behavior:'instant'})"); pg.wait_for_timeout(800)
        st = pg.evaluate("()=>{const m=document.querySelector('#jsMode');return [document.querySelector('#jsHud').classList.contains('show'),document.querySelector('#jsHud').inert,m.tabIndex,document.querySelector('.j-modes [data-jm=story]').tabIndex,document.querySelector('.j-modes [data-jm=deck]').tabIndex]}")
        ok(st[0] and not st[1] and st[2] == 0, f'{w} Story, HUD shown: state {st}')
        # reach it with Tab
        pg.evaluate("()=>document.querySelector('#jsPrev').focus()")
        reached = False
        for i in range(6):
            pg.keyboard.press('Tab')
            if pg.evaluate("()=>document.activeElement.id") == 'jsMode': reached = True; break
        ring = pg.evaluate("()=>{const a=document.activeElement;return [a.id,a.matches(':focus-visible'),getComputedStyle(a).outlineStyle]}")
        ok(reached, f'{w} Tab reaches #jsMode while HUD visible {ring}')
        cur = pg.evaluate("()=>document.querySelector('.js-card.on h3').textContent")
        pg.keyboard.press('Enter'); pg.wait_for_timeout(700)
        r = pg.evaluate("()=>[document.querySelector('#jDeck').hidden,document.querySelector('.jd-card.on h3')?.textContent,location.search,document.querySelector('#jsHud').hidden]")
        ok(not r[0] and r[1] == cur and 'interactive' in r[2] and r[3], f'{w} Enter on #jsMode -> Interactive, same event {cur!r} {r}')
        r = pg.evaluate("()=>{const m=document.querySelector('#jsMode');m.focus();return document.activeElement===m}")
        ok(not r, f'{w} after switching to Interactive, HUD button not focusable')
        pg.evaluate("()=>document.querySelector('[data-jm=story]').click()"); pg.wait_for_timeout(800)
        pg.evaluate("()=>scrollTo({top:3000,behavior:'instant'})"); pg.wait_for_timeout(800)
        pg.evaluate("()=>document.querySelector('#jsMode').focus()"); pg.keyboard.press('Space'); pg.wait_for_timeout(700)
        r = pg.evaluate("()=>[document.querySelector('#jDeck').hidden,document.querySelector('.jd-card.on h3')?.textContent]")
        ok(not r[0] and r[1] == cur, f'{w} Space on #jsMode -> Interactive, same event {r}')
        # tablist arrow keys still move focus to the top tabs
        pg.evaluate("()=>document.querySelector('.j-modes [data-jm=deck]').focus()"); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(500)
        r = pg.evaluate("()=>[document.activeElement.className,document.activeElement.closest('.j-modes')!==null,document.querySelector('.j-modes [aria-selected=true]').dataset.jm]")
        ok(r[1], f'{w} tablist arrows keep focus in the top switcher {r}')
        ok(not err, f'{w} no JS errors {err}')
        ctx.close()
    b.close()
print('\n'.join(res))
