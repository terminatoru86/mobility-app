"""Records replies, evening 10 Dec 2026 (files in /home/claude/d12):
 - Washoe County NV (Ana Tayahi, re-sent): Trails.shp, county trail system; kept only segments where Bikes_Allowed starts with "Yes"
   and category is not Private/HOA; segments already covered (>=70% within 20 m) by washoe_nv.json are dropped.
 - City of Rochester Hills MI: PDF map "Bike Racks and Repair Stations in Rochester Hills' Parks and Trails" (no coordinates);
   georeferenced on the city limits (TIGER place polygon, residual < 6 m); 9 racks + 4 repair stations digitised.
 - Clinton IL: racks on Mr. Lincoln's Square (DeWitt County Courthouse square), placed at the square centre.
    python3 -I tool/replies_dec10n.py
"""
import sys, json, math, hashlib, collections
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool')
import add_pts, geopandas as gpd
from shapely.geometry import LineString, MultiLineString
from shapely.ops import unary_union
OUT = '/home/claude/mob2/data/trails_user/'; D = '/home/claude/d12/'
def km(ln): return sum(math.hypot((b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1])), (b[1] - a[1]) * 110.54) for a, b in zip(ln, ln[1:]))
def rec(key, nm, lab, ls, src):
    return {'id': 'a/' + hashlib.sha1(f'{key}|{nm}|{lab}'.encode()).hexdigest()[:12], 'name': nm, 'ref': None, 'kind': 'bicycle', 'network': None, 'operator': None,
            'km': round(sum(km(l) for l in ls), 2), 'tags': {'bike_facility': lab}, 'source': src, 'url': None,
            'lines': [[v for c in l for v in (round(c[1], 5), round(c[0], 5))] for l in ls if len(l) > 1]}
SW = 'Washoe County NV Community Services public records reply #26-3732 (Trails shapefile, bikes allowed), Dec 2026'
t = gpd.read_file(D + 'wt/Trails.shp')
t = t[t.Bikes_Allo.fillna('').str.startswith('Yes') & (t.Category != 'Private/HOA') & t.geometry.notna()].to_crs(32611)
ex = []
for r in json.load(open(OUT + 'washoe_nv.json')):
    for l in r['lines']: ex.append(LineString([(l[i + 1], l[i]) for i in range(0, len(l), 2)]))
exb = gpd.GeoSeries(ex, crs=4326).to_crs(32611).buffer(20)
exu = unary_union(list(exb))
grp = collections.defaultdict(list); drop = 0
LAB = {'Soft': 'Natural-surface trail (bikes allowed)', 'Hard/Paved': 'Paved path', 'Share the Road': 'Shared roadway route'}
for _, r in t.iterrows():
    g = r.geometry
    if g.length < 5: continue
    if g.intersection(exu).length >= 0.7 * g.length: drop += 1; continue
    gg = gpd.GeoSeries([g], crs=32611).to_crs(4326).iloc[0]
    parts = [gg] if gg.geom_type == 'LineString' else list(gg.geoms)
    nm = str(r.TRAIL_NAME or '').strip() or 'Washoe County trail'
    lab = LAB.get(r.Type, 'Trail (bikes allowed)')
    if 'even' in str(r.Bikes_Allo): lab += ' - even-numbered days only'
    grp[(nm, lab)] += [list(p.coords) for p in parts]
wl = [rec('washoe_county_trails', n, l, ls, SW) for (n, l), ls in sorted(grp.items())]
json.dump(wl, open(OUT + 'washoe_county_trails_nv.json', 'w'), separators=(',', ':'))
print('Washoe county trails', len(wl), round(sum(x['km'] for x in wl), 1), 'dropped dup segments', drop)
pts = []
SR = "City of Rochester Hills MI public records reply (PDF map of park/trail bike racks & repair stations, georeferenced), Dec 2026"
for p in json.load(open(D + 'rh_pts.json')):
    tg = {'amenity': p['kind'], 'source': SR}
    tg['name'] = 'Bike rack' if p['kind'] == 'bicycle_parking' else 'Bicycle repair station'
    pts.append([add_pts.hid('rochester_hills', p['kind'], p['lat'], p['lon']), p['lat'], p['lon'], tg])
pts.append([add_pts.hid('clinton_il', 'lincoln_square', 40.15389, -88.96221), 40.15389, -88.96221,
            {'amenity': 'bicycle_parking', 'name': "Bike racks - Mr. Lincoln's Square", 'source': 'City of Clinton IL FOIA reply (courtesy info), Dec 2026'}])
print('points', len(pts), add_pts.add(pts, 15))
