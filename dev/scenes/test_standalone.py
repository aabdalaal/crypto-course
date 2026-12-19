import sys,json
from playwright.sync_api import sync_playwright
page_url='file://'+sys.argv[1]
JS=r"""() => {
 const out=[]; const R=(e)=>e.getBoundingClientRect();
 document.querySelectorAll('.scn').forEach(sc=>{
  const id=sc.dataset.scene;
  // overflow
  sc.querySelectorAll('.ac, .ac td, .ac th').forEach(e=>{ if(e.scrollWidth>e.clientWidth+1) out.push(id+' overflow '+e.className+' '+e.textContent.slice(0,30)); });
  // pills/tags overlap among visible
  const vis=[...sc.querySelectorAll('svg .fx.on > g > rect, svg .tag > path')].filter(e=>getComputedStyle(e.closest('.tag,.fx')).opacity!=='0'&&!e.closest('.gone'));
  const bx=vis.map(e=>[R(e),e.closest('[id]').id]);
  for(let i=0;i<bx.length;i++)for(let j=i+1;j<bx.length;j++){const a=bx[i][0],b=bx[j][0];
    if(a.width&&b.width&&a.left<b.right-1&&b.left<a.right-1&&a.top<b.bottom-1&&b.top<a.bottom-1) out.push(id+' overlap '+bx[i][1]+' x '+bx[j][1]);}
  // text fits frame
  sc.querySelectorAll('svg .fx.on text, svg .tag text').forEach(t=>{const fr=t.parentNode.querySelector('rect,path'); if(!fr)return; const a=R(t),b=R(fr); if(a.width&&(a.left<b.left-.5||a.right>b.right+.5)) out.push(id+' text-out '+t.textContent);});
 });
 if(document.documentElement.scrollWidth>innerWidth+1) out.push('page h-scroll');
 return out;}"""
BIDI=r"""() => { const out=[]; const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT); let n;
 while(n=w.nextNode()){ const s=n.data; let i=s.indexOf('\u2066'); while(i>=0){ const j=s.indexOf('\u2069',i); if(j<0)break; const seg=s.slice(i+1,j);
   if(seg.length>2 && n.parentElement.offsetParent){ const r=document.createRange(); r.setStart(n,i+1); r.setEnd(n,i+2); const r2=document.createRange(); r2.setStart(n,j-1); r2.setEnd(n,j);
     const a=r.getBoundingClientRect(), b=r2.getBoundingClientRect(); if(Math.abs(a.top-b.top)<4 && a.left>b.left+1) out.push(seg);} i=s.indexOf('\u2066',j);} }
 return out;}"""
res={}
with sync_playwright() as p:
  br=p.chromium.launch()
  for lang in ['ar','en']:
   for w in [820,390,360]:
    for rm in ['no-preference','reduce']:
      ctx=br.new_context(viewport={'width':w,'height':800},reduced_motion=rm); pg=ctx.new_page(); errs=[]
      pg.on('pageerror',lambda e: errs.append(str(e))); pg.on('console',lambda m: m.type=='error' and errs.append(m.text))
      pg.goto(page_url+('#en' if lang=='en' else '')); pg.wait_for_timeout(300)
      probs=[]
      for si,sid in enumerate(['dh_u5','dh_mitm']):
        sc=pg.locator(f'.scn[data-scene={sid}]'); n=int(sc.locator('.scn-ct').inner_text().split('/')[1])
        for k in range(n):
          pg.evaluate("s=>{document.querySelectorAll('.scn svg').forEach(v=>{try{v.pauseAnimations();v.setCurrentTime(30)}catch(e){}})}",None)
          pg.wait_for_timeout(450)
          probs+= [f'{sid} s{k+1}: '+x for x in pg.evaluate(JS) if sid in x or 'page' in x]
          if lang=='ar': probs+=[f'{sid} s{k+1} bidi: '+x for x in pg.evaluate(BIDI)]
          if k<n-1:
            sc.locator('.scn-next').click(); pg.wait_for_timeout(100)
            # view check
            ok=pg.evaluate(f"()=>{{const s=document.querySelector('.scn[data-scene={sid}]');const h=s.querySelector('.scn-ph').getBoundingClientRect(),f=s.querySelector('.scn-fig').getBoundingClientRect(),nv=s.querySelector('.scn-nav').getBoundingClientRect();return h.top>=-2&&f.bottom<=nv.top+2}}")
            if not ok: pg.wait_for_timeout(800); ok=pg.evaluate(f"()=>{{const s=document.querySelector('.scn[data-scene={sid}]');const f=s.querySelector('.scn-fig').getBoundingClientRect(),nv=s.querySelector('.scn-nav').getBoundingClientRect();return f.top>=-2&&f.bottom<=nv.top+2}}")
            if not ok: probs.append(f'{sid} s{k+2}: figure not in view')
      key=f'{lang} {w} {rm}'; res[key]=sorted(set(probs))+errs
      print(key, 'OK' if not res[key] else res[key][:12], flush=True)
      ctx.close()
  br.close()
