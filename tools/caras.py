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
# Mejor impresión para la imagen: normal, en inglés, sin arte especial (ni firmada, ni showcase, ni sin texto...)
dmeta = next(x for x in items if x.get('type')=='default_cards')
draw = get(dmeta.get('download_uri') or dmeta.get('jsonl_download_uri'))
if draw[:2] == b'\x1f\x8b': draw = gzip.decompress(draw)
dtxt = draw.decode('utf-8').strip(); del draw
prints = json.loads(dtxt) if dtxt.startswith('[') else [json.loads(l) for l in dtxt.splitlines() if l.strip()]
del dtxt
BAD_FX = {'showcase','extendedart','inverted','etched','fullart','borderless','textless','shatteredglass','galaxyfoil'}
GOOD_SET = {'core','expansion','commander','masters','draft_innovation','starter','duel_deck','planechase','archenemy','from_the_vault','premium_deck','box','funny'}
def score(c):
    if c.get('lang','en')!='en' or c.get('layout')=='art_series' or not (c.get('image_uris') or c.get('card_faces')): return None
    if c.get('image_status') not in ('highres_scan','lowres'): return None
    sc = 0
    if c.get('promo') or c.get('textless') or c.get('full_art') or c.get('oversized'): sc -= 100
    if c.get('border_color') not in ('black','white'): sc -= 50
    if set(c.get('frame_effects') or []) & BAD_FX: sc -= 50
    if c.get('set_type') in GOOD_SET: sc += 20
    if c.get('digital'): sc -= 30
    if c.get('image_status')=='highres_scan': sc += 5
    return (sc, c.get('released_at',''))
best = {}
for c in prints:
    o = c.get('oracle_id') or ((c.get('card_faces') or [{}])[0].get('oracle_id'))
    k = score(c)
    if not o or k is None: continue
    if o not in best or k > best[o][0]: best[o] = (k, c['id'])
del prints
print('impresiones elegidas:', len(best))
LAY = {'split','adventure','flip','prepare'}
faces = {}
sid = {}
for c in cards:
    o = c.get('oracle_id') or ((c.get('card_faces') or [{}])[0].get('oracle_id'))
    i = best[o][1] if o in best else c.get('id')
    if i and (c.get('image_uris') or c.get('card_faces') or o in best):
        sid[c['name']] = i
        if c.get('card_faces'): sid.setdefault(c['card_faces'][0].get('name',''), i)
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
