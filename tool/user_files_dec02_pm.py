"""FOIA replies received 2 Dec 2026 (afternoon): Janesville WI racks + Palmer Park MTB trails, Pittsfield Charter Twp MI and
Rolling Meadows IL bikeways, Lexington IL / Bear Lake MI / Colfax WA / Blanchardville WI racks named in the replies.
    python3 -I tool/user_files_dec02_pm.py <dir>
"""
import sys, os, json, math, hashlib, collections, warnings
warnings.filterwarnings('ignore')
import geopandas as gpd, openpyxl
D = sys.argv[1]; REPO = '/home/claude/mob2'
sys.path.insert(0, '/home/claude'); import add_pts
sys.path.insert(0, REPO + '/tool')
from user_text_dec02_geo import geo  # small shared geocoder (photon, cached)


def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))


def parts(g):
    if g is None or g.is_empty: return []
    gs = list(g.geoms) if g.geom_type.startswith('Multi') else [g]
    return [[(c[0], c[1]) for c in x.coords] for x in gs if x.geom_type == 'LineString' and len(x.coords) > 1]


def build(slug, operator, src, items):
    grp = collections.defaultdict(list)
    for name, label, kind, g in items: grp[(name, label, kind)] += parts(g)
    out = []
    for (name, label, kind), ls in sorted(grp.items()):
        if not ls: continue
        nm = name if name and any(w in name.lower() for w in ('trail', 'path', 'loop', 'park', 'route')) else (f'{name} {label.lower()}' if name else f'{operator} {label.lower()}')
        out.append({'id': 'a/' + hashlib.sha1(f'{slug}|{name}|{label}'.encode()).hexdigest()[:12], 'name': nm, 'ref': None, 'kind': kind, 'network': None,
                    'operator': operator, 'km': round(sum(km(l) for l in ls), 1), 'tags': {'bike_facility': label}, 'source': f'{operator} ({src}, Dec 2026)', 'url': None,
                    'lines': [[v for lon, lat in l for v in (round(lat, 5), round(lon, 5))] for l in ls]})
    json.dump(out, open(f'{REPO}/data/trails_user/{slug}.json', 'w'), separators=(',', ':'))
    print(slug, len(out), 'routes', round(sum(r['km'] for r in out)), 'km')


def s(v):
    v = '' if v is None else str(v).strip()
    return '' if v.lower() in ('nan', 'none') else v


rd = lambda p, l=None: (gpd.read_file(os.path.join(D, p), layer=l) if l else gpd.read_file(os.path.join(D, p))).to_crs(4326)
build('janesville_wi', 'City of Janesville', 'records request 26-1771',
      [(s(r.Name) or 'Palmer Park', 'Mountain bike trail', 'mtb', r.geometry) for _, r in rd('jv/PalmerParkGPX.gdb', 'PalmerParkGPX_Lines').iterrows()])
it = [(s(r.Road), 'Bike lane', 'bicycle', r.geometry) for _, r in rd('pitt/Bikeway FOIA/BikeLanes.shp').iterrows()]
it += [(s(r.NAME), 'Shared use path', 'bicycle', r.geometry) for _, r in rd('pitt/Bikeway FOIA/BikeTrails.shp').iterrows()]
build('pittsfield_twp_mi', 'Pittsfield Charter Township', 'FOIA reply', it)
build('rolling_meadows_il', 'City of Rolling Meadows', 'FOIA 26-FOI-0493',
      [(s(r.NAME) or s(r.ROUTENAME), 'Bikeway', 'bicycle', r.geometry) for _, r in rd('rm/Rolling Meadows Bikeway 2026 12 02/Bikeway.shp').iterrows()])
pts = []
SRC = lambda c: f'City data: {c} (public records reply, Dec 2026)'
for row in list(openpyxl.load_workbook(os.path.join(D, 'jv_racks.xlsx'), data_only=True).worksheets[0].iter_rows(values_only=True))[1:]:
    if not row or row[5] is None: continue
    t = {'amenity': 'bicycle_parking', 'name': f'{row[0]} bike rack' + ('s' if (row[2] or 1) > 1 else ''), 'bicycle_parking': 'stands', 'operator': 'City of Janesville', 'source': SRC('Janesville WI')}
    if row[4]: t['capacity'] = str(row[4])
    if row[1]: t['addr:full'] = f'{row[1]}, Janesville, WI'
    pts.append(['usr/' + hashlib.sha1(f'janesville|{row[5]}|{row[6]}'.encode()).hexdigest()[:10], round(float(row[5]), 6), round(float(row[6]), 6), t])
for city, st, q, nm in [('Lexington', 'IL', '401 North Center Street, Lexington, Illinois', 'Lexington Community Schools bike rack'),
                        ('Lexington', 'IL', 'Keller Park, Lexington, Illinois', 'Keller Park bike rack'),
                        ('Bear Lake', 'MI', 'Hopkins Park, Bear Lake, Michigan', 'Hopkins Park bike rack'),
                        ('Colfax', 'WA', 'Colfax Municipal Pool, Colfax, Washington', 'Municipal Pool bike rack'),
                        ('Colfax', 'WA', 'Eells Park, Colfax, Washington', 'Eells Park bike rack'),
                        ('Blanchardville', 'WI', 'Blanchardville Village Hall, Wisconsin', 'Village Hall bike rack'),
                        ('Blanchardville', 'WI', 'McKellar Park, Blanchardville, Wisconsin', 'McKellar Park bike rack')]:
    c = geo(f'{city}, {st}'); g = geo(q)
    if not g or not c or abs(g[0] - c[0]) > 0.12 or abs(g[1] - c[1]) > 0.15:
        print('no geocode', city, nm); continue
    pts.append(['usr/' + hashlib.sha1(f'{city}|{q}'.encode()).hexdigest()[:10], round(g[0], 6), round(g[1], 6), {'amenity': 'bicycle_parking', 'name': nm, 'source': SRC(f'{city} {st}')}])
print('points', len(pts), add_pts.add(pts, maxd=25))
