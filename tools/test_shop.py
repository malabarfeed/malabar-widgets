import subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['python3','-m','http.server','8767','--directory','/home/claude/shop/prev2'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
U='http://localhost:8767/loader.html?w='
def cnt(pg):
    return pg.evaluate("""()=>({jump:[].map.call(document.querySelectorAll('.mff-jump a'),a=>a.textContent),
     secs:[].map.call(document.querySelectorAll('.mff-sec'),s=>s.id+':'+s.querySelectorAll('[class$=\"search-filters\"],[class*=\"search-filters \"]').length+' tilegrids/'+(s.querySelector('[class$=\"hero-title\"]')||{}).textContent),
     dupIds:(function(){var m={},d=[];[].forEach.call(document.querySelectorAll('[id]'),function(e){if(m[e.id])d.push(e.id);m[e.id]=1});return d})()})""")
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    def newpg(w=760,h=900):
        pg=b.new_page(viewport={"width":w,"height":h}); pg.errs=[]
        pg.on("pageerror",lambda e:pg.errs.append(str(e))); pg.route("**/img1.wsimg.com/**",lambda r:r.abort()); return pg
    for w in ['widget-shop-hay-shavings.html','widget-shop-horse-livestock-poultry.html','widget-shop-dog-cat.html','widget-shop-birds-small.html']:
        pg=newpg(); pg.goto(U+w); pg.wait_for_timeout(1500); r=cnt(pg); print(w[12:-5],r['jump'],r['secs'],'DUP IDS:',r['dupIds'],'errs',pg.errs); pg.close()
    # hay+shavings: screenshot, tiles in both sections, open a tile in the 2nd section, cart sync
    pg=newpg(); pg.goto(U+'widget-shop-hay-shavings.html'); pg.wait_for_timeout(1500); pg.screenshot(path='s2-full.png',full_page=True)
    pg.click('#mfb-filters > *:nth-child(2)'); pg.wait_for_timeout(600)
    print('B tile opened -> B cards',pg.evaluate("document.querySelectorAll('#mfb-search-widget .mfb-card').length"),'A cards',pg.evaluate("document.querySelectorAll('#mff-search-widget .mff-card').length"),'errs',pg.errs)
    # add to cart from section B (click + on first card), then check A's pill count and both panels
    pg.click('#mfb-search-widget .mfb-card .mfb-qa'); pg.wait_for_timeout(400)
    print('cart pill A:',pg.inner_text('#mff-obn'),' pill B:',pg.inner_text('#mfb-obn'))
    pg.click('#mff-filters > *:nth-child(2)'); pg.wait_for_timeout(500); pg.click('#mff-search-widget .mff-card .mff-qa'); pg.wait_for_timeout(400)
    print('after add in A -> pill A:',pg.inner_text('#mff-obn'),' pill B:',pg.inner_text('#mfb-obn'))
    pg.click('#mfb-ob'); pg.wait_for_timeout(400); print('B order list:',pg.inner_text('#mfb-op').split('Pickup only')[0].replace('\n',' | ')[:230])
    pg.click('#mff-ob'); pg.wait_for_timeout(400); print('A order list:',pg.inner_text('#mff-op').split('Pickup only')[0].replace('\n',' | ')[:230],'errs',pg.errs)
    pg.close()
    # deep links
    for h in ['#f=Suncoast Fine Shavings','#f=Coastal Hay (Georgia)','#t=shavings']:
        pg=newpg(); pg.goto(U+'widget-shop-hay-shavings.html'+h); pg.wait_for_timeout(2500)
        print('deep',h,'-> A open cards',pg.evaluate("document.querySelectorAll('#mff-search-widget .mff-card').length"),'B open cards',pg.evaluate("document.querySelectorAll('#mfb-search-widget .mfb-card').length"),'errs',pg.errs); pg.close()
    pg=newpg(390,844); pg.goto(U+'widget-shop-hay-shavings.html'); pg.wait_for_timeout(1500); pg.screenshot(path='s2-phone.png',full_page=True); pg.close()
    b.close()
srv.terminate()
