# Añade a cartas_mesa.json el id de Scryfall (para las imágenes) y las dos mitades de las cartas partidas y aventura (coste, tipo, texto) desde Scryfall.
import json, gzip, urllib.request
UA = {'User-Agent':'MesaCommander/1.0', 'Accept':'*/*'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=600).read()
items = json.loads(get('https://api.scryfall.com/bulk-data')).get('data', [])
meta = next(x for x in items if x.get('type')=='oracle_cards')
uri = meta.get('download_uri') or meta.get('jsonl_download_uri')
raw = get(uri)
if raw[:2] == b'\x1f\x8b': raw = gzip.decompress(raw)
txt = raw.decode('utf-8').strip()
cards = json.loads(txt) if txt.startswith('[') else [json.loads(l) for l in txt.splitlines() if l.strip()]
print('cartas scryfall:', len(cards))
LAY = {'split','adventure','flip','prepare'}
faces = {}
sid = {}
for c in cards:
    if c.get('id') and (c.get('image_uris') or c.get('card_faces')):
        sid.setdefault(c['name'], c['id'])
        if c.get('card_faces'): sid.setdefault(c['card_faces'][0].get('name',''), c['id'])
    if c.get('layout') in LAY and c.get('card_faces'):
        faces[c['name']] = [{'name':f.get('name',''), 'cost':f.get('mana_cost',''), 'type':f.get('type_line',''), 'text':f.get('oracle_text',''), 'pow':f.get('power',''), 'tou':f.get('toughness','')} for f in c['card_faces']]
db = json.load(open('cartas_mesa.json', encoding='utf-8'))
n = 0
for d in db:
    f = faces.get(d['name'])
    if f and d.get('faces') != f: d['faces'] = f; n += 1
    i = sid.get(d['name'])
    if i and d.get('si') != i: d['si'] = i
json.dump(db, open('cartas_mesa.json','w',encoding='utf-8'), ensure_ascii=False, separators=(',',':'))
print('cartas con mitades:', n)
