import subprocess, time, sys
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['python3','-m','http.server','8768','--directory','/home/claude/shop3/out'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
U='http://localhost:8768/loader.html?w='
PG=['widget-shop-hay-shavings.html','widget-shop-horse-livestock-poultry.html','widget-shop-dog-cat.html','widget-shop-birds-small.html']
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    def newpg(w=760,h=900):
        pg=b.new_page(viewport={"width":w,"height":h}); pg.errs=[]
        pg.on("pageerror",lambda e:pg.errs.append(str(e))); pg.route("**/img1.wsimg.com/**",lambda r:r.abort()); pg.route("**/malabarfeed.github.io/**",lambda r:r.abort()); return pg
    for w in PG:
        pg=newpg(); pg.goto(U+w); pg.wait_for_timeout(1500)
        r=pg.evaluate("""()=>({inputs:document.querySelectorAll('input.mff-search-input').length,heros:document.querySelectorAll('.mff-hero').length,obs:document.querySelectorAll('#mff-ob').length,
          heads:[].map.call(document.querySelectorAll('.mff-sech'),h=>h.textContent+':'+(function(){var n=h.nextElementSibling,c=0;while(n&&n.classList.contains('mff-brand')){c++;n=n.nextElementSibling}return c})()),
          title:document.querySelector('.mff-hero-title').textContent,
          dup:(function(){var m={},d=[];[].forEach.call(document.querySelectorAll('[id]'),function(e){if(m[e.id])d.push(e.id);m[e.id]=1});return d})()})""")
        print(w[12:-5],r,'errs',pg.errs)
        pg.screenshot(path='m-%s.png'%w[12:-5],full_page=True); pg.close()
    # behaviour on hay-shavings
    pg=newpg(); pg.goto(U+PG[0]); pg.wait_for_timeout(1500)
    pg.click('.mff-brand[data-l="1|Hemp Shavings"]'); pg.wait_for_timeout(700)
    print('hemp:',pg.inner_text('.mff-pop-head'),'| active', pg.evaluate("[].map.call(document.querySelectorAll('.mff-brand.mff-active'),e=>e.getAttribute('data-l'))"),'| cards',pg.evaluate("document.querySelectorAll('.mff-card').length"))
    pg.click('.mff-brand[data-l="0|*"]'); pg.wait_for_timeout(700); print('all hay:',pg.inner_text('.mff-pop-head'),'cards',pg.evaluate("document.querySelectorAll('.mff-card').length"))
    pg.click('.mff-brand[data-l="All"]'); pg.wait_for_timeout(700); print('show all:',pg.inner_text('.mff-pop-head'),'cards',pg.evaluate("document.querySelectorAll('.mff-card').length"))
    pg.screenshot(path='m-all.png',full_page=True)
    pg.fill('#mff-input','shav'); pg.wait_for_timeout(600); print('search shav:',pg.inner_text('.mff-pop-head'))
    pg.fill('#mff-input','hay'); pg.wait_for_timeout(600); print('search hay:',pg.inner_text('.mff-pop-head'))
    pg.fill('#mff-input','gate'); pg.wait_for_timeout(600); print('search gate:',pg.inner_text('.mff-pop').replace('\n',' | ')[:160])
    pg.fill('#mff-input',''); pg.wait_for_timeout(300)
    pg.click('.mff-brand[data-l="Alll"]') if False else None
    pg.click('.mff-brand[data-l="0|Three-Tie Bales"]'); pg.wait_for_timeout(500); pg.click('.mff-card .mff-qa'); pg.wait_for_timeout(300)
    pg.click('.mff-brand[data-l="1|Pellets"]'); pg.wait_for_timeout(500); pg.click('.mff-card .mff-qa'); pg.wait_for_timeout(300)
    pg.click('#mff-ob'); pg.wait_for_timeout(400); print('cart:',pg.inner_text('#mff-obn'), pg.inner_text('#mff-op').split('Pickup only')[0].replace('\n',' | ')[:200]); print('errs',pg.errs); pg.close()
    for h,lab in [('#f=Suncoast Fine Shavings','shav item'),('#f=Coastal Hay (Georgia)','hay item'),('#t=shavings','section')]:
        pg=newpg(); pg.goto(U+PG[0]+h); pg.wait_for_timeout(3000)
        print('deep',h,'-> active',pg.evaluate("[].map.call(document.querySelectorAll('.mff-brand.mff-active'),e=>e.getAttribute('data-l'))"),'sel',pg.evaluate("[].map.call(document.querySelectorAll('.mff-card.mff-sel .mff-card-name'),e=>e.textContent)"),'errs',pg.errs); pg.close()
    # feed page: duplicate sweet feed, other-dept links, tile click in poultry
    pg=newpg(); pg.goto(U+PG[1]); pg.wait_for_timeout(1500)
    pg.click('.mff-brand[data-l="2|Chickens"]'); pg.wait_for_timeout(600); print('chickens:',pg.inner_text('.mff-pop-head'))
    pg.fill('#mff-input','sweet'); pg.wait_for_timeout(600); print('sweet:',pg.inner_text('.mff-pop-head'))
    pg.fill('#mff-input','dog'); pg.wait_for_timeout(600); print('dog (other dept):',pg.inner_text('.mff-pop').replace('\n',' | ')[:200], [a for a in pg.evaluate("[].map.call(document.querySelectorAll('.mff-o'),a=>a.getAttribute('href'))")][:3])
    print('errs',pg.errs); pg.close()
    for w in (390,):
        pg=newpg(w,844); pg.goto(U+PG[0]); pg.wait_for_timeout(1500); pg.click('.mff-brand[data-l="1|Hemp Shavings"]'); pg.wait_for_timeout(700); pg.screenshot(path='m-phone.png',full_page=True); pg.close()
    b.close()
srv.terminate()
