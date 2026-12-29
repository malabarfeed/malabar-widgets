import re, sys, os, json
REPO = sys.argv[1]; OUT = sys.argv[2]; BASE = sys.argv[3] if len(sys.argv) > 3 else 'https://malabarfeed.github.io/malabar-widgets/'
os.makedirs(OUT, exist_ok=True)
# department key -> (label, source widget, new fragment file)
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
PAGES = [  # (shell file, page slug, [dept keys])
 ('widget-shop-hay-shavings.html',          '/hay-and-shavings',         ['hay','shavings']),
 ('widget-shop-horse-livestock-poultry.html','/horse-livestock-poultry', ['horse','livestock','poultry']),
 ('widget-shop-dog-cat.html',               '/dog-and-cat',              ['dog','cat']),
 ('widget-shop-birds-small.html',           '/birds-fish-small-animals', ['birds','small']),
]
OLD = {'hay':'/hay-bales','shavings':'/shavings','horse':'/horse-feed','livestock':'/livestock','poultry':'/poultry',
       'dog':'/dog-food','cat':'/cat-food','birds':'/birds','small':'/small-animals-%26-fish'}
NEW = {}
for f, slug, keys in PAGES:
    for k in keys: NEW[k] = slug
def frag_name(k): return 'frag-%s.html' % k
# 1) fragments: copy of each department widget with the "other departments" links pointing at the new pages
for k,(label,src) in DEPTS.items():
    t = open(os.path.join(REPO, src), encoding='utf-8').read()
    n = 0
    for dk, old in OLD.items():
        for q in ('"', "'"):
            tok = q + old + q
            c = t.count(tok)
            if c: t = t.replace(tok, q + NEW[dk] + q); n += c
    open(os.path.join(OUT, frag_name(k)), 'w', encoding='utf-8').write(t)
    print('frag', k, 'link rewrites', n)
# 2) shells
SHELL = r'''<div id="mff-shop">
<style>
#mff-shop{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;max-width:720px;margin:0 auto;padding:4px 0 0;box-sizing:border-box}
#mff-shop *{box-sizing:border-box}
#mff-shop .mff-tabs{display:flex;gap:10px;margin:6px 2px 14px;flex-wrap:wrap}
#mff-shop .mff-tab{flex:1 1 0;min-width:130px;appearance:none;-webkit-appearance:none;cursor:pointer;font-family:Georgia,'Times New Roman',serif;font-weight:700;font-size:18px;line-height:1.2;color:#1F3A54;background:#fff;border:1px solid #e3dccb;border-top:4px solid #C9A45C;border-radius:14px;padding:14px 12px;text-align:center;box-shadow:0 2px 8px rgba(31,58,84,.08);transition:transform .12s,box-shadow .12s}
#mff-shop .mff-tab:hover{transform:translateY(-1px);box-shadow:0 4px 12px rgba(31,58,84,.14)}
#mff-shop .mff-tab.on{background:#1F3A54;color:#fff;border-color:#1F3A54;border-top-color:#C9A45C;box-shadow:0 4px 12px rgba(31,58,84,.25)}
#mff-shop .mff-tab:focus-visible{outline:3px solid #C9A45C;outline-offset:2px}
#mff-shop .mff-shop-load{font:15px Arial;color:#1F3A54;padding:18px 4px}
@media(max-width:480px){#mff-shop .mff-tab{font-size:16px;padding:12px 8px;min-width:0}}
</style>
<div class="mff-tabs" id="mff-shop-tabs" role="tablist"></div>
<div id="mff-shop-body"><div class="mff-shop-load">Loading&hellip;</div></div>
<script>
(function(){
var BASE='__BASE__',TABS=__TABS__;
var bar=document.getElementById('mff-shop-tabs'),body=document.getElementById('mff-shop-body');
var cache={},cur=null,tracked=[],scripts=[];
function track(t){if(t.__mffTrk)return;t.__mffTrk=1;var o=t.addEventListener;t.addEventListener=function(a,f,c){tracked.push([t,a,f,c]);return o.call(t,a,f,c)}}
track(window);track(document);
function cleanup(){tracked.forEach(function(x){try{x[0].removeEventListener(x[1],x[2],x[3])}catch(e){}});tracked=[];scripts.forEach(function(s){if(s.parentNode)s.parentNode.removeChild(s)});scripts=[]}
function get(t){if(cache[t.k])return Promise.resolve(cache[t.k]);return fetch(BASE+'frag-'+t.k+'.html?v=1').then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(x){cache[t.k]=x;return x})}
function mark(k){[].forEach.call(bar.children,function(b){var on=b.getAttribute('data-k')===k;b.className='mff-tab'+(on?' on':'');b.setAttribute('aria-selected',on?'true':'false')})}
function show(k){
  cur=k;mark(k);var t=TABS.filter(function(x){return x.k===k})[0];
  body.innerHTML='<div class="mff-shop-load">Loading&hellip;</div>';
  get(t).then(function(h){
    if(cur!==k)return;cleanup();
    var c=document.createElement('div');c.innerHTML=h;
    var s=[].slice.call(c.querySelectorAll('script')),o=s.map(function(x){var n=document.createElement('script');n.text=x.text;x.parentNode.removeChild(x);return n});
    body.innerHTML='';body.appendChild(c);o.forEach(function(n){document.body.appendChild(n);scripts.push(n)});
  }).catch(function(){body.innerHTML='<div class="mff-shop-load">This list is unavailable right now. Please call (321) 951-0019 and we will help.</div>'});
}
TABS.forEach(function(t){var b=document.createElement('button');b.type='button';b.className='mff-tab';b.setAttribute('role','tab');b.setAttribute('data-k',t.k);b.textContent=t.label;b.addEventListener('click',function(){if(cur!==t.k)show(t.k)});bar.appendChild(b)});
function esc(n){return JSON.stringify(n).slice(1,-1)}
var H='';try{H=decodeURIComponent((window.top||parent).location.hash)}catch(e){}
var first=TABS[0].k;
function start(){
  if(H.slice(0,3)==='#t='){var k=H.slice(3);if(TABS.some(function(x){return x.k===k}))return show(k)}
  if(H.slice(0,3)==='#f='){
    var name=H.slice(3);
    return Promise.all(TABS.map(function(t){return get(t).then(function(x){return {k:t.k,x:x}}).catch(function(){return {k:t.k,x:''}})})).then(function(all){
      var hit=all.filter(function(a){return a.x.indexOf('"n":"'+esc(name)+'"')>-1})[0]||all.filter(function(a){return a.x.indexOf('"n":"'+esc(name))>-1})[0];
      show(hit?hit.k:first)})
  }
  show(first)
}
start();
})();
</script>
</div>
'''
for fname, slug, keys in PAGES:
    tabs = [{'k':k,'label':DEPTS[k][0]} for k in keys]
    s = SHELL.replace('__BASE__', BASE).replace('__TABS__', json.dumps(tabs))
    open(os.path.join(OUT, fname), 'w', encoding='utf-8').write(s)
    print('shell', fname, len(s), [t['k'] for t in tabs])
