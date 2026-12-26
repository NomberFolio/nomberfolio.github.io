from playwright.sync_api import sync_playwright
import os
B=os.environ.get('SITE_URL','http://127.0.0.1:8091').rstrip('/')
res=[]
def ok(c,m): res.append(('PASS' if c else 'FAIL')+' '+m)
REN="""(()=>{let P;Object.defineProperty(window,'PORTFOLIO',{configurable:true,get:()=>P,set:v=>{P=v;const e=v.map.find(x=>x.id==='2024-11-29-i-ate-the-injective-cap-i-bought-for-1000-inj');if(e)e.title='RENAMED TITLE'}})})()"""
with sync_playwright() as p:
    b=p.chromium.launch(**({'executable_path':os.environ['CHROME_PATH']} if os.environ.get('CHROME_PATH') else {}),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox'])
    for w,h in ((1440,900),(390,844)):
        ctx=b.new_context(viewport={'width':w,'height':h}); pg=ctx.new_page(); err=[]
        pg.on('pageerror',lambda e:err.append(str(e)))
        pg.add_init_script(REN)
        for link in ('/journey/?mode=story#2024-11-29-i-ate-the-injective-cap-i-bought-for-1000-inj','/journey/?mode=interactive&e=2024-11-29-i-ate-the-injective-cap-i-bought-for-1000-inj'):
            pg.goto(B+link,wait_until='networkidle'); pg.wait_for_timeout(2800)
            r=pg.evaluate("()=>(document.querySelector('.js-card.on h3')||document.querySelector('.jd-card.on h3')).textContent")
            ok(r=='RENAMED TITLE',f'{w} after rename, old link still resolves: {link.split("#")[-1][-20:]} -> {r}')
        pg.goto(B+'/?e=2024-11-29-i-ate-the-injective-cap-i-bought-for-1000-inj#quest',wait_until='networkidle'); pg.wait_for_timeout(1200)
        r=pg.evaluate("()=>document.querySelector('#qPanel h4').textContent")
        ok(r=='RENAMED TITLE',f'{w} map ?e= after rename -> {r}')
        ok(not err,f'{w} rename test no JS errors {err}')
        ctx.close()
    # map without param unchanged; unknown param
    pg=b.new_page(viewport={'width':1440,'height':900}); err=[]
    pg.on('pageerror',lambda e:err.append(str(e)))
    pg.goto(B+'/',wait_until='networkidle'); pg.wait_for_timeout(1000)
    r=pg.evaluate("()=>[document.querySelector('#qPanel h4').textContent,Math.round(scrollY),document.querySelectorAll('.q-node').length]")
    ok(r[0]=='Knighted on day 66' and r[1]==0 and r[2]==47,f'map without ?e unchanged {r}')
    pg.goto(B+'/?e=does-not-exist#quest',wait_until='networkidle'); pg.wait_for_timeout(1000)
    r=pg.evaluate("()=>document.querySelector('#qPanel h4').textContent")
    ok(r=='Knighted on day 66',f'map unknown ?e -> default {r}')
    # legacy slug on map ?e
    pg.goto(B+'/?e=2025-08-13-my-first-3d-inj-animation#quest',wait_until='networkidle'); pg.wait_for_timeout(1000)
    ok(pg.evaluate("()=>document.querySelector('#qPanel h4').textContent")=='My first 3D $INJ animation','map ?e=id selects event')
    # map NY count
    ok(pg.evaluate("()=>document.querySelector('.q-ny em').textContent")=='4','map New Year count 4')
    # keyboard arrows in story HUD
    pg.goto(B+'/journey/?mode=story',wait_until='networkidle'); pg.wait_for_timeout(800)
    pg.evaluate("()=>scrollTo({top:2500,behavior:'instant'})"); pg.wait_for_timeout(600)
    pg.focus('#jsNext'); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(1500)
    r=pg.evaluate("()=>[document.querySelector('#jsCount').innerText.replace(/\\s+/g,' '),document.activeElement.id]")
    print('  story arrow key ->',r)
    # Tab order story mode
    pg.evaluate("()=>scrollTo({top:0,behavior:'instant'})"); pg.evaluate("()=>document.body.focus()")
    bad=[]
    for i in range(90):
        pg.keyboard.press('Tab')
        s=pg.evaluate("()=>{const a=document.activeElement;return (a.closest('#jDeck')?'DECK:':'')+a.tagName+(a.id?'#'+a.id:'')}")
        if s.startswith('DECK'): bad.append(s)
    ok(not bad,f'story mode Tab never lands in hidden deck {bad[:3]}')
    pg.goto(B+'/journey/?mode=interactive',wait_until='networkidle'); pg.wait_for_timeout(500)
    bad=[]
    for i in range(90):
        pg.keyboard.press('Tab')
        s=pg.evaluate("()=>{const a=document.activeElement;const c=a.closest('.jd-card');return (a.closest('#jStory')?'STORY:':'')+(a.closest('#jsHud')?'HUD:':'')+(c&&!c.classList.contains('on')?'OFFCARD:':'')+a.tagName}")
        if s.startswith(('STORY','HUD','OFFCARD')): bad.append(s)
    ok(not bad,f'deck mode Tab never lands in hidden story/HUD/inactive cards {bad[:3]}')
    ok(not err,f'no JS errors {err}')
    b.close()
print('\n'.join(res))
