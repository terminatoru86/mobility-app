import sys, json, math, hashlib, collections, re, traceback
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool'); sys.path.insert(0, '/home/claude/geomap/tool')
import add_pts, gref, geopandas as gpd, pyogrio, pandas as pd
pyogrio.set_gdal_config_options({'SHAPE_RESTORE_SHX': 'YES'})
OUT = '/home/claude/mob2/data/trails_user/'
def km(ln): return sum(math.hypot((b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1])), (b[1] - a[1]) * 110.54) for a, b in zip(ln, ln[1:]))
def parts(g):
    if g.geom_type == 'LineString': return [list(g.coords)]
    if g.geom_type == 'MultiLineString': return [list(p.coords) for p in g.geoms]
    if g.geom_type == 'GeometryCollection': return [c for p in g.geoms for c in parts(p)]
    return []
STAT = []
def dump(fn, key, rows, src, kind='bicycle'):
    grp = collections.defaultdict(list)
    for nm, lab, g in rows:
        if g is not None and not g.is_empty: grp[(str(nm), lab)] += parts(g)
    out = []
    for (n, l), ls in sorted(grp.items()):
        ls = [[c[:2] for c in x] for x in ls]
        out.append({'id': 'a/' + hashlib.sha1(f'{key}|{n}|{l}'.encode()).hexdigest()[:12], 'name': n, 'ref': None, 'kind': kind, 'network': None, 'operator': None,
                    'km': round(sum(km(x) for x in ls), 2), 'tags': {'bike_facility': l}, 'source': src, 'url': None,
                    'lines': [[v for c in x for v in (round(c[1], 5), round(c[0], 5))] for x in ls if len(x) > 1]})
    json.dump(out, open(OUT + fn, 'w'), separators=(',', ':')); STAT.append((fn, len(out), round(sum(x['km'] for x in out), 1))); print(STAT[-1])
pts, bad = [], []
def P(key, name, la, lo, tags):
    if not (17 < la < 72 and -180 < lo < -60): bad.append((key, name, la, lo)); return
    pts.append([add_pts.hid(key, name, round(la, 6), round(lo, 6)), round(la, 6), round(lo, 6), tags])
CEN = {}
def geo(q, city, key, tags, maxkm=8):
    if city not in CEN:
        c = gref.geocode(city); CEN[city] = (c[1], c[0]) if c else None
    c0 = CEN[city]; g = gref.geocode(f'{q}, {city}')
    if not c0 or not g or g[2] < 85 or math.hypot((g[0] - c0[1]) * 84, (g[1] - c0[0]) * 111) > maxkm: bad.append((city, q, g)); return
    P(key, q, g[1], g[0], dict(tags, name=tags.get('name') or q))
def rack(src, n=None, **k): return dict({'amenity': 'bicycle_parking', 'name': n or 'Bike rack', 'source': src}, **k)
def rep(src, n=None, **k): return dict({'amenity': 'bicycle_repair_station', 'name': n or 'Bike repair station', 'source': src}, **k)
def ptsof(df, key, tagf, namef=lambda r, i: str(i)):
    df = df.to_crs(4326)
    for i, (_, r) in enumerate(df.iterrows()):
        g = r.geometry
        if g is None or g.is_empty: continue
        if g.geom_type != 'Point': g = g.centroid if g.geom_type != 'MultiPoint' else g.geoms[0]
        P(key, namef(r, i), g.y, g.x, tagf(r))
def run(f):
    try: f()
    except Exception: print('FAILED', f.__name__); traceback.print_exc()


from shapely.geometry import shape
D17 = '/home/claude/d17/'
def dec17():
    W = json.load(open(D17 + 'wmpo/wmpo_wilmington_17dec.json'))
    S = 'Wilmington Urban Area MPO NC (WMPO GIS data hub, reply Dec 2026)'
    rows = []
    for f in W['WMPOBicycleFacilities']['features']:
        p = f['properties']; 
        if not f.get('geometry'): continue
        rows.append((p.get('STREET') or 'Bikeway', p.get('FACTYPE') or 'Bike lane', shape(f['geometry'])))
    for f in W['WMPOMultiUsePaths']['features']:
        p = f['properties']
        if not f.get('geometry'): continue
        t = {'CCT': 'Cape Fear Crossing Trail', 'RTSB': 'River to Sea Bikeway', 'CCT & RTSB': 'Cross-City Trail / River to Sea Bikeway'}.get(p.get('TRAIL'))
        rows.append((t or ('Multi-use path - ' + str(p.get('STREET') or '').title()).strip(' -'), 'Multi-use path', shape(f['geometry'])))
    for f in W['WMPO_Trails']['features']:
        p = f['properties']
        if not f.get('geometry') or 'Bicycle' not in str(p.get('Type')): continue
        rows.append((p.get('Trail') or p.get('Location') or 'Trail', 'Trail (' + str(p.get('Type')).lower() + ')', shape(f['geometry'])))
    dump('wilmington_nc_wmpo.json', 'wmpo', rows, S)
    for i, f in enumerate(W['WMPO_Bicycle_Self_Repair_Stations']['features']):
        p = f['properties']; g = f['geometry']['coordinates'] if f.get('geometry') else [p['Long'], p['Lat']]
        P('wmpo', f'fixit{i}', g[1], g[0], rep(S, 'Fixit bike repair station - ' + str(p.get('Location'))))
    ST = 'City of Taneytown MD PIA reply (Parks & Recreation), Dec 2026'
    for nm, la, lo, n in [('Memorial Park', 39.6625003, -77.1833389, 2), ('THS Park', 39.6587626, -77.1698629, 1), ('Roberts Mill Park', 39.6535584, -77.1563372, 1)]:
        for k in range(n): P('taneytownmd', f'rack{nm}{k}', la + k * 0.00005, lo, rack(ST, f'Bike rack - {nm}'))
    for nm, la, lo in [('Memorial Park', 39.6625003, -77.1833389), ('Roberts Mill Park', 39.6535584, -77.1563372)]:
        P('taneytownmd', f'rep{nm}', la - 0.00008, lo, rep(ST, f'Bike repair station with air pump - {nm}', compressed_air='yes'))
    SB = 'Town of Bowdoinham ME reply, Dec 2026'
    P('bowdoinhamme', 'lib', 44.0083545, -69.8999784, rack(SB, 'Bike rack - Bowdoinham Public Library (summer)', seasonal='summer'))
    P('bowdoinhamme', 'mailly', 44.0079672, -69.8954604, rack(SB, 'Bike rack - Mailly Waterfront Park (summer)', seasonal='summer'))
    geo('75 N Main St', 'Hiawassee, GA', 'hiawasseega', rack('City of Hiawassee GA reply, Dec 2026', 'Bike rack - Trailful Outdoor Co'), maxkm=4)
if __name__ == '__main__':
    run(dec17); print('points', len(pts), 'bad', bad); print('added, dup', add_pts.add(pts, 12))
