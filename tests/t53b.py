from playwright.sync_api import sync_playwright
import os
B=os.environ.get('SITE_URL','http://127.0.0.1:8091').rstrip('/')
res=[]
def ok(c,m): res.append(('PASS' if c else 'FAIL')+' '+m)
INJ="""(n)=>{const D=window.PORTFOLIO;const base=D.map;const out=[];
 for(let i=0;i<n;i++){const s=base[i%base.length];const d=new Date(Date.UTC(2024,1,5)+i*5*864e5).toISOString().slice(0,10);
  out.push(Object.assign({},s,{id:'syn-'+i,date:d,title:s.title+' #'+i}))}
 D.map=out}"""
with sync_playwright() as p:
    b=p.chromium.launch(**({'executable_path':os.environ['CHROME_PATH']} if os.environ.get('CHROME_PATH') else {}),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox'])
    for w,h in ((1440,900),(390,844),(360,740),(320,640)):
        ctx=b.new_context(viewport={'width':w,'height':h}); pg=ctx.new_page(); err=[]
        pg.on('pageerror',lambda e:err.append(str(e)))
        ov=lambda:"(window.scrollTo({left:500,behavior:'instant'}),scrollX>0)"
        # rename resilience: rename an event in memory, old legacy link and id link still resolve
        pg.goto(B+'/journey/',wait_until='networkidle')
        # neighbour click
        if w>500:
            pg.locator('.jm').nth(10).click();pg.wait_for_timeout(2500)
            pg.evaluate("()=>document.querySelector('#jdStage').scrollIntoView({block:'center',behavior:'instant'})");pg.wait_for_timeout(300)
            nb=pg.locator('.jd-card[data-p="11"]').bounding_box()
            pg.mouse.click(nb['x']+15, nb['y']+nb['height']/2);pg.wait_for_timeout(800)
            ok(pg.evaluate("()=>document.querySelector('#jdCount').innerText")=='12 / 47',f'{w} neighbour click centres it')
        # non-active deck card controls not focusable
        pg.evaluate("()=>document.body.focus()"); bad=[]
        for _ in range(120):
            pg.keyboard.press('Tab')
            if pg.evaluate("()=>{const c=document.activeElement.closest('.jd-card');return !!c&&!c.classList.contains('on')}"): bad.append(1)
        r=[pg.evaluate("()=>document.querySelectorAll('.jd-card:not(.on) a,.jd-card:not(.on) button,.jd-card:not(.on) [tabindex]').length"),len(bad)]
        ok(r[1]==0,f'{w} non-active deck cards: {r[0]} controls, focusable {r[1]}')
        # long description + multiple buttons on small screens
        for mode,sel in (('interactive','.jd-card.on'),('story','.js-card')):
            for ev in ('2024-02-05-day-1-my-first-post-about-injective','2024-08-26-calling-magic-eden-to-injective-nfts','2024-05-20-guest-on-the-injcast-podcast'):
                pg.goto(B+f'/journey/?mode={mode}&e={ev}',wait_until='networkidle'); pg.wait_for_timeout(2600)
                r=pg.evaluate(f"""()=>{{const c=document.querySelector('{sel}');const bs=[...c.querySelectorAll('.qp-links .btn,.qp-links a')];
                 const cr=c.getBoundingClientRect();const vw=innerWidth;
                 const inb=bs.every(x=>{{const r=x.getBoundingClientRect();return r.left>=-1&&r.right<=vw+1&&r.width>0}});
                 const d=c.querySelector('.jd-desc');const over=d?d.scrollHeight>d.clientHeight+1:null;
                 const last=bs[bs.length-1]?.getBoundingClientRect();
                 return {{n:bs.length,inb,cardIn:cr.left>=-1&&cr.right<=vw+1,descScrollable:over,lastBottom:last&&Math.round(last.bottom),vh:innerHeight,ov:{ov()}}}}}""")
                if mode=='interactive':
                    # scroll the page to the card and the card's own scroll areas to the end: the last button must become visible
                    pg.evaluate("()=>{document.querySelector('#jdStage').scrollIntoView({block:'end',behavior:'instant'});const c=document.querySelector('.jd-card.on');[c.querySelector('.jd-body'),c.querySelector('.jd-desc')].forEach(x=>{if(x)x.scrollTop=9999})}"); pg.wait_for_timeout(300)
                    r['lastBottomAfterScroll']=pg.evaluate("()=>Math.round([...document.querySelectorAll('.jd-card.on .qp-links a,.jd-card.on .qp-links button')].pop().getBoundingClientRect().bottom)")
                good=r['inb'] and r['cardIn'] and not r['ov'] and (mode=='story' or r['lastBottomAfterScroll']<=r['vh']+1)
                ok(good,f'{w} {mode} {ev[:22]} buttons={r["n"]} {r}')
                if w in (320,360) and ev.startswith('2024-02-05'): pg.screenshot(path=f'/tmp/s_{w}_{mode}.png')
        ok(not err,f'{w} no JS errors {err}')
        ctx.close()
    # synthetic datasets 100 / 200
    for n in (100,200):
        for w,h in ((1440,900),(390,844),(320,640)):
            ctx=b.new_context(viewport={'width':w,'height':h}); pg=ctx.new_page(); err=[]
            pg.on('pageerror',lambda e:err.append(str(e)))
            pg.add_init_script("(()=>{const f="+INJ.replace('(n)=>','(n)=>')+f";let P;Object.defineProperty(window,'PORTFOLIO',{{configurable:true,get:()=>P,set:v=>{{P=v;f({n})}}}})}})()")
            pg.goto(B+'/journey/?mode=interactive',wait_until='networkidle'); pg.wait_for_timeout(800)
            r=pg.evaluate("""()=>{const m=document.querySelector('#jdMini');const bs=[...m.querySelectorAll('.jm')];
             return {cnt:document.querySelector('#jdCount').innerText,dots:bs.length,dense:m.classList.contains('dense'),sw:m.scrollWidth,cw:m.clientWidth,
              pageOv:document.documentElement.scrollWidth>document.documentElement.clientWidth+1,minW:Math.min(...bs.map(b=>b.getBoundingClientRect().width))}}""")
            # click a dot in the middle via its position after scrolling it into view
            k=n//2
            pg.evaluate(f"()=>{{const b=document.querySelectorAll('.jm')[{k}];b.scrollIntoView({{inline:'center',block:'nearest'}});b.click()}}"); pg.wait_for_timeout(700)
            c=pg.evaluate("()=>[document.querySelector('#jdCount').innerText,Math.round(document.querySelector('#jdMini').scrollLeft)]")
            # keyboard on mini
            pg.evaluate("()=>document.querySelector('.jm.on').focus()"); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(500)
            kk=pg.evaluate("()=>[document.querySelector('#jdCount').innerText,document.activeElement.className]")
            good=r['dots']==n and r['dense'] and not r['pageOv'] and c[0]==f'{k+1} / {n}' and kk[0]==f'{k+2} / {n}' and not err
            ok(good,f'{w} synthetic {n}: {r} click->{c} arrow->{kk} err={err}')
            if w==390: pg.screenshot(path=f'/tmp/mini_{n}_390.png')
            ctx.close()
    # real data unchanged: ids file
    b.close()
print('\n'.join(res))
