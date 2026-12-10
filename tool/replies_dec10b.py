"""Public-records replies read late on 9 Dec / early 10 Dec 2026 (Yahoo 'mobility' folder).
    python3 -I tool/replies_dec10b.py
The Dalles OR: bike lanes + trails shapefiles (COTDBikeGIS.zip); proposed Riverfront extension, stairs and dirt foot paths left out.
Text replies: Avon CO (repair station at the recreation center), Amity NY (bike rack at the county courthouse, Belmont).
"""
import sys, json, math, hashlib, collections, warnings
import geopandas as gpd
warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool')
import add_pts
import user_text_dec02_geo as G0
import urllib.request, urllib.parse, time
OUT = '/home/claude/mob2/data/trails_user/'
def geo(q):
    if G0.GC.get(q): return G0.GC[q]
    r = None
    try:
        u = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': q, 'format': 'json', 'limit': 1, 'countrycodes': 'us'})
        f = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'MOBIlity-data/1.0'}), timeout=20))
        if f: r = [float(f[0]['lat']), float(f[0]['lon']), f[0].get('display_name', '')[:80]]
        time.sleep(1.1)
    except Exception as e: print('nominatim err', q, e)
    G0.GC[q] = r; json.dump(G0.GC, open(G0.GCF, 'w'), indent=0)
    return r
def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))
D = '/home/claude/d10b/dalles/'
SRC = 'City of The Dalles OR public records reply (GIS), Dec 2026'
grp = collections.defaultdict(list)
def addlines(g, namef, labf):
    for _, r in g.to_crs(4326).iterrows():
        geom = r.geometry
        if geom is None or geom.is_empty: continue
        parts = [geom] if geom.geom_type == 'LineString' else list(getattr(geom, 'geoms', []))
        grp[(namef(r), labf(r))] += [[list(c)[:2] for c in q.coords] for q in parts if q.geom_type == 'LineString' and len(q.coords) > 1]
addlines(gpd.read_file(D + 'BikeLane.shp'), lambda r: '', lambda r: 'Bike lane')
t = gpd.read_file(D + 'Trails.shp')
t = t[t.Type.isin(['Paved', 'Not Defined']) & t.Name.isin(['Riverfront Trail', 'Thompson Park Bridge'])]
addlines(t, lambda r: r['Name'], lambda r: 'Shared use path')
res = []
for (nm, lab), ls in sorted(grp.items()):
    res.append({'id': 'a/' + hashlib.sha1(f'the_dalles_or|{nm}|{lab}'.encode()).hexdigest()[:12], 'name': f'{nm} ({lab.lower()})' if nm else f'The Dalles {lab.lower()}',
                'ref': None, 'kind': 'bicycle', 'network': None, 'operator': 'City of The Dalles OR', 'km': round(sum(km(x) for x in ls), 2),
                'tags': {'bike_facility': lab}, 'source': SRC, 'url': None, 'lines': [[v for c in x for v in (round(c[1], 5), round(c[0], 5))] for x in ls]})
json.dump(res, open(OUT + 'the_dalles_or.json', 'w'), separators=(',', ':'))
print('The Dalles lines', len(res), 'km', round(sum(r['km'] for r in res), 1))
pts = []
for addr, am, nm, src in [('325 Benchmark Road, Avon, CO 81620', 'bicycle_repair_station', 'Avon Recreation Center bike repair station', 'Town of Avon CO'),
                          ('7 Court Street, Belmont, NY 14813', 'bicycle_parking', 'Allegany County Courthouse bike rack', 'Town of Amity NY'),
                          ('Centerville Community Center, Fremont, CA', 'bicycle_parking', 'Centerville Community Center bike racks', 'City of Fremont CA'),
                          ('Los Cerritos Community Center, Fremont, CA', 'bicycle_parking', 'Los Cerritos Community Center bike racks', 'City of Fremont CA'),
                          ('Warm Springs Community Center, Fremont, CA', 'bicycle_parking', 'Warm Springs Community Center bike racks', 'City of Fremont CA'),
                          ('4800 West 92nd Avenue, Westminster, CO', 'bicycle_rental', 'Bike share dock - Westminster City Hall', 'City of Westminster CO'),
                          ('Central Plaza Park, Westminster, Colorado', 'bicycle_rental', 'Bike share dock - Central Plaza Park', 'City of Westminster CO'),
                          ('Aerostat Park, Westminster, Colorado', 'bicycle_rental', 'Bike share dock - Aerostat Park', 'City of Westminster CO'),
                          ('US 36 and Sheridan Station, Westminster, Colorado', 'bicycle_parking', 'US 36 & Sheridan Station bike-n-ride (lockers)', 'City of Westminster CO')]:
    g = geo(addr)
    if not g: print('no geocode', addr); continue
    if ('CO' in addr or 'Colorado' in addr) and not (36.9 < g[0] < 41.1): print('bad geocode', addr, g); continue
    pts.append([add_pts.hid('dec10b', addr, nm), round(g[0], 6), round(g[1], 6), {'amenity': am, 'name': nm, 'source': f'{src} (public records reply, Dec 2026)'}])
print('points', len(pts), add_pts.add(pts, 12))
