# Añade a cartas_mesa.json las dos mitades de las cartas partidas y aventura (coste, tipo, texto) desde Scryfall.
import json, urllib.request
UA = {'User-Agent':'MesaCommander/1.0', 'Accept':'application/json'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=300).read()
meta = json.loads(get('https://api.scryfall.com/bulk-data/oracle-cards'))
cards = json.loads(get(meta['download_uri']))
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
