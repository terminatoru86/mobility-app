"""Public-records replies read 10 Dec 2026 (late afternoon):
 - Leon County FL (PRR final response): pointed to TLCGIS layers -> Bike Tallahassee Places (371 bike parking points),
   Bike Tallahassee Facilities (trail, bike boulevard, sharrow, bike lanes, buffered, protected; paved shoulders left out),
   Bike Tallahassee Routes (13 named routes). Downloaded to /home/claude/d10i/tlh. (Scooter staging list = same as Tallahassee PRR, already added.)
 - City of Pittsfield MA NextRequest #26-622 zip: Ashuwillticook Rail Trail phase 1+2 shapefiles (paint-line shapefiles left out).
 - Text: Washington KS racks (city pool, USD 108 school, library), McLouth KS rack (school, 301 S Summit St).
    python3 -I tool/replies_dec10i.py
"""
import sys, json, math, hashlib, collections, glob
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool')
import add_pts, geopandas as gpd
import time, urllib.request, urllib.parse
import user_text_dec02_geo as G0
def geo(q):
    if G0.GC.get(q): return G0.GC[q]
    r = None
    try:
        u = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': q, 'format': 'json', 'limit': 1, 'countrycodes': 'us'})
        f = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'MOBIlity-data/1.0'}), timeout=20))
        if f: r = [float(f[0]['lat']), float(f[0]['lon']), f[0].get('display_name', '')[:80]]
        time.sleep(1.5)
    except Exception as e: print('nominatim err', q, e); time.sleep(3); return None
    G0.GC[q] = r; json.dump(G0.GC, open(G0.GCF, 'w'), indent=0)
    return r
OUT = '/home/claude/mob2/data/trails_user/'; D = '/home/claude/d10i/'
def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))
def lines(g): return [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
def mk(key, nm, lab, ls, src, op):
    return {'id': 'a/' + hashlib.sha1(f'{key}|{nm}|{lab}'.encode()).hexdigest()[:12], 'name': f'{nm} ({lab.lower()})' if nm else lab, 'ref': None, 'kind': 'bicycle',
            'network': None, 'operator': op, 'km': round(sum(km(x) for x in ls), 2), 'tags': {'bike_facility': lab}, 'source': src, 'url': None,
            'lines': [[v for c in x for v in (round(c[1], 5), round(c[0], 5))] for x in ls if len(x) > 1]}
SRC = 'Tallahassee-Leon County GIS (Bike Tallahassee layers), via Leon County FL public records reply, Dec 2026'
LAB = {0: 'Shared-use trail', 1: 'Bike boulevard', 2: 'Shared lane (sharrow)', 3: 'Bike lane', 4: 'Buffered bike lane', 5: 'Protected bike lane'}
res = []
for i, lab in LAB.items():
    ls = [x for f in json.load(open(D + f'tlh/fac{i}.json'))['features'] if f.get('geometry') for x in lines(f['geometry'])]
    res.append(mk('tallahassee_fl', 'Tallahassee', lab, ls, SRC, None))
for f in sorted(glob.glob(D + 'tlh/rt*.json')):
    for ft in json.load(open(f))['features']:
        if ft.get('geometry'): res.append(mk('tallahassee_fl_route', ft['properties'].get('ROUTENAME') or 'Bike Tallahassee route', 'Bike route', lines(ft['geometry']), SRC, None))
json.dump(res, open(OUT + 'tallahassee_fl.json', 'w'), separators=(',', ':'))
print('Tallahassee lines', len(res), round(sum(r['km'] for r in res), 1))
pts = []
for f in json.load(open(D + 'tlh/places.json'))['features']:
    g = f.get('geometry')
    if not g: continue
    lo, la = g['coordinates'][:2]
    t = {'amenity': 'bicycle_parking', 'source': SRC}
    if f['properties'].get('Name'): t['name'] = f['properties']['Name']
    pts.append([add_pts.hid('tlh_place', f['id'] if 'id' in f else f'{la},{lo}', round(la, 5), round(lo, 5)), round(la, 6), round(lo, 6), t])
print('Tallahassee racks', len(pts), add_pts.add(pts, 8))
SP = 'City of Pittsfield MA public records reply #26-622 (shapefiles), Dec 2026'
ls = []
for f in glob.glob(D + 'pitt/26-622/Ashuwillticook Rail Trail Shapefiles/*.shp'):
    for g in gpd.read_file(f).to_crs(4326).geometry:
        ls += [[list(c)[:2] for c in p.coords] for p in ([g] if g.geom_type == 'LineString' else g.geoms)]
r = mk('pittsfield_ma', 'Ashuwillticook Rail Trail', 'Shared-use path', ls, SP, 'City of Pittsfield MA')
json.dump([r], open(OUT + 'pittsfield_ma.json', 'w'), separators=(',', ':')); print('Pittsfield', r['km'])
T = [('Washington Swimming Pool, Washington, Kansas', 'Washington city pool bike rack', 'City of Washington KS'),
     ('Washington Elementary School, Washington, Kansas', 'USD 108 school bike rack', 'City of Washington KS'),
     ('Washington Public Library, Washington, Kansas', 'Washington library bike rack', 'City of Washington KS'),
     ('301 South Summit Street, McLouth, KS', 'McLouth school bike rack', 'City of McLouth KS')]
tp, bad = [], []
for q, nm, src in T:
    g = geo(q)
    if not g or not (36.9 < g[0] < 40.1 and -102.1 < g[1] < -94.5): bad.append((q, g)); continue
    tp.append([add_pts.hid('dec10i', q, nm), round(g[0], 6), round(g[1], 6), {'amenity': 'bicycle_parking', 'name': nm, 'source': f'{src} (public records reply, Dec 2026)'}])
print('text', len(tp), 'bad', bad, add_pts.add(tp, 12))
