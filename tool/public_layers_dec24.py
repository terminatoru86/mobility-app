"""24 Dec 2026: public ArcGIS layers with data from 2025 or later, for places whose records form could not be sent.
Racks: Naperville IL -> data/city_bike_layers.json. Bike paths and lanes -> data/trails_user/. Existing ones only, always with a name.
    PACKS=<folder with the Naperville t_*.gz> python3 tool/public_layers_dec24.py [WRITE]"""
import json, sys, os, glob, gzip, math, re, hashlib, collections, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transit_bike_parking import get, tidy
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); U = os.path.join(ROOT, 'data', 'trails_user')
W = 'WRITE' in sys.argv
def feats(url):
    X = []
    while True:
        j = get(url + '/query?' + urllib.parse.urlencode({'where': '1=1', 'outFields': '*', 'outSR': 4326, 'geometryPrecision': 6, 'resultOffset': len(X), 'resultRecordCount': 1000, 'f': 'json'}))
        f = j.get('features', []); X += f
        if not f or not j.get('exceededTransferLimit'): return X
dist = lambda a, b, c, d: math.hypot((a - c) * 111320, (b - d) * 111320 * math.cos(math.radians(a)))
# --- racks
have = []
for f in glob.glob(os.path.join(os.environ['PACKS'], 't_*.gz')):
    j = json.load(gzip.open(f)); rows = j if isinstance(j, list) else next(v for v in j.values() if isinstance(v, list))
    for r in rows:
        t = r[3] if isinstance(r[3], dict) else {}
        if t.get('amenity') == 'bicycle_parking': have += [g[:2] for g in t.get('group') or [[r[1], r[2]]]]
P = os.path.join(ROOT, 'data', 'city_bike_layers.json'); cur = json.load(open(P, encoding='utf-8')); ids = {r[0] for r in cur}
have += [r[1:3] for r in cur if r[3]['amenity'] == 'bicycle_parking']
have = [h for h in have if 41.6 < h[0] < 41.9 and -88.4 < h[1] < -88.0]
who = 'City of Naperville, IL'; n = collections.Counter(); new = []
for x in feats('https://services1.arcgis.com/rXJ6QApc2sOtl1Pd/arcgis/rest/services/Naperville_Bicycle_Parking/FeatureServer/1'):
    a, g = x['attributes'], x.get('geometry') or {}
    if 'x' not in g: n['no place'] += 1; continue
    la, lo = round(g['y'], 6), round(g['x'], 6)
    if any(dist(la, lo, *h) < 15 for h in have): n['have it'] += 1; continue
    priv = str(a.get('JURISDICTI') or '').strip() == 'Private'
    t = {'amenity': 'bicycle_parking', 'name': 'Bike rack', 'operator': who, 'source': f'{who}, public map data (2026)', 'bicycle_parking': 'stands', 'access': 'customers' if priv else 'yes'}
    if a.get('COVER') in ('Yes', 'No'): t['covered'] = a['COVER'].lower()
    if priv: t['description'] = 'On private property: for customers and visitors.'; del t['operator']
    i = 'usr/y' + hashlib.md5(f'{who}|rack|{la}|{lo}'.encode()).hexdigest()[:10]
    if i in ids: n['same id'] += 1; continue
    ids.add(i); new.append([i, la, lo, t]); n['new'] += 1
