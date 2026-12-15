from playwright.sync_api import sync_playwright
import os
B=os.environ.get('SITE_URL','http://127.0.0.1:8091').rstrip('/')
ok=lambda c,m:print(('PASS ' if c else 'FAIL ')+m)
with sync_playwright() as p:
    b=p.chromium.launch(**({'executable_path':os.environ['CHROME_PATH']} if os.environ.get('CHROME_PATH') else {}),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox'])
    for w,h in ((1440,900),(390,844)):
        print('=== width',w)
        ctx=b.new_context(viewport={'width':w,'height':h},has_touch=(w<500));pg=ctx.new_page();err=[]
        pg.on('pageerror',lambda e:err.append(str(e)));pg.on('console',lambda m:err.append('console:'+m.text) if m.type=='error' else None)
        pg.goto(B+'/journey/?mode=interactive',wait_until='networkidle');pg.wait_for_timeout(500)
        # sorting: compare with map data sorted by date + original index
        r=pg.evaluate("""()=>{const M=window.PORTFOLIO.map;const exp=M.map((n,i)=>({n,i})).sort((a,b)=>a.n.date.localeCompare(b.n.date)||a.i-b.i).map(x=>x.n.title);
          const got=[...document.querySelectorAll('.js-card h3')].map(e=>e.textContent);const gotD=[...document.querySelectorAll('.jd-card h3')].map(e=>e.textContent);
          return {eq:JSON.stringify(exp)===JSON.stringify(got),eqD:JSON.stringify(exp)===JSON.stringify(gotD),n:M.length}}""")
        ok(r['eq'] and r['eqD'],f"both modes list all {r['n']} map events in date order (tie = array order)")
        # filters
        cats=pg.evaluate("()=>[...document.querySelectorAll('[data-jc]')].map(b=>[b.dataset.jc,b.querySelector('em').innerText])")
        print('  cat chips',cats)
        exp=pg.evaluate("()=>{const M=window.PORTFOLIO.map;return {video:M.filter(n=>n.cat==='video'||(n.tags||[]).includes('video')).length,nft:M.filter(n=>n.cat==='nft'||(n.tags||[]).includes('nft')).length,star:M.filter(n=>n.star).length,y25:M.filter(n=>n.date.startsWith('2025')).length,y25star:M.filter(n=>n.star&&n.date.startsWith('2025')).length}}")
        if w<500: pg.click('#jFilt')
        pg.click('[data-jc="video"]');pg.wait_for_timeout(300)
        r=pg.evaluate("()=>[document.querySelectorAll('.jd-card').length,document.querySelectorAll('.js-card').length,document.querySelector('#jFound').innerText,location.search]")
        ok(r[0]==exp['video'] and r[1]==exp['video'],f"Video filter -> {r}")
        pg.click('[data-jc="nft"]');pg.wait_for_timeout(300)
        r=pg.evaluate("()=>[document.querySelectorAll('.jd-card').length,document.querySelector('#jFound').innerText]")
        ok(r[0]==exp['nft'],f"NFT (multi-category tags) -> {r}, expected {exp['nft']}")
        pg.click('[data-jc="all"]');pg.click('[data-jy="2025"]');pg.wait_for_timeout(300)
        r=pg.evaluate("()=>[document.querySelectorAll('.jd-card').length,document.querySelector('#jFound').innerText]")
        ok(r[0]==exp['y25'],f"Year 2025 -> {r}")
        pg.click('[data-jh]');pg.wait_for_timeout(300)
        r=pg.evaluate("()=>[document.querySelectorAll('.jd-card').length,[...document.querySelectorAll('.jd-card')].every(c=>c.querySelector('.qp-star')),document.querySelector('#jFound').innerText]")
        ok(r[0]==exp['y25star'] and r[1],f"Highlights only + 2025 -> {r}")
        pg.click('#jReset');pg.wait_for_timeout(300)
        r=pg.evaluate("()=>[document.querySelectorAll('.jd-card').length,document.querySelector('#jFound').innerText,document.querySelector('#jReset').disabled,location.search]")
        ok(r[0]==46 and r[2],f"Reset -> {r}")
        # jump to year
        pg.click('[data-jj="2026"]');pg.wait_for_timeout(600)
        r=pg.evaluate("()=>document.querySelector('.jd-card.on .jd-date b').innerText")
        ok('2026' in r,f"Jump to 2026 in deck -> {r}")
        # mini-timeline click
        pg.locator('.jm').nth(10).click();pg.wait_for_timeout(2500)
        ok(pg.evaluate("()=>document.querySelector('#jdCount').innerText")=='11 / 46','mini timeline click -> 11 / 45')
        # neighbour click
        nb=pg.locator('.jd-card[data-p="11"]').bounding_box()
        pg.evaluate("()=>document.querySelector('#jdStage').scrollIntoView({block:'center',behavior:'instant'})");pg.wait_for_timeout(200);nb=pg.locator('.jd-card[data-p="11"]').bounding_box()
        if nb and w>500:
            pg.mouse.click(nb['x']+40, nb['y']+nb['height']/2);pg.wait_for_timeout(600)
            ok(pg.evaluate("()=>document.querySelector('#jdCount').innerText")=='12 / 46','click on right neighbour brings it to centre')
        # swipe on mobile
        if w<500:
            pg.locator('#jdStage').scroll_into_view_if_needed()
            bb=pg.locator('#jdStage').bounding_box();y=bb['y']+bb['height']*0.7
            pg.evaluate(f"""()=>{{const s=document.querySelector('#jdStage');const mk=(t,x)=>new PointerEvent(t,{{pointerType:'touch',clientX:x,clientY:{y},bubbles:true}});s.dispatchEvent(mk('pointerdown',300));s.dispatchEvent(mk('pointerup',120))}}""")
            pg.wait_for_timeout(600)
            ok(pg.evaluate("()=>document.querySelector('#jdCount').innerText")=='12 / 46','swipe left -> next event')
        cur=pg.evaluate("()=>document.querySelector('.jd-card.on h3').innerText")
        pg.click('[data-jm="story"]');pg.wait_for_timeout(1000)
        r=pg.evaluate("()=>({t:document.querySelector('.js-card.on h3')?.innerText,top:Math.round(document.querySelector('.js-card.on').getBoundingClientRect().top),hash:location.hash,search:location.search})")
        ok(r['t']==cur and abs(r['top']-84)<40,f"deck -> story keeps event '{cur}' {r}")
        pg.evaluate("()=>document.querySelector('#jsNext').click()");pg.wait_for_timeout(1300)
        r2=pg.evaluate("()=>[document.querySelector('#jsCount').innerText,document.querySelector('.js-card.on h3').innerText]")
        print('  HUD next ->',r2)
        cur2=r2[1]
        pg.click('[data-jm="deck"]');pg.wait_for_timeout(500)
        ok(pg.evaluate("()=>document.querySelector('.jd-card.on h3').innerText")==cur2,f"story -> deck keeps event '{cur2}'")
        # copy link
        ctx.grant_permissions(['clipboard-read','clipboard-write'],origin=B)
        pg.click('#jCopy');pg.wait_for_timeout(300)
        clip=pg.evaluate("()=>navigator.clipboard.readText().catch(()=>'n/a')")
        print('  copied:',clip)
        r=pg.evaluate("()=>({o:document.documentElement.scrollWidth>document.documentElement.clientWidth+1})")
        ok(not r['o'],'no horizontal overflow (journey)')
        ok(not err,f'no JS errors {err}')
        # deep links
        for mode in ('interactive','story'):
            pg2=ctx.new_page();e2=[];pg2.on('pageerror',lambda e:e2.append(str(e)))
            pg2.goto(B+f'/journey/?mode={mode}#2025-08-13-my-first-3d-inj-animation',wait_until='networkidle');pg2.wait_for_timeout(3000)
            if mode=='interactive':
                t=pg2.evaluate("()=>[document.querySelector('.jd-card.on h3').innerText,document.querySelector('#jDeck').hidden]")
                ok(t[0]=='My first 3D $INJ animation' and not t[1],f'deep link {mode} -> {t}')
            else:
                t=pg2.evaluate("()=>[document.querySelector('.js-card.on h3')?.innerText,Math.round(document.querySelector('#ev-2025-08-13-my-first-3d-inj-animation').getBoundingClientRect().top),document.querySelector('#jStory').hidden]")
                ok(t[0]=='My first 3D $INJ animation' and abs(t[1]-84)<60 and not t[2],f'deep link {mode} -> {t}')
            ok(not e2,'deep link no JS errors')
            pg2.close()
        # deep link with filter that excludes event -> filters reset
        pg3=ctx.new_page();pg3.goto(B+'/journey/?mode=interactive&cat=video#2025-08-13-my-first-3d-inj-animation',wait_until='networkidle');pg3.wait_for_timeout(600)
        ok(pg3.evaluate("()=>document.querySelector('.jd-card.on h3').innerText")=='My first 3D $INJ animation','deep link overrides excluding filter');pg3.close()
        # localStorage remembered mode
        pg4=ctx.new_page();pg4.goto(B+'/journey/',wait_until='networkidle');pg4.wait_for_timeout(400)
        print('  remembered mode (last was deck):',pg4.evaluate("()=>document.querySelector('[aria-selected=true]').dataset.jm"));pg4.close()
        # video plays on journey
        pg.click('[data-jj="2024"]');pg.wait_for_timeout(600)
        i=pg.evaluate("()=>{const c=[...document.querySelectorAll('.jd-card')].findIndex(c=>c.querySelector('.player'));return c}")
        pg.locator('.jm').nth(i).click();pg.wait_for_timeout(700)
        pg.locator('.jd-card.on .player').click();pg.wait_for_timeout(500)
        ok(pg.evaluate("()=>!!document.querySelector('.jd-card.on .player video')"),'video player opens inside the active card')
        ctx.close()
    b.close()
