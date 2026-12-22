"""Analizador común de automatización.
Uso: python3 analizador.py nombres.txt salida.json"""
import asyncio, json, sys
from playwright.async_api import async_playwright
JS = r"""async(names)=>{ const E=__mesa.E; const all = await (await fetch('cartas_mesa.json')).json();
  const key = n => n.toLowerCase(); const m = new Map(); for(const d of all){ m.set(key(d.name),d); const f = key(d.name).split(' // ')[0]; if(!m.has(f)) m.set(f,d); }
  const ok = p => p.steps.length>0 && !p.manual.length;
  const out = {missing:[], cards:[]};
  const isCost = c => /\{|Sacrifice|Discard|Pay|Tap|Untap|Exile|Remove|Return|Put|Reveal|Collect|Forage|[+−–-]\d|^0$|^[+−–-]X$/.test(c);
  for(const n of names){ const d = m.get(key(n)) || m.get(key(n).split(' // ')[0]); if(!d){ out.missing.push(n); continue; }
    const items = []; const halves = String(d.text||'').split(/\n\/\/\n/); const types = String(d.type||'').split(' // ');
    halves.forEach((htext,hi)=>{ const type = types[hi] || types[0]; const nm = (d.faces && d.faces[hi] && d.faces[hi].name) || d.name;
      const add = (kind,p,txt) => items.push({kind, steps:p.steps.length, manual:p.manual.length ? p.manual : (p.steps.length ? [] : ['(sin pasos) '+(txt||'').slice(0,120)]), half:hi});
      if(/instant|sorcery/i.test(type)){ const md = E.modesOf(htext); if(md) md.list.forEach((t,i)=>add('modo', E.planOf(htext,{name:nm,modes:[i]}), t)); else add('spell', E.planOf(htext,{name:nm}), htext); return; }
      const raw = htext.split('\n'); const lines = [];
      for(let i=0;i<raw.length;i++){ let L = raw[i].replace(/\([^)]*\)/g,'').trim().replace(/^[A-Z][\w'’ -]{2,40} — (?=(When|Whenever|At|\{|[A-Z]))/,''); if(!L || L==='//') continue;
        if(/^•/.test(L)) continue;
        if(/(?:^|[:,] )choose (one|two|three|one or more|any number|up to \w+) ?[—-]$/i.test(L)){ const bl = []; let j = i+1; while(j<raw.length && /^•/.test(raw[j].trim())){ bl.push(raw[j].trim()); j++; } lines.push({L, bullets:bl}); i = j-1; continue; }
        lines.push({L, bullets:null}); }
      for(const {L,bullets} of lines){
        if(/^(?:\{[^}]+\})+: Level \d+$/i.test(L)){ items.push({kind:'nivel', steps:1, manual:[], half:hi}); continue; }
        const trig = /^(When|Whenever|At)\b/.test(L);
        const mm = !trig && L.match(/^([^:"]+?):\s*(.+)$/);
        const isAct = mm && isCost(mm[1]) && !/^(Add\b|For each color among permanents you control, add)/.test(mm[2]);
        if(bullets){ const body = (isAct ? mm[2] : L) + '\n' + bullets.join('\n');
          if(trig){ add('trig', E.planOf(L,{name:nm,trig:true,ev:true}), L); bullets.forEach(b=>{ const t = b.replace(/^•\s*/,''); add('trig-modo', E.planOf(t,{name:nm,ev:true}), t); }); }
          else { const md = E.modesOf(body); if(md) md.list.forEach((t,i)=>add(isAct?'act-modo':'modo', E.planOf(body,{name:nm,modes:[i]}), t)); else add(isAct?'act':'modo', E.planOf(body,{name:nm}), body); }
          continue; }
        if(trig){ add('trig', E.planOf(L,{name:nm,trig:true,ev:true}), L); continue; }
        if(isAct){ add('act', E.planOf(mm[2],{name:nm}), mm[2]); continue; }
      }
    });
    out.cards.push({name:d.name, type:d.type, items});
  }
  return out; }"""
async def main(src, dst):
    names = [l.strip() for l in open(src) if l.strip()]
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); pg.set_default_timeout(0)
        await pg.goto('http://localhost:8765/'); await pg.wait_for_function('window.__mesa')
        r = await pg.evaluate(JS, names)
        json.dump(r, open(dst,'w'), ensure_ascii=False, indent=0)
        await b.close()
    t=f=0
    for c in r['cards']:
        for it in c['items']:
            t+=1; f+= it['steps']>0 and not it['manual']
    print(dst, t, f, round(100*f/max(t,1),1), 'faltan', len(r['missing']))
asyncio.run(main(sys.argv[1], sys.argv[2]))
