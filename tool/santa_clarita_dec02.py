"""Santa Clarita CA records reply #11345711 (Nov 30 2026): trails / bikeways -> data/trails_user/santa_clarita_ca.json, bike lockers -> user_official.
    python3 -I tool/santa_clarita_dec02.py <dir with z1/Trails.shp and z5/Bike Lockers/*.json>
"""
import sys, os, json, glob, math, hashlib, collections, warnings
warnings.filterwarnings('ignore')
import geopandas as gpd
D = sys.argv[1]; REPO = '/home/claude/mob2'
sys.path.insert(0, '/home/claude'); import add_pts


def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))


g = gpd.read_file(os.path.join(D, 'z1/Trails.shp')).to_crs(4326)
T = {'BIKE LANE': ('Bike lane', 'bicycle'), 'BIKE PATH': ('Shared use path', 'bicycle'), 'BIKE ROUTE': ('Signed bike route', 'bicycle'),
     'MULTI-USE': ('Multi-use trail', 'mtb'), 'CROSS COUNTRY': ('Cross-country trail', 'mtb'), 'TRAIL ACCESS': ('Trail access', 'hiking')}
grp = collections.defaultdict(list)
for _, r in g.iterrows():
    if r.STATUS != 'EXISTING' or r.TYPE_DESC not in T or r.geometry is None: continue
    nm = (r.NAME if isinstance(r.NAME, str) else '') or (r.AREANAME.title() if isinstance(r.AREANAME, str) else '')
    gs = list(r.geometry.geoms) if r.geometry.geom_type.startswith('Multi') else [r.geometry]
    grp[(nm.title(), r.TYPE_DESC)] += [[(c[0], c[1]) for c in x.coords] for x in gs if len(x.coords) > 1]
out = []
for (nm, ty), lines in sorted(grp.items()):
    label, kind = T[ty]
    out.append({'id': 'a/' + hashlib.sha1(f'santaclarita|{nm}|{ty}'.encode()).hexdigest()[:12],
                'name': nm if nm and any(w in nm.lower() for w in ('trail', 'loop', 'path', 'park', 'canyon', 'ranch', 'preserve', 'space')) else (f'{nm} {label.lower()}' if nm else f'Santa Clarita {label.lower()}'),
                'ref': None, 'kind': kind, 'network': None, 'operator': 'City of Santa Clarita', 'km': round(sum(km(l) for l in lines), 1),
                'tags': {'bike_facility': label}, 'source': 'City of Santa Clarita (records request 11345711, Dec 2026)', 'url': None,
                'lines': [[v for lon, lat in ln for v in (round(lat, 5), round(lon, 5))] for ln in lines]})
json.dump(out, open(REPO + '/data/trails_user/santa_clarita_ca.json', 'w'), separators=(',', ':'))
print('Santa Clarita routes', len(out), round(sum(r['km'] for r in out)), 'km')
pts = []
for f in glob.glob(os.path.join(D, 'z5/*/*.json')):
    for s in json.load(open(f))['data']['stations']:
        pts.append(['usr/' + hashlib.sha1(f"sc-locker|{s['station_id']}".encode()).hexdigest()[:10], round(s['lat'], 6), round(s['lon'], 6),
                    {'amenity': 'bicycle_parking', 'bicycle_parking': 'lockers', 'covered': 'yes', 'name': f"Bike lockers - {s['name']}", 'operator': 'City of Santa Clarita',
                     'source': 'City data: Santa Clarita CA (public records reply, Dec 2026)'}])
print('lockers', len(pts), add_pts.add(pts, maxd=12))
