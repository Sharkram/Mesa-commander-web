# Añade a cartas_mesa.json las dos mitades de las cartas partidas y aventura (coste, tipo, texto) desde Scryfall.
import json, urllib.request
UA = {'User-Agent':'MesaCommander/1.0', 'Accept':'application/json'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=300).read()
lst = json.loads(get('https://api.scryfall.com/bulk-data'))
print({k:lst[k] for k in lst if k!='data'})
items = lst.get('data', [])
meta = next((x for x in items if x.get('type')=='oracle_cards'), None) or next((x for x in items if x.get('type')=='default_cards'), None)
print('bulk:', meta)
uri = meta.get('download_uri') or meta.get('uri_download') or next((v for k,v in meta.items() if isinstance(v,str) and v.startswith('https://') and ('.json' in v)), None)
if not uri or 'api.scryfall.com/bulk-data/' in uri:
    det = json.loads(get(meta['uri'])) if meta.get('uri') else {}
    print('detalle:', det)
    uri = det.get('download_uri') or next((v for k,v in det.items() if isinstance(v,str) and v.endswith('.json')), None)
raw = get(uri)
if raw[:2] == b'\x1f\x8b':
    import gzip; raw = gzip.decompress(raw)
cards = json.loads(raw)
seen = set(); cards = [c for c in cards if not (c['name'] in seen or seen.add(c['name']))]
LAY = {'split','adventure','flip','prepare'}
faces = {}
for c in cards:
    if c.get('layout') in LAY and c.get('card_faces'):
        faces[c['name']] = [{'name':f.get('name',''), 'cost':f.get('mana_cost',''), 'type':f.get('type_line',''), 'text':f.get('oracle_text',''), 'pow':f.get('power',''), 'tou':f.get('toughness','')} for f in c['card_faces']]
db = json.load(open('cartas_mesa.json', encoding='utf-8'))
n = 0
for d in db:
    f = faces.get(d['name'])
    if f and d.get('faces') != f: d['faces'] = f; n += 1
json.dump(db, open('cartas_mesa.json','w',encoding='utf-8'), ensure_ascii=False, separators=(',',':'))
print('cartas con mitades:', n)
