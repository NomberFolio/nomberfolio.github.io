"""INJ Playground integration:
hero founder badge, anchor offset/reduced motion, Experience project block,
About link, My Journey event (map, Interactive Journey, Extended Story, filters),
responsive layout and privacy (no private repository link)."""
import os
from playwright.sync_api import sync_playwright

B = os.environ.get('SITE_URL', 'http://127.0.0.1:8091').rstrip('/')
res = []
def ok(c, m): res.append(('PASS ' if c else 'FAIL ') + str(m))

EID = '2026-12-25-the-launch-of-inj-playground'
TITLE = 'The launch of INJ Playground'
DESC = ('I launched INJ Playground, a community-driven discovery hub created to showcase games, tools, '
        'creative projects, and interactive experiences across the Injective ecosystem.')
OFFICIAL = {
    'website': 'https://inj-playground.vercel.app/',
    'x': 'https://x.com/INJPlayground',
    'telegram': 'https://t.me/INJPlayground',
}
ANNOUNCEMENT = 'https://x.com/INJPlayground/status/2136796309130813788'

with sync_playwright() as p:
    b = p.chromium.launch(**({'executable_path': os.environ['CHROME_PATH']} if os.environ.get('CHROME_PATH') else {}),
                          args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'])

    for w, h in ((1280, 720), (1366, 768), (1440, 900), (1920, 1080), (430, 932), (390, 844), (320, 700)):
        ctx = b.new_context(viewport={'width': w, 'height': h}, has_touch=w < 500)
        pg = ctx.new_page(); err = []
        pg.on('pageerror', lambda e: err.append(str(e)))
        pg.goto(B + '/', wait_until='networkidle'); pg.wait_for_timeout(700)
        pg.wait_for_function("()=>{const i=document.querySelector('.tag.vfounder img');return !!(i&&i.complete&&i.naturalWidth>0)}", timeout=5000)
        pg.evaluate("()=>document.querySelector('#inj-playground').scrollIntoView({block:'center',behavior:'instant'})")
        pg.wait_for_function("()=>{const i=document.querySelector('#inj-playground .inj-logo img');return !!(i&&i.complete&&i.naturalWidth>0)}", timeout=5000)

        r = pg.evaluate("""()=>{
          const q=s=>document.querySelector(s), rect=e=>e.getBoundingClientRect();
          const tags=[...document.querySelectorAll('.hero-titles .tag')];
          const founder=q('.tag.vfounder'), im=founder&&founder.querySelector('img');
          const open=q('.open-tag'), group=q('.hero-titles');
          const tagRow=q('.hero .tag-row'), allPills=[...tagRow.querySelectorAll('.tag')];
          const pillXs=[...new Set(allPills.map(e=>Math.round(rect(e).left)))], pillYs=[...new Set(allPills.map(e=>Math.round(rect(e).top)))];
          const inj=q('#inj-playground'), card=q('.inj-card');
          const links=[...document.querySelectorAll('#inj-playground .inj-links a')].map(a=>({t:a.innerText.replace(/\\s+/g,' ').trim(),h:a.getAttribute('href'),tg:a.getAttribute('target'),rel:a.getAttribute('rel')}));
          const about=q('.about-inj-link');
          return {
            n:tags.length,
            texts:tags.map(t=>t.innerText.replace(/\\s+/g,' ').trim()),
            href:founder&&founder.getAttribute('href'),
            heights:tags.map(t=>+rect(t).height.toFixed(1)),
            fonts:tags.map(t=>getComputedStyle(t).fontSize),
            radii:tags.map(t=>getComputedStyle(t).borderRadius),
            pads:tags.map(t=>getComputedStyle(t).padding),
            rows:new Set(tags.map(t=>Math.round(rect(t).top))).size,
            iconOk:!!im&&im.complete&&im.naturalWidth>0&&/inj-playground\\.webp/.test(im.getAttribute('src')),
            heroH:+rect(q('#heroWrap')).height.toFixed(1),
            openSeparate:!!open&&rect(open).top>=rect(group).bottom-1,
            gridCols:getComputedStyle(tagRow).gridTemplateColumns.split(' ').filter(x=>x&&x!=='none').length,
            pillsN:allPills.length, pillXs:pillXs.length, pillYs:pillYs.length,
            pillW:+rect(allPills[0]).width.toFixed(1), rowW:+rect(tagRow).width.toFixed(1),
            pillsWrapOk:allPills.every(e=>e.scrollWidth<=e.clientWidth+1),
            blockText:inj?inj.innerText.replace(/\\s+/g,' ').trim():'',
            blockId:inj&&inj.id,
            cardInView:!!card&&rect(card).left>=-1&&rect(card).right<=innerWidth+1,
            links,
            logoOk:(()=>{const i=q('#inj-playground .inj-logo img');return !!i&&i.complete&&i.naturalWidth>0})(),
            githubInBlock:!!inj&&[...inj.querySelectorAll('a')].some(a=>/github\\.com/i.test(a.getAttribute('href')||''))||/github/i.test(inj?inj.innerText:''),
            aboutHref:about&&about.getAttribute('href'),
            aboutSentence:(()=>{const t=about?about.closest('p')?.innerText.replace(/\\s+/g,' '):'';return t})(),
            overflow:document.documentElement.scrollWidth>document.documentElement.clientWidth+1
          };
        }""")

        ok(r['n'] == 3 and r['texts'] == ['Injective Ambassador', 'Verified CMC Creator', 'Founder of INJ Playground'],
           f'{w} hero has the 3 professional titles {r["texts"]}')
        ok(r['href'] == '#inj-playground' and r['iconOk'], f'{w} founder badge links to #inj-playground with original logo')
        ok(max(r['heights']) - min(r['heights']) < 0.3 and len(set(r['fonts'])) == 1 and len(set(r['radii'])) == 1 and len(set(r['pads'])) == 1,
           f'{w} hero titles share height/font/padding/radius {r["heights"]} {r["fonts"]} {r["pads"]} {r["radii"]}')
        if w >= 1280:
            ok(r['openSeparate'], f'{w} open-to-collaborations is a separate compact line')
            ok(r['rows'] == 1 and r['heroH'] <= 763, f'{w} desktop hero titles fit one row and hero height did not grow ({r["heroH"]}px)')
        else:
            ok(r['gridCols'] == 2 and r['pillsN'] == 4 and r['pillXs'] == 2 and r['pillYs'] == 2
               and r['pillsWrapOk'] and abs(r['pillW'] - (r['rowW'] - 6) / 2) < 1.5,
               f'{w} mobile hero pills form a full-width 2x2 grid {r["pillW"]}px x 4 in {r["rowW"]}px')
        ok(r['blockId'] == 'inj-playground' and 'Building for the Ecosystem' in r['blockText'], f'{w} INJ Playground block and subheading present')
        bt = r['blockText'].lower()
        ok(all(x in bt for x in ('inj playground', 'founder & developer', 'released', 'injective ecosystem discovery hub.',
               'a community-driven discovery hub showcasing games, tools, creative projects, and interactive experiences built around the injective ecosystem.',
               'i created inj playground to give community builders greater visibility and make their creations easier to discover, explore, and preserve.',
               'ecosystem growth', 'community builders', 'development', 'discovery')),
           f'{w} INJ Playground block copy and tags complete')
        ok(r['logoOk'] and not r['githubInBlock'], f'{w} project logo loads and private GitHub is not referenced')
        ok([x['h'] for x in r['links']] == [OFFICIAL['website'], OFFICIAL['x'], OFFICIAL['telegram']]
           and [x['t'] for x in r['links']] == ['Explore Website ↗', 'X / Twitter ↗', 'Telegram ↗']
           and all(x['tg'] == '_blank' and 'noopener' in (x['rel'] or '') for x in r['links']),
           f'{w} 3 official project links are correct and external-safe {r["links"]}')
        ok(r['cardInView'] and not r['overflow'], f'{w} card fits viewport; no horizontal overflow')
        ok(r['aboutHref'] == '#inj-playground'
           and r['aboutSentence'] == "Beyond content creation, I'm also the founder of INJ Playground, a community-driven discovery hub for projects built around the Injective ecosystem.",
           f'{w} About sentence links to #inj-playground')
        ok(not err, f'{w} home no JS errors {err}')
        ctx.close()

    # anchor scroll: smooth with sticky-nav offset; reduced motion jumps instantly
    for rm in (False, True):
        label = 'reduced-motion' if rm else 'normal'
        ctx = b.new_context(viewport={'width': 1440, 'height': 900}, reduced_motion='reduce' if rm else 'no-preference')
        pg = ctx.new_page(); err = []
        pg.on('pageerror', lambda e: err.append(str(e)))
        pg.goto(B + '/', wait_until='networkidle'); pg.wait_for_timeout(500)
        sb = pg.evaluate("()=>getComputedStyle(document.documentElement).scrollBehavior")
        pg.click('.tag.vfounder')
        pg.wait_for_timeout(120 if rm else 1800)
        r = pg.evaluate("""()=>{const t=document.querySelector('#inj-playground').getBoundingClientRect().top,
          n=document.querySelector('.nav').getBoundingClientRect().bottom;
          return {top:Math.round(t),navBottom:Math.round(n),hash:location.hash,sy:Math.round(scrollY)}}""")
        ok(r['hash'] == '#inj-playground' and r['sy'] > 500 and r['top'] >= r['navBottom'] + 16 and r['top'] <= r['navBottom'] + 30,
           f'{label} badge scrolls to #inj-playground below sticky nav {r}')
        ok((sb == 'auto') if rm else (sb == 'smooth'), f'{label} scroll-behavior={sb}')
        # About link uses the same anchor offset
        pg.evaluate("()=>scrollTo({top:0,behavior:'instant'})"); pg.wait_for_timeout(200)
        pg.click('.about-inj-link'); pg.wait_for_timeout(120 if rm else 1800)
        r2 = pg.evaluate("""()=>{const t=document.querySelector('#inj-playground').getBoundingClientRect().top,
          n=document.querySelector('.nav').getBoundingClientRect().bottom;return {top:Math.round(t),navBottom:Math.round(n),hash:location.hash}}""")
        ok(r2['hash'] == '#inj-playground' and r2['top'] >= r2['navBottom'] + 16 and r2['top'] <= r2['navBottom'] + 30,
           f'{label} About link scrolls to the same block below nav {r2}')
        ok(not err, f'{label} anchor no JS errors {err}')
        ctx.close()

    # event data contract + map + journey
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, has_touch=False)
    pg = ctx.new_page(); err = []
    pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto(B + '/', wait_until='networkidle'); pg.wait_for_timeout(700)
    ev = pg.evaluate("(id)=>{const D=window.PORTFOLIO;const e=D.map.find(x=>x.id===id);return {e,n:D.map.length,ids:D.map.map(x=>x.id)}}", EID)
    e = ev['e'] or {}
    ok(ev['n'] == 47 and len(set(ev['ids'])) == 47 and all(ev['ids']), f'data: 47 events, unique ids')
    ok(e.get('date') == '2026-12-25' and e.get('cat') == 'milestone' and e.get('title') == TITLE and e.get('desc') == DESC
       and e.get('img') == 'assets/journey/inj-playground-release.png', f'event contract: {e.get("date")} {e.get("cat")} {e.get("title")!r}')
    ok(e.get('link') == OFFICIAL['website'] and e.get('xu') == ANNOUNCEMENT, f'event links: {e.get("xu")} + {e.get("link")}')
    ok('github' not in str(e).lower(), f'event has no private repository link')
    r = pg.evaluate("()=>({qCount:document.querySelector('#qCount').innerText,nodes:document.querySelectorAll('.q-node').length})")
    ok(r['qCount'] == '47' and r['nodes'] == 47, f'map counters auto-update {r}')

    # map deep link -> event panel -> journey -> back to map
    pg.goto(B + '/?e=' + EID + '#quest', wait_until='networkidle'); pg.wait_for_timeout(1400)
    r = pg.evaluate("""()=>{const p=document.querySelector('#qPanel');
      const img=p.querySelector('img');
      return {title:p.querySelector('h4')?.textContent,cat:p.querySelector('.qp-cat')?.innerText,
        desc:p.querySelector('p')?.innerText,imgOk:!!img&&img.complete&&img.naturalWidth>0,
        imgsrc:img?.getAttribute('src'),
        links:[...p.querySelectorAll('.qp-links a')].map(a=>[a.innerText.replace(/\\s+/g,' ').trim(),a.getAttribute('href'),a.getAttribute('target')]),
        journey:document.querySelector('.q-journey')?.getAttribute('href'),
        mapTop:Math.round(document.querySelector('#quest').getBoundingClientRect().top)}}""")
    ok(r['title'] == TITLE and r['cat'] == 'MILESTONE' and r['desc'] == DESC
       and r['imgOk'] and r['imgsrc'] == 'assets/journey/inj-playground-release.png',
       f'map event panel shows title/category/description/release cover {r["title"]!r} {r["cat"]}')
    ok(any(x[1] == OFFICIAL['website'] for x in r['links']) and any(x[1] == ANNOUNCEMENT for x in r['links'])
       and all('github' not in x[1].lower() for x in r['links']), f'map event links {r["links"]}')
    ok(r['journey'] == '/journey/?e=' + EID, f'map journey button targets event {r["journey"]}')
    pg.click('.q-journey'); pg.wait_for_load_state('networkidle'); pg.wait_for_timeout(1400)
    r = pg.evaluate("""()=>{const c=document.querySelector('.jd-card.on');
      return {title:c?.querySelector('h3')?.textContent,count:document.querySelector('#jdCount').innerText,
        total:document.querySelector('#jTotal').innerText,cat:c?.querySelector('.qp-cat')?.innerText,
        date:c?.querySelector('.jd-date b')?.textContent,
        imgOk:(()=>{const i=c?.querySelector('.j-media img');return !!i&&i.complete&&i.naturalWidth>0})(),
        links:[...c.querySelectorAll('.qp-links a')].map(a=>[a.innerText.replace(/\\s+/g,' ').trim(),a.getAttribute('href')]),
        back:document.querySelector('.j-back')?.getAttribute('href')}}""")
    ok(r['title'] == TITLE and r['count'] == '47 / 47' and r['total'] == '47' and r['cat'] == 'MILESTONE'
       and r['date'] == 'Dec 25, 2026' and r['imgOk'],
       f'Interactive Journey deep link shows new event {r["title"]!r} {r["count"]} {r["date"]}')
    ok(any(x[1] == OFFICIAL['website'] for x in r['links']) and any(x[1] == ANNOUNCEMENT for x in r['links'])
       and all('github' not in x[1].lower() for x in r['links']), f'journey event links {r["links"]}')
    ok(r['back'] == '/?e=' + EID + '#quest', f'journey back link targets event {r["back"]}')
    pg.click('.j-back'); pg.wait_for_load_state('networkidle'); pg.wait_for_timeout(1200)
    r = pg.evaluate("()=>[document.querySelector('#qPanel h4')?.textContent,Math.round(document.querySelector('#quest').getBoundingClientRect().top)]")
    ok(r[0] == TITLE and -5 < r[1] < 150, f'map <-> journey round trip returns to event {r}')

    # Extended Story direct link + presence in both modes + milestone filter
    for link in ('/journey/?mode=story#' + EID, '/journey/?mode=interactive&e=' + EID):
        pg.goto(B + link, wait_until='networkidle'); pg.wait_for_timeout(2800)
        r = pg.evaluate("""(id)=>{return {deck:!!document.querySelector('.jd-card.on h3'),
          deckTitle:document.querySelector('.jd-card.on h3')?.textContent,
          storyEl:!!document.querySelector('#ev-'+id),
          storyTitle:document.querySelector('#ev-'+id+' h3')?.textContent,
          storyOn:document.querySelector('.js-card.on h3')?.textContent,
          cards:[...document.querySelectorAll('.jd-card h3')].map(x=>x.textContent).includes('The launch of INJ Playground'),
          stories:[...document.querySelectorAll('.js-card h3')].map(x=>x.textContent).includes('The launch of INJ Playground')}}""", EID)
        ok(r['deck'] and r['deckTitle'] == TITLE and r['storyEl'] and r['storyTitle'] == TITLE and r['cards'] and r['stories'],
           f'direct link {link.split("mode=")[1][:11]} shows event in both modes')
    pg.goto(B + '/journey/?mode=interactive', wait_until='networkidle'); pg.wait_for_timeout(700)
    pg.click('[data-jc=milestone]'); pg.wait_for_timeout(500)
    r = pg.evaluate("""(id)=>{const M=window.PORTFOLIO.map.filter(e=>e.cat==='milestone'||(e.tags||[]).includes('milestone'));
      const cards=[...document.querySelectorAll('.jd-card h3')].map(x=>x.textContent);
      return {n:M.length,cards:cards.length,found:document.querySelector('#jFound').innerText,has:cards.includes('The launch of INJ Playground'),
        chip:document.querySelector('[data-jc=milestone] em').textContent}}""", EID)
    ok(r['n'] == r['cards'] == int(r['chip']) and r['has'] and f'of 47' in r['found'],
       f'Milestone filter includes new event {r}')
    ok(not err, f'map/journey no JS errors {err}')
    ctx.close()

    # mobile journey event sanity: card and links fit, no overflow
    for w, h in ((390, 844), (320, 700)):
        ctx = b.new_context(viewport={'width': w, 'height': h}, has_touch=True)
        pg = ctx.new_page(); err = []
        pg.on('pageerror', lambda e: err.append(str(e)))
        pg.goto(B + '/journey/?mode=interactive&e=' + EID, wait_until='networkidle'); pg.wait_for_timeout(1400)
        r = pg.evaluate("""()=>{const c=document.querySelector('.jd-card.on'), cr=c.getBoundingClientRect();
          const bs=[...c.querySelectorAll('.qp-links a')].map(a=>a.getBoundingClientRect());
          return {cardIn:cr.left>=-1&&cr.right<=innerWidth+1,btnsIn:bs.every(x=>x.left>=-1&&x.right<=innerWidth+1&&x.width>0),
            overflow:document.documentElement.scrollWidth>document.documentElement.clientWidth+1}}""")
        ok(r['cardIn'] and r['btnsIn'] and not r['overflow'], f'{w} mobile journey event card and links fit {r}')
        ok(not err, f'{w} mobile journey no JS errors {err}')
        ctx.close()

    b.close()
print('\n'.join(res))
