import re, sys, os, json, subprocess
REPO = sys.argv[1]; OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
F = {'hay':'widget-hay-forage.html','shavings':'widget-bedding.html','horse':'widget-horse-feed.html','livestock':'widget-livestock.html',
     'poultry':'widget-poultry.html','dog':'widget-dog-food.html','cat':'widget-cat-food.html','birds':'widget-birds.html','small':'widget-small-animals-fish.html'}
NAME = {'hay':'Hay Bales','shavings':'Shavings & Bedding','horse':'Horse Feed','livestock':'Livestock','poultry':'Poultry','dog':'Dog Food','cat':'Cat Food','birds':'Birds','small':'Small Animals & Fish'}
OLD = {'hay':'/hay-bales','shavings':'/shavings','horse':'/horse-feed','livestock':'/livestock','poultry':'/poultry','dog':'/dog-food','cat':'/cat-food','birds':'/birds','small':'/small-animals-%26-fish'}
# page file, slug, title, base dept (its look/behaviour is the base), sections in order
PAGES = [
 ('widget-shop-hay-shavings.html','/hay-and-shavings','Hay & Shavings','shavings',['hay','shavings']),
 ('widget-shop-horse-livestock-poultry.html','/horse-livestock-poultry','Horse, Livestock & Poultry','poultry',['horse','livestock','poultry']),
 ('widget-shop-dog-cat.html','/dog-and-cat','Dog & Cat Food','dog',['dog','cat']),
 ('widget-shop-birds-small.html','/birds-fish-small-animals','Birds, Fish & Small Animals','birds',['birds','small']),
]
SLUG = {}
for _, slug, _, _, keys in PAGES:
    for k in keys: SLUG[k] = slug
def ex(k):
    return json.loads(subprocess.check_output(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'extract.js'), os.path.join(REPO, F[k])]))
def sub1(t, pat, repl, flags=0, count=1):
    n = len(re.findall(pat, t, flags))
    assert n == count, (pat, n)
    return re.sub(pat, lambda m: repl, t, flags=flags)
def rep(t, a, b, count=1):
    assert t.count(a) == count, (a[:60], t.count(a))
    return t.replace(a, b)
