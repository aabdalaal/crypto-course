import sys,re
from playwright.sync_api import sync_playwright
src=open('/home/claude/test.py').read()
JS=re.search(r'JS=r"""(.*?)"""',src,re.S).group(1); BIDI=re.search(r'BIDI=r"""(.*?)"""',src,re.S).group(1)
URL='file:///home/claude/crypto-course/index.html'
NAVOK="""sid=>{const s=document.querySelector('.scn[data-scene='+sid+']');const nv=s.querySelector('.scn-nav').getBoundingClientRect();const lb=document.querySelector('.lesson-bottom').getBoundingClientRect();
 const hd=document.querySelector('.screen.active .lesson-header').getBoundingClientRect();const f=s.querySelector('.scn-fig').getBoundingClientRect(),h=s.querySelector('.scn-ph').getBoundingClientRect();
 return {navClear: nv.bottom<=lb.top+18, inView: h.top>=hd.bottom-2 && f.bottom<=nv.top+2, nb:Math.round(nv.bottom), lt:Math.round(lb.top)}}"""
shots=sys.argv[1:]
with sync_playwright() as p:
  br=p.chromium.launch()
  for lang in ['ar','en']:
   for w in [820,390,360]:
    for rm in ['no-preference','reduce']:
      ctx=br.new_context(viewport={'width':w,'height':800},reduced_motion=rm); pg=ctx.new_page(); errs=[]
      pg.on('pageerror',lambda e: errs.append('PAGEERR '+str(e)[:200]))
      pg.goto(URL); pg.wait_for_timeout(800)
      pg.evaluate("()=>{try{continueAsGuest()}catch(e){}}"); pg.wait_for_timeout(500)
      pg.evaluate("l=>{try{setLanguage(l)}catch(e){}}",lang); pg.wait_for_timeout(200)
      pg.evaluate("()=>{document.querySelectorAll('.sheet.show,.show').forEach(x=>{});openModule(7)}"); pg.wait_for_timeout(800)
      n_sc=pg.evaluate("()=>[...document.querySelectorAll('#lesson-body .scn')].map(e=>e.dataset.scene+':'+(!!e.__scn)+':'+e.getAttribute('lang'))")
      probs=[]
      for sid in ['dh_u5','dh_mitm']:
        sc=pg.locator(f'#lesson-body .scn[data-scene={sid}]')
        if not sc.count(): probs.append('missing '+sid); continue
        sc.scroll_into_view_if_needed()
        n=int(sc.locator('.scn-ct').inner_text().split('/')[1])
        for k in range(n):
          pg.evaluate("()=>document.querySelectorAll('.scn svg').forEach(v=>{try{v.pauseAnimations();v.setCurrentTime(30)}catch(e){}})"); pg.wait_for_timeout(350)
          probs+=[f'{sid} s{k+1}: '+x for x in pg.evaluate(JS) if sid in x]
          if lang=='ar': probs+=[f'{sid} s{k+1} bidi: '+x for x in pg.evaluate(BIDI)]
          if k<n-1:
            sc.locator('.scn-next').click(); pg.wait_for_timeout(900)
            r=pg.evaluate(NAVOK,sid)
            if not r['inView']: probs.append(f'{sid} s{k+2} not in view')
            if not r['navClear']: probs.append(f'{sid} nav hidden {r}')
          if shots and f'{lang} {w} {rm}'==shots[0] and k in (2,) : sc.screenshot(path=f'/home/claude/app_{sid}_{k+1}.png')
      hs=pg.evaluate("()=>document.getElementById('screen-container').scrollWidth>document.getElementById('screen-container').clientWidth+1")
      if hs: probs.append('h-scroll')
      key=f'{lang} {w} {rm}'; res=sorted(set(probs))+errs
      print(key,n_sc,'OK' if not res else res[:10],flush=True)
      ctx.close()
  br.close()
