"""Data from public-records replies read on the afternoon of 10 Dec 2026 (Yahoo 'mobility' folder).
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


SRC = 'City of Springfield MO (Sunshine request R028826-120326, Dec 2026)'
D = H + 'sgf/BikeSunshine/'
for i, r in rd(D + 'BikeRacks.shp').reset_index(drop=True).iterrows():
    pts.append([add_pts.hid('sgf_rack', i, round(r.geometry.y, 5), round(r.geometry.x, 5)), round(r.geometry.y, 6), round(r.geometry.x, 6), {'amenity': 'bicycle_parking', 'source': SRC}])
for i, r in rd(D + 'BikeRepairStation.shp').reset_index(drop=True).iterrows():
    pts.append([add_pts.hid('sgf_rep', i, round(r.geometry.y, 5), round(r.geometry.x, 5)), round(r.geometry.y, 6), round(r.geometry.x, 6), {'amenity': 'bicycle_repair_station', 'source': SRC}])
stats['pts Springfield MO'] = len(pts)
a, dup = add_pts.add(pts, 12)
print('POINTS', len(pts), '-> added', a, 'dup', dup)

grp = collections.defaultdict(list)
def addlines(g, namef, labf):
    for _, r in g.iterrows():
        geom = r.geometry
        if geom is None or geom.is_empty: continue
        parts = [geom] if geom.geom_type == 'LineString' else list(getattr(geom, 'geoms', []))
        ls = [[list(c)[:2] for c in q.coords] for q in parts if q.geom_type == 'LineString' and len(q.coords) > 1]
        grp[(namef(r), labf(r))] += ls
b = rd(D + 'BikeRoutes.shp'); addlines(b, lambda r: '', lambda r: s(r['TYPE']))
t = rd(D + 'Trails.shp'); t = t[t.STATUS == 'Open']; addlines(t, lambda r: s(r['NAME']) or '', lambda r: 'Greenway trail')
l = rd(D + 'TheLink.shp'); addlines(l, lambda r: 'The Link', lambda r: 'Bike route')
p = rd(D + 'InParkTrails.shp'); p = p[p.IMBArate > 0]; addlines(p, lambda r: s(r['NAME']) or '', lambda r: 'Mountain bike trail')
res = []
for (nm, lab), ls in sorted(grp.items()):
    res.append({'id': 'a/' + hashlib.sha1(f'springfield_mo|{nm}|{lab}'.encode()).hexdigest()[:12], 'name': f'{nm} ({lab.lower()})' if nm else f'Springfield {lab.lower()}',
                'ref': None, 'kind': 'mtb' if lab == 'Mountain bike trail' else 'bicycle', 'network': None, 'operator': 'City of Springfield MO', 'km': round(sum(km(x) for x in ls), 2),
                'tags': {'bike_facility': lab}, 'source': SRC, 'url': None, 'lines': [[v for c in x for v in (round(c[1], 5), round(c[0], 5))] for x in ls]})
json.dump(res, open(OUT + 'springfield_mo.json', 'w'), separators=(',', ':'))
print('Springfield lines', len(res), 'km', round(sum(r['km'] for r in res), 1))


# ---- Redlands CA (NextRequest 26-5223, geodatabase) ----
pts2 = []
SRC = 'City of Redlands CA (public records request 26-5223, Dec 2026)'
G = H + 'd10/MobilityDataRequest.gdb'
bp = gpd.read_file(G, layer='BikeParking'); bp = bp[bp.geometry.notna()].to_crs(4326)
for i, r in bp.reset_index(drop=True).iterrows():
    t = {'amenity': 'bicycle_parking', 'source': SRC}
    if s(r['PlaceName']) and s(r['PlaceName']) != 'ESRI': t['name'] = s(r['PlaceName'])
    elif s(r['PlaceName']) == 'ESRI': t['name'] = 'Esri campus'
    if r['Capacity'] and r['Capacity'] > 0: t['capacity'] = str(int(r['Capacity']))
    pts2.append([add_pts.hid('redlands', i, round(r.geometry.y, 5), round(r.geometry.x, 5)), round(r.geometry.y, 6), round(r.geometry.x, 6), t])
T2 = [('Stevens Creek Trail Evelyn Avenue, Mountain View, CA', 'Bike repair station (Evelyn Trailhead)', 'bicycle_repair_station', 'City of Mountain View CA'),
      ('Mountain View Transit Center, Mountain View, CA', 'Bike repair station (Mountain View Transit Center)', 'bicycle_repair_station', 'City of Mountain View CA'),
      ('Mountain View Public Library, 585 Franklin St, Mountain View, CA', 'Bike repair station (Library)', 'bicycle_repair_station', 'City of Mountain View CA'),
      ('Mountain View Community Center, 201 S Rengstorff Ave, Mountain View, CA', 'Bike repair station (Community Center)', 'bicycle_repair_station', 'City of Mountain View CA'),
      ('San Antonio station, Mountain View, California', 'Bike repair station (San Antonio Station)', 'bicycle_repair_station', 'City of Mountain View CA'),
      ('3299 Elkins Drive, Dalworthington Gardens, TX 76016', 'Pappy Elkins Park', 'bicycle_parking', 'City of Dalworthington Gardens TX')]
for addr, nm, am, src in T2:
    gg = geo(addr)
    if not gg: print('miss', addr); continue
    pts2.append([add_pts.hid('dec10', addr, nm), round(gg[0], 6), round(gg[1], 6), {'amenity': am, 'name': nm, 'source': f'{src} (public records reply, Dec 2026)'}])
a, dup = add_pts.add(pts2, 12)
print('POINTS2', len(pts2), '-> added', a, 'dup', dup)
ef = gpd.read_file(G, layer='Existing_Bike_Facilities'); ef = ef[ef.geometry.notna()].to_crs(4326)
ok = {'Class I Bike Path': 'Shared-use path', 'Class II Bike Lane': 'Bike lane', 'Class II Bike Lane - Green Paint': 'Bike lane', 'Class III Bike Route': 'Bike route',
      'Multi-use': 'Shared-use path', 'Off Road Trail - Paved': 'Shared-use path'}
ef = ef[(ef.STATUS == 'EXISTING') & (ef.TYPE.isin(list(ok)) | ((ef.TYPE == 'Off Road Trail') & (ef.MTB_Rating.fillna('').str.strip() != '')))]
grp = collections.defaultdict(list)
addlines(ef, lambda r: (s(r['NAME']) or ''), lambda r: ok.get(r['TYPE'], 'Mountain bike trail'))
res = []
for (nm, lab), ls in sorted(grp.items()):
    res.append({'id': 'a/' + hashlib.sha1(f'redlands_ca|{nm}|{lab}'.encode()).hexdigest()[:12], 'name': f'{nm} ({lab.lower()})' if nm else f'Redlands {lab.lower()}',
                'ref': None, 'kind': 'mtb' if lab == 'Mountain bike trail' else 'bicycle', 'network': None, 'operator': 'City of Redlands CA', 'km': round(sum(km(x) for x in ls), 2),
                'tags': {'bike_facility': lab}, 'source': SRC, 'url': None, 'lines': [[v for c in x for v in (round(c[1], 5), round(c[0], 5))] for x in ls]})
json.dump(res, open(OUT + 'redlands_ca.json', 'w'), separators=(',', ':'))
print('Redlands lines', len(res), 'km', round(sum(r['km'] for r in res), 1))