CSS = r'''
<style id="mff-merge-css">
#mff-search-widget .mff-sech{grid-column:1/-1;font:700 19px Georgia,'Times New Roman',serif;color:#1F3A54;margin:14px 0 0;padding:0 0 5px 2px;border-bottom:2px solid #C9A45C;scroll-margin-top:12px}
#mff-search-widget .mff-sech:first-child{margin-top:2px}
#mff-search-widget .mff-brand[data-l="All"]{grid-column:1/-1;min-height:0;flex-direction:row;align-items:center;justify-content:center;gap:14px;padding:4px 10px}
#mff-search-widget .mff-brand[data-l="All"] .mff-brand-logo{height:auto;min-height:0;flex:0 0 auto;padding:10px 0}
#mff-search-widget .mff-brand[data-l="All"] .mff-brand-name{flex:0 0 auto;padding:0}
#mff-search-widget .mff-brand[data-l="All"].mff-active:after{top:50%;margin-top:-11px}
</style>
'''
for fname, slug, title, base, keys in PAGES:
    t = open(os.path.join(REPO, F[base]), encoding='utf-8').read()
    D = {k: ex(k) for k in keys}
    # ---- merged data
    prods = []
    for si, k in enumerate(keys):
        for p in D[k]['PRODUCTS']:
            q = dict(p); q['s'] = si; prods.append(q)
    seen = {}
    for p in prods:
        if p['n'] in seen: assert seen[p['n']] == p['p'], ('same name, different price', p['n'])
        seen[p['n']] = p['p']
    def union(var):
        u = {}
        for k in keys: u.update(D[k].get(var) or {})
        return u
    t = sub1(t, r'^var PRODUCTS = .*;$', 'var PRODUCTS = ' + json.dumps(prods, ensure_ascii=False) + ';', re.M)
    for var in ('IMAGES', 'BRAND_LOGOS', 'BRAND_BG', 'SALE_ITEMS'):
        if not re.search(r'^var ' + var + r' = ', t, re.M):
            assert not union(var), ('base lacks', var)
            continue
        t = sub1(t, r'^var ' + var + r' = .*;$', 'var ' + var + ' = ' + json.dumps(union(var), ensure_ascii=False) + ';', re.M)
    # ---- hero / labels
    t = rep(t, '<div class="mff-hero-title">Find the Right %s</div>' % D[base]['DEPT'].replace('&', '&amp;') if False else '', '', 0) if False else t
    t = sub1(t, r'<div class="mff-hero-title">Find the Right [^<]*</div>', '<div class="mff-hero-title">Find the Right ' + title.replace('&', '&amp;') + '</div>')
    t = sub1(t, r'<div class="mff-hero-sub">[^<]*</div>', '<div class="mff-hero-sub">Search by name, or pick a category below</div>')
    t = sub1(t, r'placeholder="Search [^"]*products\.\.\."', 'placeholder="Search ' + title.replace('&', '&amp;') + ' products..."')
    t = sub1(t, r'<div class="mff-brand-label">[^<]*</div>', '<div class="mff-brand-label">Browse by category</div>')
    t = sub1(t, r'</style>\s*(?=\n\s*<!--mff-so-->)', '</style>' + CSS)
    # ---- sections, tiles
    t = rep(t, "var brands = Array.from(new Set(PRODUCTS.map(function(p) { return p.b || 'Other'; }))).sort();",
        "var SECN = " + json.dumps([NAME[k] for k in keys]) + ", SECK = " + json.dumps(keys) + ";\n"
        "var brandsBy = SECN.map(function(_, si) { return Array.from(new Set(PRODUCTS.filter(function(p) { return p.s === si; }).map(function(p) { return p.b || 'Other'; }))).sort(); });\n"
        "function mffIn(p) { if (activeBrand === 'All') return true; var a = activeBrand.split('|'); return String(p.s) === a[0] && (a[1] === '*' || (p.b || 'Other') === a.slice(1).join('|')); }\n"
        "function mffAbLabel() { var a = activeBrand.split('|'), si = +a[0]; return a[1] === '*' ? 'All ' + SECN[si] : SECN[si] + ' \\u00b7 ' + a.slice(1).join('|'); }")
    t = rep(t, "PRODUCTS.forEach(function(p) { var k = p.b || 'Other'; brandCounts[k] = (brandCounts[k] || 0) + 1; });",
        "PRODUCTS.forEach(function(p) { var k = p.s + '|' + (p.b || 'Other'), k2 = p.s + '|*'; brandCounts[k] = (brandCounts[k] || 0) + 1; brandCounts[k2] = (brandCounts[k2] || 0) + 1; });")
    t = rep(t, 'function makeChip(label) {\nvar isAll = (label === \'All\');',
        "function makeChip(label, si) {\nvar isAll = (label === 'All'), key = isAll ? 'All' : si + '|' + label, dl = label === '*' ? 'All ' + SECN[si] : label;")
    t = rep(t, "var count = isAll ? PRODUCTS.length : (brandCounts[label] || 0);", "var count = isAll ? PRODUCTS.length : (brandCounts[key] || 0);")
    t = rep(t, "chip.className = 'mff-brand' + (label === activeBrand ? ' mff-active' : ''); chip.setAttribute('data-l', label);",
        "chip.className = 'mff-brand' + (key === activeBrand ? ' mff-active' : ''); chip.setAttribute('data-l', key);")
    t = rep(t, "activeBrand = (activeBrand === label && label !== 'All') ? 'All' : label; allOpen = (label === 'All');",
        "activeBrand = (activeBrand === key && !isAll) ? 'All' : key; allOpen = isAll;")
    # label text / logos (poultry has icons, others words)
    t = sub1(t, r"if \(isAll\) \{\nlogoHtml = [^\n]*;\n\}", "if (isAll) {\nlogoHtml = '<span class=\\\"mff-brand-word\\\">Show All</span>';\n}")
    t = t.replace("(TYPE_ICONS[label] || isAll ? ' style=\"background:linear-gradient(#FFF9EA,#F1E6C8);padding:4px 6px;\"' : '')", "(TYPE_ICONS[label] ? ' style=\"background:linear-gradient(#FFF9EA,#F1E6C8);padding:4px 6px;\"' : '')")
    t = rep(t, "logoHtml = '<span class=\"mff-brand-word\">' + escapeHtml(label) + '</span>';", "logoHtml = '<span class=\"mff-brand-word\">' + escapeHtml(dl) + '</span>';")
    t = rep(t, "brands.forEach(function(b) { filtersEl.appendChild(makeChip(b)); });",
        "brandsBy.forEach(function(bl, si) { var h = document.createElement('div'); h.className = 'mff-sech'; h.setAttribute('data-k', SECK[si]); h.textContent = SECN[si]; filtersEl.appendChild(h); filtersEl.appendChild(makeChip('*', si)); bl.forEach(function(b) { filtersEl.appendChild(makeChip(b, si)); }); });")
    t = sub1(t, r"(var shown = isAll \? '[^']*' : )label;", r'\g<1>dl;'.replace(r'\g<1>dl;', 'X')) if False else t
    t = re.sub(r"(var shown = isAll \? '[^']*' : )label;", lambda m: m.group(1) + 'dl;', t)
    t = t.replace("'</div><div class=\"mff-brand-name\">' + escapeHtml(shown) +", "'</div><div class=\"mff-brand-name\">' + (logoHtml.indexOf('mff-brand-word') > -1 ? '' : escapeHtml(shown)) +")
    # ---- filtering / titles
    t = rep(t, "if (activeBrand !== 'All' && (p.b || 'Other') !== activeBrand) return false;", "if (!mffIn(p)) return false;")
    t = rep(t, ": escapeHtml(activeBrand);", ": escapeHtml(mffAbLabel());")
    t = rep(t, 'm.sort(function(a, b) { return parseFloat(a.p) - parseFloat(b.p); });', 'm = m.filter(function(p, i) { return m.findIndex(function(x) { return x.n === p.n; }) === i; });\nm.sort(function(a, b) { return parseFloat(a.p) - parseFloat(b.p); });')
    # ---- where the open results panel sits (row end, now that headings break rows)
    old = re.search(r"var tiles = filtersEl\.querySelectorAll\('\.mff-brand'\), idx = 0;.*?if \(popEl\.parentNode !== filtersEl \|\| popEl\.previousElementSibling !== tiles\[end\]\) filtersEl\.insertBefore\(popEl, tiles\[end\]\.nextSibling\);", t, re.S)
    assert old
    t = t.replace(old.group(0), "var at = filtersEl.querySelector('.mff-brand.mff-active') || filtersEl.querySelector('.mff-brand'), end = at, nx = at.nextElementSibling;\nwhile (nx && nx.classList.contains('mff-brand') && nx.offsetTop === at.offsetTop) { end = nx; nx = nx.nextElementSibling; }\nif (popEl.parentNode !== filtersEl || popEl.previousElementSibling !== end) filtersEl.insertBefore(popEl, end.nextSibling);")
    # ---- other-department index: drop the departments that are on this page, re-point links
    t = rep(t, "}); }); }); });\nfunction mffB(n)", "}); }); }); });\nOT = OT.filter(function(o) { return " + json.dumps([NAME[k] for k in keys]) + ".indexOf(o.d) < 0; });\nfunction mffB(n)")
    t = rep(t, 'var DEPT = "%s", OT = [];' % D[base]['DEPT'], 'var DEPT = "%s", OT = [];' % title.replace('&', '&')) 
    for dk, old_slug in OLD.items():
        for q in ('"', "'"):
            t = t.replace(q + old_slug + q, q + SLUG[dk] + q)
    # ---- deep links  #f=<product>  and  #t=<section>
    t = rep(t, "if(X){H=X.n;activeBrand=X.b;markChips()}", "if(X){H=X.n;activeBrand=X.s+'|'+(X.b||'Other');markChips()}")
    t = rep(t, "try{var H=decodeURIComponent(parent.location.hash);",
        "try{var H0=decodeURIComponent(parent.location.hash);if(H0.slice(0,3)=='#t='&&SECK.indexOf(H0.slice(3))>-1){setTimeout(function(){var e=filtersEl.querySelector('.mff-sech[data-k=\"'+H0.slice(3)+'\"]');try{var f=window.frameElement;if(f&&e){parent.scrollTo({top:f.getBoundingClientRect().top+(parent.pageYOffset||0)+e.getBoundingClientRect().top-12,behavior:'smooth'});return}}catch(x){}if(e)e.scrollIntoView({behavior:'smooth'})},900)}}catch(e){}\ntry{var H=decodeURIComponent(parent.location.hash);")
    # header comment
    t = re.sub(r'<!-- Malabar Feed and Farm — [^\n]*-->', '<!-- Malabar Feed and Farm — %s (one search, several departments; built by tools/build_shop.py) -->' % title, t, count=1)
    t = re.sub(r'<!-- Paste this entire block[^\n]*-->', '<!-- Paste this entire block into a GoDaddy HTML/Custom Code section on the "%s" page -->' % title, t, count=1)
    open(os.path.join(OUT, fname), 'w', encoding='utf-8').write(t)
    print(fname, len(t), [len(D[k]['PRODUCTS']) for k in keys])
