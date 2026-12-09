"""Data from public-records replies read on the afternoon of 9 Dec 2026 (Yahoo 'mobility' folder).
    python3 -I tool/replies_dec09b.py
Hoboken NJ (OPRA 26-3342): bike rack survey + bike lanes / protected lanes / off-street bike paths.
Text replies: Hinsdale NH, Nashville MI.
"""
import sys, json, math, hashlib, collections, warnings
import geopandas as gpd, pandas as pd
warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool')
import add_pts
import user_text_dec02_geo as G0
import urllib.request, urllib.parse, time

H = '/home/claude/'
OUT = H + 'mob2/data/trails_user/'
pts, stats = [], collections.Counter()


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


def rd(p, crs=None):
    g = gpd.read_file(p)
    if crs: g = g.set_crs(crs, allow_override=True)
    return g[g.geometry.notna()].to_crs(4326)


def s(v):
    if v is None or (isinstance(v, float) and math.isnan(v)): return None
    return str(v).strip() or None


def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))


SRC = 'City of Hoboken NJ (public records reply OPRA 26-3342, Dec 2026)'
g = rd(H + 'hob/Bicycle_Rack_Inventory_Shapefile/surveyPoint.shp')
g = g[g.field_3 == 'choice0']  # surveyed location with an existing rack
for i, r in g.reset_index(drop=True).iterrows():
    t = {'amenity': 'bicycle_parking', 'source': SRC}
    if s(r['field_4']): t['name'] = s(r['field_4']).title()
    if r['field_12'] and r['field_12'] > 0: t['capacity'] = str(int(r['field_12']))
    pts.append([add_pts.hid('hoboken', i, round(r.geometry.y, 5), round(r.geometry.x, 5)), round(r.geometry.y, 6), round(r.geometry.x, 6), t])
stats['pts Hoboken NJ'] = len(pts)

T = [('Millstream Park, Hinsdale, NH', 'Millstream Park', 'Town of Hinsdale NH'),
     ('Main Street Market, Main Street, Hinsdale, NH', 'Main Street Market', 'Town of Hinsdale NH'),
     ('Hinsdale Elementary School, Hinsdale, NH', 'Hinsdale schools', 'Town of Hinsdale NH'),
     ('Parady Park, Nashville, MI', 'Parady Park', 'Village of Nashville MI')]
miss = []
for addr, nm, src in T:
    gg = geo(addr)
    if not gg: miss.append(addr); continue
    pts.append([add_pts.hid('dec09b', addr, nm), round(gg[0], 6), round(gg[1], 6),
                {'amenity': 'bicycle_parking', 'name': nm, 'source': f'{src} (public records reply, Dec 2026)'}])
    stats['pts text ' + src] += 1
a, dup = add_pts.add(pts, 12)
print('POINTS', len(pts), '-> added', a, 'dup', dup, '| missing', miss)

# lines: bike lanes, protected lanes, off-street bike paths (no walkway-only segments)
b = rd(H + 'hob/bike_lanes/bike_lanes.shp').assign(_lab='Bike lane')
p = rd(H + 'hob/protected_bike_lanes+off_street/protected_bike_lanes+off_street.shp')
p = p[p.Bike_Lane.isin(['Protected Bike Lane', 'Off-Street Bike Path'])]
p = p.assign(_lab=p.Bike_Lane.map({'Protected Bike Lane': 'Protected bike lane', 'Off-Street Bike Path': 'Shared-use path'}))
grp = collections.defaultdict(list)
for _, r in pd.concat([b, p]).iterrows():
    geom = r.geometry
    if geom is None or geom.is_empty: continue
    parts = [geom] if geom.geom_type == 'LineString' else list(getattr(geom, 'geoms', []))
    ls = [[list(c)[:2] for c in q.coords] for q in parts if q.geom_type == 'LineString' and len(q.coords) > 1]
    nm = s(r['FULLNAME']) or ''
    if nm == 'HRWW': nm = 'Hudson River Waterfront Walkway'
    grp[(nm, r['_lab'])] += ls
res = []
for (nm, lab), ls in sorted(grp.items()):
    res.append({'id': 'a/' + hashlib.sha1(f'hoboken_nj|{nm}|{lab}'.encode()).hexdigest()[:12], 'name': f'{nm} ({lab.lower()})' if nm else f'Hoboken {lab.lower()}',
                'ref': None, 'kind': 'bicycle', 'network': None, 'operator': 'City of Hoboken NJ', 'km': round(sum(km(l) for l in ls), 2),
                'tags': {'bike_facility': lab}, 'source': SRC, 'url': None, 'lines': [[v for c in l for v in (round(c[1], 5), round(c[0], 5))] for l in ls]})
json.dump(res, open(OUT + 'hoboken_nj.json', 'w'), separators=(',', ':'))
print('Hoboken lines', len(res), 'km', round(sum(r['km'] for r in res), 1))
for k, v in sorted(stats.items()): print(k, v)