print('Naperville', dict(n), 'near by before', len(have))
if W: json.dump(cur + new, open(P, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
# --- paths
S = lambda n, o, p: f'https://services{n}.arcgis.com/{o}/arcgis/rest/services/{p}'
v = lambda a, k: tidy(str(a.get(k) or '').strip())
NO = re.compile(r'^(|unnamed.*|n/?a|none|other|null|unknown|<null>)$', re.I)
def smc(a):
    if v(a, 'Status') != 'Existing' or 'propos' in v(a, 'Notes').lower(): return
    nm = next((v(a, k) for k in ('Name', 'NAME', 'Street', 'STREET', 'Facility', 'Road', 'Route') if not NO.match(v(a, k))), '')
    nm = ' '.join(w.title() if w.isupper() and len(w) > 3 or w == 'road' else w for w in nm.split())
    return nm, {'1': 'Shared-use path', '2': 'Bike lane', '3': 'Bike route', '4': 'Protected bike lane'}.get(v(a, 'Class'))
def lht(a): return ('Lawrence Hopewell Trail', 'Shared-use path') if v(a, 'STATUS') == 'Exists' else None
def ua(a):
    if v(a, 'Location') == 'Private Property' or NO.match(v(a, 'ParkName')): return
    return v(a, 'ParkName') + ' path', 'Shared-use path'
def osw(a):
    if v(a, 'STATUS') != 'Existing' or v(a, 'owner2') == 'Private' or v(a, 'SURFTYPE') not in ('Asphalt', 'Concrete', ''): return
    nm = v(a, 'NAME'); return (nm.title() if nm.isupper() else nm), 'Shared-use path'
Q = [('san_mateo_county_ca_bikeways', S('', 'yq3FgOI44hYHAFVZ', 'Bikeways/FeatureServer/0'), 'San Mateo County CA bikeways GIS', smc),
     ('lawrence_hopewell_trail_nj', S(7, '9X7x6JHUZ3h75xqm', 'Lawrence_Township_Trails_and_Open_Space_WFL1/FeatureServer/3'), 'Lawrence Township NJ trails and open space GIS', lht),
     ('upper_arlington_oh_paths', S(5, 'ImL8oyfZuCxsvjaT', 'Path_and_Sidewalk_view/FeatureServer/1'), 'City of Upper Arlington OH shared-use paths GIS', ua),
     ('oswego_il_trails', S(2, 'wPXsncAEM5xyQ0jg', 'Oswego_Trails_and_Paths/FeatureServer/0'), 'Village of Oswego IL trails and paths GIS', osw)]
cell = lambda a, b: (int(a / .0004), int(b / .0005))
def walk(l, m=25):
    for (a, b), (c, d) in zip(l, l[1:]):
        k = max(1, int(dist(a, b, c, d) / m))
        for i in range(k + 1): yield a + (c - a) * i / k, b + (d - b) * i / k
km = lambda l: sum(dist(*p, *q) for p, q in zip(l, l[1:])) / 1000
own = collections.defaultdict(list)
def stored():
    for f in glob.glob(U + '/*.json'):
        if os.path.basename(f)[:-5] not in {q[0] for q in Q}: yield from json.load(open(f, encoding='utf-8'))
    # TRAILS = the built national file, so a path it already has is not added again
    if os.environ.get('TRAILS'): yield from (r for r in json.load(gzip.open(os.environ['TRAILS'])) if r['kind'] in ('bicycle', 'mtb'))
for r in stored():
    for l in r['lines']:
            if not any(b[0] < l[0] < b[1] and b[2] < l[1] < b[3] for b in ((37, 37.8, -122.6, -122), (40.2, 40.5, -74.9, -74.5), (39.9, 40.1, -83.2, -82.9), (41.5, 41.85, -88.5, -88.1))): continue
            for p in walk(list(zip(l[::2], l[1::2]))): own[cell(*p)].append(p)
def known(l):
    z = list(walk(l)); c = 0
    for p in z:
        i, j = cell(*p); c += any(dist(*p, *q) < 25 for x in (-1, 0, 1) for y in (-1, 0, 1) for q in own.get((i + x, j + y), ()))
    return c / len(z) >= .65
for slug, url, src, fn in Q:
    G = collections.defaultdict(list); n = collections.Counter(); X = feats(url)
    for x in X:
        r = fn(x['attributes'])
        if not r or not r[1]: n['left out'] += 1; continue
        if NO.match(r[0]): n['no name'] += 1; continue
        for p in (x.get('geometry') or {}).get('paths', []):
            l = [(round(c[1], 5), round(c[0], 5)) for c in p]; l = [q for i, q in enumerate(l) if not i or q != l[i - 1]]
            if len(l) < 2: continue
            if known(l): n['have it'] += 1; continue
            G[r].append(l); n['new'] += 1
    out = [{'id': 'a/' + hashlib.md5(f'{slug}|{nm}|{k}'.encode()).hexdigest()[:12], 'name': nm, 'ref': None, 'kind': 'bicycle', 'network': None, 'operator': None, 'km': round(sum(map(km, L)), 2), 'tags': {'bike_facility': k}, 'source': f'{src} (public layer), Dec 2026', 'url': None, 'lines': [[c for q in l for c in q] for l in L]} for (nm, k), L in sorted(G.items())]
    print(slug, len(X), dict(n), 'routes', len(out), 'km', round(sum(r['km'] for r in out), 1), [(r['name'], r['km']) for r in sorted(out, key=lambda r: -r['km'])[:12]])
    if W and sum(r['km'] for r in out) > .5: json.dump(out, open(f'{U}/{slug}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
