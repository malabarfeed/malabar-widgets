import re, sys, os, json
REPO = sys.argv[1]; OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
DEPTS = {
 'hay':      ('Hay Bales',            'widget-hay-forage.html'),
 'shavings': ('Shavings & Bedding',   'widget-bedding.html'),
 'horse':    ('Horse Feed',           'widget-horse-feed.html'),
 'livestock':('Livestock',            'widget-livestock.html'),
 'poultry':  ('Poultry',              'widget-poultry.html'),
 'dog':      ('Dog Food',             'widget-dog-food.html'),
 'cat':      ('Cat Food',             'widget-cat-food.html'),
 'birds':    ('Birds',                'widget-birds.html'),
 'small':    ('Small Animals & Fish', 'widget-small-animals-fish.html'),
}
PAGES = [
 ('widget-shop-hay-shavings.html',           '/hay-and-shavings',        ['hay','shavings']),
 ('widget-shop-horse-livestock-poultry.html','/horse-livestock-poultry', ['horse','livestock','poultry']),
 ('widget-shop-dog-cat.html',                '/dog-and-cat',             ['dog','cat']),
 ('widget-shop-birds-small.html',            '/birds-fish-small-animals',['birds','small']),
]
OLD = {'hay':'/hay-bales','shavings':'/shavings','horse':'/horse-feed','livestock':'/livestock','poultry':'/poultry',
       'dog':'/dog-food','cat':'/cat-food','birds':'/birds','small':'/small-animals-%26-fish'}
NEW = {}
for f, slug, keys in PAGES:
    for k in keys: NEW[k] = slug
CSAVE = "function cSave() { try { localStorage.setItem('mffCart', JSON.stringify(CART)); } catch (e) {} }"
CSAVE_NEW = ("var MYSYNC = Math.random();\n"
 "function cSave() { try { localStorage.setItem('mffCart', JSON.stringify(CART)); } catch (e) {} try { window.dispatchEvent(new CustomEvent('mffsync', { detail: MYSYNC })); } catch (e) {} }")
OPPILL = "function opPill(bump) {"
OPPILL_NEW = ("window.addEventListener('mffsync', function(e) { if (e.detail === MYSYNC) return; cLoad(); opPill(false); if (opEl.classList.contains('mff-open')) opList(); });\n"
 "function opPill(bump) {")
def prep(k, idx):
    t = open(os.path.join(REPO, DEPTS[k][1]), encoding='utf-8').read()
    # links to other departments -> new combined pages
    for dk, old in OLD.items():
        for q in ('"', "'"):
            t = t.replace(q + old + q, q + NEW[dk] + q)
    # keep several widgets on one page in sync (same shopping cart)
    assert t.count(CSAVE) == 1 and t.count(OPPILL) == 1, k
    t = t.replace(CSAVE, CSAVE_NEW).replace(OPPILL, OPPILL_NEW)
    if idx > 0:
        pre = ['mfb', 'mfc', 'mfd'][idx - 1]
        # give this copy its own element names (ids, classes, functions); the cart key and sync event stay shared
        t = re.sub(r'mff(?!Cart|sync)', pre, t)
    return t
SHELL_CSS = r'''<style>
#mff-shop{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;max-width:720px;margin:0 auto;box-sizing:border-box}
#mff-shop *{box-sizing:border-box}
#mff-shop .mff-jump{display:flex;gap:10px;flex-wrap:wrap;justify-content:center;align-items:center;margin:4px 2px 18px}
#mff-shop .mff-jump span{font:700 13px Arial;color:#6b7a89;letter-spacing:.04em;text-transform:uppercase;margin-right:2px}
#mff-shop .mff-jump a{cursor:pointer;font:700 15px Georgia,'Times New Roman',serif;color:#1F3A54;background:#fff;border:1px solid #e3dccb;border-top:3px solid #C9A45C;border-radius:999px;padding:9px 16px;text-decoration:none;box-shadow:0 2px 8px rgba(31,58,84,.08)}
#mff-shop .mff-jump a:hover{background:#f4efe2}
#mff-shop .mff-sec + .mff-sec{margin-top:34px;padding-top:26px;border-top:2px solid #e3dccb}
</style>'''
SHELL_JS = r'''<script>
(function(){
var SEC=__SECS__;
function go(k){var el=document.getElementById('mff-sec-'+k);if(!el)return;try{var f=window.frameElement,p=(window.top||parent);if(f&&p){p.scrollTo({top:f.getBoundingClientRect().top+p.pageYOffset+el.offsetTop-12,behavior:'smooth'});return}}catch(e){}el.scrollIntoView({behavior:'smooth'})}
[].forEach.call(document.querySelectorAll('#mff-shop .mff-jump a'),function(a){a.addEventListener('click',function(e){e.preventDefault();go(a.getAttribute('data-k'))})});
try{var H=decodeURIComponent((window.top||parent).location.hash);if(H.slice(0,3)==='#t='){var k=H.slice(3);if(SEC.indexOf(k)>-1)setTimeout(function(){go(k)},900)}}catch(e){}
})();
</script>'''
for fname, slug, keys in PAGES:
    parts = []
    for i, k in enumerate(keys):
        parts.append('<div class="mff-sec" id="mff-sec-%s">\n%s\n</div>' % (k, prep(k, i)))
    jump = '<div class="mff-jump"><span>Jump to</span>' + ''.join('<a href="#" data-k="%s">%s</a>' % (k, DEPTS[k][0].replace('&', '&amp;')) for k in keys) + '</div>'
    html = '<div id="mff-shop">\n' + SHELL_CSS + '\n' + jump + '\n' + '\n'.join(parts) + '\n</div>\n' + SHELL_JS.replace('__SECS__', json.dumps(keys))
    open(os.path.join(OUT, fname), 'w', encoding='utf-8').write(html)
    print(fname, len(html), keys)
