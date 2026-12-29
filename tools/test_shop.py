import json, subprocess, time, sys
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['python3','-m','http.server','8765','--directory','/home/claude/shop/out'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
U='http://localhost:8765/loader.html?w='
def info(pg):
    return pg.evaluate("""()=>({tabs:[].map.call(document.querySelectorAll('.mff-tab'),b=>b.textContent+(b.classList.contains('on')?'*':'')),
      cards:document.querySelectorAll('.mff-card').length, tiles:document.querySelectorAll('.mff-search-filters > *').length,
      widgets:document.querySelectorAll('#mff-search-widget').length, scripts:document.querySelectorAll('body > script').length})""")
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    def newpg(w=760,h=900):
        pg=b.new_page(viewport={"width":w,"height":h}); pg.errs=[]
        pg.on("pageerror",lambda e:pg.errs.append(str(e)))
        pg.route("**/img1.wsimg.com/**",lambda r:r.abort())
        return pg
    # 1 hay & shavings, tab switching
    pg=newpg(); pg.goto(U+'widget-shop-hay-shavings.html'); pg.wait_for_timeout(1200)
    print('1 load      ',info(pg))
    pg.click('.mff-tab:nth-child(2)'); pg.wait_for_timeout(800); print('1 shavings  ',info(pg))
    pg.click('.mff-tab:nth-child(1)'); pg.wait_for_timeout(800); print('1 back hay  ',info(pg))
    for i in range(4):
        pg.click('.mff-tab:nth-child(%d)'%(2 if i%2==0 else 1)); pg.wait_for_timeout(400)
    print('1 after 4 more switches',info(pg),'errs',pg.errs)
    pg.screenshot(path='shop-hay.png',full_page=False)
    # click a type tile and a product card inside the 2nd tab
    pg.click('.mff-tab:nth-child(2)'); pg.wait_for_timeout(600)
    pg.click('.mff-search-filters > *:nth-child(1)'); pg.wait_for_timeout(500)
    print('1 type tile opens row, cards:',pg.evaluate("document.querySelectorAll('.mff-card').length"),'errs',pg.errs)
    pg.close()
    # 2 deep links
    for w,h in [('widget-shop-hay-shavings.html','#f=Suncoast Fine Shavings'),('widget-shop-hay-shavings.html','#f=Coastal Hay (Georgia)'),('widget-shop-horse-livestock-poultry.html','#t=poultry'),('widget-shop-horse-livestock-poultry.html','#f=Layer Pellets 50#'),('widget-shop-dog-cat.html','#f=Pro Force Senior'),('widget-shop-birds-small.html','#t=small')]:
        pg=newpg(); pg.goto(U+w+h); pg.wait_for_timeout(1500); print('2',h.ljust(30),[t for t in info(pg)['tabs'] if t.endswith('*')],'errs',pg.errs); pg.close()
    # 3 all four shells load every tab
    for w,n in [('widget-shop-horse-livestock-poultry.html',3),('widget-shop-dog-cat.html',2),('widget-shop-birds-small.html',2)]:
        pg=newpg(); pg.goto(U+w); pg.wait_for_timeout(1200)
        for i in range(1,n+1):
            pg.click('.mff-tab:nth-child(%d)'%i); pg.wait_for_timeout(700); r=info(pg); print('3',w[12:-5],i,r['tabs'],'tiles',r['tiles'],'widgets',r['widgets'])
        print('   errs',pg.errs); pg.close()
    # 4 shared cart across tabs
    pg=newpg(); pg.goto(U+'widget-shop-hay-shavings.html'); pg.wait_for_timeout(600)
    pg.evaluate("localStorage.setItem('mffCart',JSON.stringify([{n:'Coastal Hay (Georgia)',p:'11.99',q:2},{n:'Suncoast Fine Shavings',p:'8.19',q:1}]))"); pg.reload(); pg.wait_for_timeout(1200)
    pg.click('#mff-ob'); pg.wait_for_timeout(400); a=pg.inner_text('#mff-op').split('Pickup only')[0].replace('\n',' | ')[:200]
    pg.click('.mff-tab:nth-child(2)'); pg.wait_for_timeout(800); pg.click('#mff-ob'); pg.wait_for_timeout(400); c=pg.inner_text('#mff-op').split('Pickup only')[0].replace('\n',' | ')[:200]
    print('4 cart in hay tab    :',a); print('4 cart in shavings tab:',c,'errs',pg.errs); pg.close()
    # 5 phone
    pg=newpg(390,844); pg.goto(U+'widget-shop-horse-livestock-poultry.html'); pg.wait_for_timeout(1500); pg.screenshot(path='shop-phone.png'); print('5 phone',info(pg)['tabs'],pg.errs); pg.close()
    b.close()
srv.terminate()
