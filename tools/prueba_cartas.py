"""Prueba automática: juega cada carta de una lista en partidas de prueba.
Uso: python3 smoke.py nombres.txt salida.json"""
import asyncio, json, sys
from playwright.async_api import async_playwright
BASICS = {'Plains','Island','Swamp','Mountain','Forest','Wastes'}
names = [l.strip() for l in open(sys.argv[1]) if l.strip() and l.strip() not in BASICS]
OUT = sys.argv[2]
BATCH = 80
JS = r"""(NAMES)=>{ const E = __mesa.E, Net = __mesa.Net; const S = () => Net.st; const res = [];
  const send = (s,a) => { Net.seat = s; try{ return Net.send(a); }catch(e){ return 'EXC '+e.message; } };
  const st0 = S(); const A = st0.order[0], B = st0.order[1];
  const fid = (n) => { const st = S(); for(const z of ['lib','hand','gy','ex']) { const id = st.P[A][z].find(i=>{ const f = E.face(st,st.C[i]); return f.name===n || st.defs[st.C[i].d].name===n; }); if(id) return id; } const c = Object.values(st.C).find(c=>c.own===A && (st.defs[c.d].name===n || E.face(st,c).name===n) && c.zone!=='bf' && c.zone!=='stack'); return c && c.id; };
  const firstT = (st,s,n) => { try{ const L = E.legalTargets(st,s,n)||[]; const opp = L.find(r=>(r.p!=null && r.p!==s) || (r.c && st.C[r.c] && st.C[r.c].ctl!==s)); return opp || L[0]; }catch(e){ return null; } };
  const answer = (log) => { const st = S(); const p = st.pend[0]; if(!p) return false; const s = p.s; let r;
    if(p.k==='tg'){ const tg = (p.needs||[]).map(n=>firstT(st,s,n)).filter(Boolean); r = send(s,{k:'choose',pid:p.id,tg}); }
    else if(p.k==='pick'){ let c = []; try{ c = E.pickCands(st,s,p)||[]; }catch(e){ log.push('pickCands EXC '+e.message); } const n = p.up ? Math.min(1,p.n,c.length) : Math.min(p.n||0,c.length); r = send(s,{k:'choose',pid:p.id,ids:c.slice(0,n)}); }
    else if(p.k==='yesno') r = send(s,{k:'choose',pid:p.id,v:'yes'});
    else if(p.k==='maypay') r = send(s,{k:'choose',pid:p.id,v:'pay'});
    else if(p.k==='asknum') r = send(s,{k:'choose',pid:p.id,v:p.min||0});
    else if(p.k==='asktype') r = send(s,{k:'choose',pid:p.id,v:(p.opts&&p.opts[0])||'Human'});
    else if(p.k==='pickcol' || p.k==='askcolor') r = send(s,{k:'choose',pid:p.id,v:'R'});
    else if(p.k==='trigmodes') r = send(s,{k:'choose',pid:p.id,v:p.generic ? Array.from({length:Math.min(p.n||1,(p.modes||[]).length||1)},(_,i)=>i) : [0]});
    else if(p.k==='scry') r = send(s,{k:'choose',pid:p.id,top:st.P[s].lib.slice(0,p.n),bot:[],gy:[]});
    else if(p.k==='castfree') r = send(s,{k:'choose',pid:p.id,v:'no'});
    else if(p.k==='divide'){ const k = (p.refs||[]).length || 1; const mn = p.min!=null ? p.min : 1; const v = Array(k).fill(mn); v[0] += Math.max(0,(p.n||0) - mn*k); if(p.upTo) v.fill(mn); r = send(s,{k:'choose',pid:p.id,v}); }
    else if(p.k==='cz' || p.k==='unless') r = send(s,{k:'choose',pid:p.id,v:'no'});
    else if(p.k==='mull') r = send(s,{k:'keep'});
    else if(p.k==='legend') r = send(s,{k:'choose',pid:p.id,v:p.ids[p.ids.length-1]});
    else { log.push('pend desconocido '+p.k); st.pend.shift(); return true; }
    if(r===false || typeof r==='string'){ let why = r; try{ why = JSON.stringify(E.tryApply(S(),{k:'choose',pid:p.id,s,id:'zz',t:Date.now()})).slice(0,120); }catch(e){} log.push(`respuesta ${p.k} rechazada: ${why}`); const i0 = S().pend.indexOf(p); if(i0>=0) S().pend.splice(i0,1); }
    return true; };
  const settle = (log) => { for(let i=0;i<80;i++){ const st = S(); if(st.winner!=null) { log.push('fin de partida'); return; } if(st.pend.length){ answer(log); continue; } if(!st.stack.length) return; const r = send(st.prio,{k:'pass'}); if(typeof r==='string'){ log.push('pass: '+r); return; } } log.push('BUCLE: no termina de resolver'); };
  const reset = () => { const st = S(); for(const p of st.order){ while(st.P[p].lib.length<15 && st.P[p].gy.length){ const g = st.P[p].gy.pop(); st.C[g].zone='lib'; st.P[p].lib.push(g); } st.P[p].life = 999; st.P[p].lost = false; st.P[p].poison = 0; } st.winner = null; st.pend = []; st.stack = []; st.prio = A; st.passed = []; st.active = A; };
  // tablero de prueba: criaturas y permanentes rivales
  for(const n of NAMES.slice(0,0)){}
  for(const n of NAMES){ reset(); const log = []; const rec = {n, log, manual:[], err:[]};
    const id = fid(n); if(!id){ rec.err.push('no está en el mazo'); res.push(rec); continue; }
    const st = S(); const c = st.C[id]; const f = E.face(st,c); const lr0 = st.lastRes;
    const errBefore = (window.__errs||[]).length;
    try{
      if(E.isT(f,'land')){ send(A,{k:'m',op:'move',card:id,to:'bf'}); }
      else { send(A,{k:'m',op:'move',card:id,to:'hand'}); const md = E.modesOf(f.text||'');
        let tg = []; try{ const nd = E.needsOf(f.text||'',{name:f.name, modes: md ? [0] : undefined}); tg = nd.map(x=>firstT(S(),A,x)).filter(Boolean); }catch(e){ log.push('needsOf EXC '+e.message); }
        if(E.isT(f,'aura')){ const em = String(f.text||'').match(/^Enchant ([^\n(]+)/i); const q = em ? em[1].trim().toLowerCase().replace(/ you control$/,'') : 'creature'; const L = S().bf.filter(i=>{ try{ return E.qual(S(),S().C[i],q.replace(/^(creature or planeswalker|permanent)$/,m=>m==='permanent'?'':m)); }catch(e){ return false; } }); if(L.length) window.__tgt = L[0]; }
        S().prio = A; S().passed = [];
        const tgt = window.__tgt; window.__tgt = null; const r = send(A,{k:'cast',card:id,pay:'free',tg,tgt,x:2,modes: md ? [0] : undefined});
        if(typeof r==='string') log.push('lanzar: '+r); else if(r===false || S().C[id].zone==='hand'){ let why = ''; try{ why = JSON.stringify(E.tryApply(S(),{k:'cast',card:id,pay:'free',tg,x:2,modes: md ? [0] : undefined,s:A,id:'zz',t:Date.now()})).slice(0,150); }catch(e){ why = 'EXC '+e.message; } log.push('no se lanza: '+why); }
      }
      settle(log);
      const lr = S().lastRes; if(lr && lr!==lr0 && lr.manual && lr.manual.length) rec.manual.push(...lr.manual); rec.zone = S().C[id].zone; rec.did = lr && lr!==lr0 ? (lr.done||[]).length : -1;
      // habilidades activadas del permanente
      const C = S().C[id];
      if(C && C.zone==='bf'){ let abs = []; try{ abs = E.abilities(S(),C)||[]; }catch(e){ log.push('abilities EXC '+e.message); }
        abs.forEach((ab,j)=>{ if(ab.mana) return; reset(); const C2 = S().C[id]; if(!C2 || C2.zone!=='bf') return; C2.tap = false; C2.sick = false; C2.etT = -5; const lr1 = S().lastRes;
          let tg = []; try{ const nd = E.needsOf(ab.text||ab.eff||'',{name:f.name}); tg = nd.map(x=>firstT(S(),A,x)).filter(Boolean); }catch(e){}
          const r = send(A,{k:'act',card:id,j:ab.j!=null?ab.j:j,pay:'free',tg,x:1,modes:[0],costIds:[]}); if(typeof r==='string'){ if(!/coste|sacrific|descart|contador|no puedes|solo|lealtad|ya|girad|sorcery|velocidad/i.test(r)) log.push(`hab ${j}: ${r}`); return; }
          settle(log); const lr2 = S().lastRes; if(lr2 && lr2!==lr1 && lr2.manual && lr2.manual.length) rec.manual.push(...lr2.manual); });
        const C3 = S().C[id]; if(C3 && C3.zone==='bf') send(A,{k:'m',op:'move',card:id,to:'ex'}); }
    }catch(e){ rec.err.push('EXC '+e.message+' '+(e.stack||'').split('\n')[1]); }
    const e2 = (window.__errs||[]).slice(errBefore); if(e2.length) rec.err.push(...e2);
    res.push(rec);
  }
  return res; }"""
