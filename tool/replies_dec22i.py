"""22 Dec 2026 (night): San Diego County park trails (shapefile released on request 26-7653), McHenry County IL Active Transportation Viewer, and places named in tonight's replies."""
import sys, json, gzip, glob
if len(sys.argv) < 2: sys.argv.append('x')
from replies_dec22 import *
from replies_dec21 import geo2, P, pts, bad
import geopandas as gpd
from shapely.geometry import LineString
from shapely.strtree import STRtree
D = '/mnt/user-data/uploads/Downloads/'; own = []
kmc = lambda l: sum(math.hypot((b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1])), (b[1] - a[1]) * 110.57) for a, b in zip(l, l[1:]))
def load(boxes, skip=()):
    ok = lambda l: len(l) > 3 and any(b[0] < l[1] < b[2] and b[1] < l[0] < b[3] for b in boxes)
    for r in json.load(gzip.open('/tmp/aud/trails.json.gz')):
        if r['kind'] in ('bicycle', 'mtb'): own.extend(LineString(list(zip(l[1::2], l[::2]))) for l in r['lines'] if ok(l))
    for f in glob.glob('/home/claude/mob2/data/trails_user/*.json'):
        if f.split('/')[-1] not in skip: own.extend(LineString(list(zip(l[1::2], l[::2]))) for r in json.load(open(f)) for l in r['lines'] if ok(l))
def fresh(rows):
    T = STRtree(own); out = []; had = 0
    for n, l, g in rows:
        for p in (g.geoms if g.geom_type.startswith('Multi') else [g]):
            if p.length == 0: continue
            q = LineString([c[:2] for c in p.coords]); k = max(3, min(12, int(q.length / .002)))
            c = sum(any(own[j].distance(z) < .0003 for j in T.query(z.buffer(.0003))) for z in (q.interpolate((i + .5) / k, normalized=True) for i in range(k))) / k
            if c >= .65: had += kmc(list(q.coords))
            else: out.append((n, l, q))
    print('had', round(had, 1), 'new', round(sum(kmc(list(r[2].coords)) for r in out), 1)); return out
load([(-117.7, 32.4, -116.0, 33.6), (-88.8, 42.1, -88.1, 42.55)], ('san_diego_county_parks_ca.json', 'mchenry_county_il.json'))
d = gpd.read_file(D + 'DPR_Trail.shp').to_crs(4326); d = d[(d.BIKE == 'Yes') & d.geometry.notna() & (d.PUBLIC_ACC.astype(str) != 'No')]; print(list(d.columns)[:60])
nmc = next(c for c in ('TRAIL_NAME', 'TRAILNAME', 'NAME', 'ASSET_NAME') if c in d.columns); pk = next((c for c in ('PARK_NAME', 'PARKNAME', 'PARK', 'SITE_NAME', 'LOCATION') if c in d.columns), None); print(nmc, pk)
def sdn(r):
    n = str(r[nmc] or '').strip(); p = str(r[pk] or '').strip() if pk else ''; n = '' if n.lower() in ('none', 'nan', 'unnamed', 'unnamed trail') else n
    return (n if n and (not p or p.lower() in n.lower() or p.lower() in ('none', 'nan')) else f'{p} - {n or "trail"}' if p and p.lower() not in ('none', 'nan') else n) or 'San Diego County park trail'
sd = fresh([(sdn(r), ('Paved shared-use path' if r.CATEGORY == 'Paved Trail' else 'Multi-use trail') + ('' if r.E_BIKE == 'Yes' else ' (no e-bikes)'), r.geometry) for _, r in d.iterrows()])
mc = []
L = {x['n'].split('/')[-1]: x['F'] for x in json.load(open(D + 'mob_mchenry.json'))}
for a, g in L['Bicycle Routes']: mc += [(a.get('DOT_NAME') or 'McHenry County bike route', 'Bike route', LineString(p)) for p in g or [] if len(p) > 1]
for k in ('Bicycle Lanes', 'Local Trails', 'Regional Trails'):
    for a, g in L[k]:
        t = str(a.get('FACTYPE') or '')
        if a.get('STATUSNEW') != 'Existing' or re.search('walk|foot|hik|nature|equest', t, re.I): continue
        mc += [((a.get('FACNAME') or '').strip() or (a.get('STNAME') or '').strip() or 'McHenry County trail', 'Bike lane' if 'Lane' in t else 'Bike route' if 'Route' in t else 'Shared-use path', LineString(p)) for p in g or [] if len(p) > 1]
for a, g in L['Grand Illinois Trail']:
    if a.get('STATUS') == 'BUILT': mc += [('Grand Illinois Trail', 'Signed bike route', LineString(p)) for p in g or [] if len(p) > 1]
print(collections.Counter(str(a.get('FACTYPE')) for a, g in L['Local Trails'])); mc = fresh(mc)
if 'LINES' in sys.argv:
    dump('san_diego_county_parks_ca.json', 'sandiegocountyca', sd, 'County of San Diego CA records request #26-7653 (Parks trails shapefile, bikes allowed), Dec 2026')
    dump('mchenry_county_il.json', 'mchenrycountyil', mc, 'McHenry County IL records reply #26-99 (Active Transportation Viewer), Dec 2026')
R = lambda w, n: rack(f'{w} records reply (place named in the email), Dec 2026', n)
geo2('Putnam Park', 'Brodhead, WI', 'brodheadwi', R('City of Brodhead WI', 'Bike rack - Brodhead Municipal Pool (Putnam Park)'), poi=True)
geo2('6450 N Ocean Blvd', 'Ocean Ridge, FL', 'oceanridgefl', R('Town of Ocean Ridge FL', 'Bike rack - Town Hall')); geo2('Alburgh Public Library', 'Alburgh, VT', 'alburghvt', R('Town of Alburgh VT', 'Bike rack - Alburgh Public Library'), poi=True)
print('points', len(pts), 'bad', bad)
if 'ADD' in sys.argv: print('added, dup', add_pts.add(pts, 8))
