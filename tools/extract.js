const fs=require('fs');const f=process.argv[2];const t=fs.readFileSync(f,'utf8');const out={};
for(const k of ['PRODUCTS','TAXN','IMAGES','BRAND_LOGOS','BRAND_BG','SALE_ITEMS','TYPE_ICONS']){
 const m=t.match(new RegExp('^var '+k+' = (.*);$','m'));
 if(m){ try{ out[k]=(new Function('return '+m[1]))(); }catch(e){ out[k+'_err']=String(e);} }
}
const m=t.match(/^var DEPT = "([^"]*)"/m); out.DEPT=m&&m[1];
console.log(JSON.stringify(out));