async def run_batch(pg, batch):
    CARDS = batch
    pad = 99 - len(CARDS)
    lands = [(pad//5 + (1 if i < pad%5 else 0), b) for i,b in enumerate(['Plains','Island','Swamp','Mountain','Forest'])]
    LIST = "Commander\n1 Ramos, Dragon Engine\n\nDeck\n" + "\n".join("1 "+c for c in CARDS) + "\n" + "\n".join(f"{n} {b}" for n,b in lands if n)
    await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_function('window.__mesa')
    await pg.evaluate("window.__errs=[]; window.addEventListener('error',e=>window.__errs.push('JS '+e.message));")
    await pg.click('[data-go="decks"]'); await pg.wait_for_function("document.body.innerText.includes('32.643')",timeout=60000)
    await pg.click('#newDeck'); await pg.fill('#imp', LIST); await pg.click('#impBtn'); await pg.wait_for_timeout(800)
    await pg.click('.wrap [data-go="decks"]'); await pg.click('[data-go="home"]'); await pg.click('#soloBtn'); await pg.wait_for_selector('#ld1')
    for sel in ['#ld0','#ld1']:
        v = await pg.evaluate(f"[...document.querySelector('{sel}').options].find(o=>/Mazo nuevo/.test(o.textContent))?.value")
        if v: await pg.select_option(sel, v)
    await pg.click('[data-a="go"]'); await pg.wait_for_selector('.game'); await pg.wait_for_timeout(300)
    for i in range(2): await pg.click('[data-g="keep"]'); await pg.wait_for_timeout(200)
    # rival con criaturas y artefactos para tener objetivos
    await pg.evaluate("""()=>{ const E=__mesa.E, Net=__mesa.Net, st=Net.st; const B=st.order[1]; for(const p of st.order){ let n=0; for(const id of [...st.P[p].lib]){ if(n>=4) break; const f=E.face(st,st.C[id]); if(E.isT(f,'land')){ Net.seat=p; Net.send({k:'m',op:'move',card:id,to:'bf'}); n++; } } } let k=0; for(const id of [...st.P[B].lib]){ const f=E.face(st,st.C[id]); if(k<4 && !E.isT(f,'land') && (E.isT(f,'creature')||E.isT(f,'artifact')||E.isT(f,'enchantment'))){ Net.seat=B; Net.send({k:'m',op:'move',card:id,to:'bf'}); k++; } } let g=0; for(const id of [...st.P[st.order[0]].lib]){ if(g<0) break; } }""")
    return await pg.evaluate(JS, CARDS)
async def main():
    out = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for i in range(0, len(names), BATCH):
            pg = await b.new_page(viewport={'width':1200,'height':900}); pg.set_default_timeout(0)
            errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            try:
                r = await asyncio.wait_for(run_batch(pg, names[i:i+BATCH]), timeout=900)
            except Exception as e:
                r = [{'n':n,'log':[],'manual':[],'err':['LOTE FALLÓ: '+str(e)[:200]]} for n in names[i:i+BATCH]]
            if errs: r.append({'n':'(errores de página)','log':[],'manual':[],'err':errs[:20]})
            out += r; await pg.close()
            print(f'lote {i//BATCH+1}: {len(r)} cartas, con problemas {sum(1 for x in r if x["err"] or x["log"] or x["manual"])}', flush=True)
        await b.close()
    json.dump(out, open(OUT,'w'), ensure_ascii=False, indent=0)
asyncio.run(main())
