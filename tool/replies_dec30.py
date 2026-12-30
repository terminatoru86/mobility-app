"""30 Dec 2026: map layers sent by records offices in the replies of 24-30 December. Existing and open to bicycles only (no sidewalks,
walking-only paths, proposed or private trails). Only stretches the app does not have yet are added.
    python3 -I tool/replies_dec30.py <folder with the unpacked files> [write]"""
import collections, glob, gzip, hashlib, json, math, os, re, sys, urllib.parse, urllib.request, warnings, zipfile
warnings.filterwarnings('ignore')
import geopandas as gpd, pandas as pd
from shapely.geometry import LineString
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); IN = sys.argv[1].rstrip('/') + '/'; W = 'write' in sys.argv
OUT = ROOT + '/data/trails_user/'
SUP, BL, MTB = 'Shared-use path', 'Bike lane', 'Mountain bike trail'
hv = lambda a, b, c, d: math.hypot((a - c) * 110540, (b - d) * 111320 * math.cos(math.radians(a)))
def km(c): return sum(hv(c[i][1], c[i][0], c[i + 1][1], c[i + 1][0]) for i in range(len(c) - 1)) / 1000
def sample(c, st=10):
    o = []
    for (x1, y1), (x2, y2) in zip(c, c[1:]):
        n = max(1, int(hv(y1, x1, y2, x2) / st)); o += [(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n) for i in range(n)]
    return o + [tuple(c[-1])]
class Grid:
    S = .0002
    def __init__(s): s.g = collections.defaultdict(list)
    def add(s, c, tag=None):
        for x, y in sample(c): s.g[(int(x / s.S), int(y / s.S))].append((x, y, tag))
    def near(s, x, y, r):
        i, j = int(x / s.S), int(y / s.S); k = 1 + int(r / 15)
        return [q for a in range(-k, k + 1) for b in range(-k, k + 1) for q in s.g.get((i + a, j + b), ()) if hv(y, x, q[1], q[0]) <= r]
_all = None
def existing(b, skip):
    global _all
    if _all is None:
        _all = []
        for f in glob.glob(ROOT + '/data/trails/trails*.json.gz') + [ROOT + '/data/trails/paths.json.gz']:
            for r in json.load(gzip.open(f)):
                for l in r['lines']:
                    if len(l) >= 4: _all.append((min(l[1::2]), min(l[::2]), max(l[1::2]), max(l[::2]), l, ''))
        for f in glob.glob(OUT + '*.json'):
            for r in json.load(open(f)):
                for l in r['lines']:
                    if len(l) >= 4: _all.append((min(l[1::2]), min(l[::2]), max(l[1::2]), max(l[::2]), l, os.path.basename(f)))
    g = Grid(); n = 0
    for x0, y0, x1, y1, l, f in _all:
        if x1 >= b[0] - .002 and x0 <= b[2] + .002 and y1 >= b[1] - .002 and y0 <= b[3] + .002 and f != skip:
            c = [(l[i + 1], l[i]) for i in range(0, len(l) - 1, 2)]
            if len(c) < 5000: g.add(c); n += 1
    return g, n
def streets(b):
    g = Grid(); st = .03; x = b[0]
    while x < b[2]:
        y = b[1]
        while y < b[3]:
            for lay in (2, 4, 6, 8):
                q = dict(geometry=f'{x},{y},{min(x + st, b[2])},{min(y + st, b[3])}', geometryType='esriGeometryEnvelope', inSR=4326, outSR=4326, outFields='NAME', geometryPrecision=6, f='json')
                for t in range(3):
                    try: r = json.load(urllib.request.urlopen('https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Transportation/MapServer/%d/query?' % lay + urllib.parse.urlencode(q), timeout=60)); break
                    except Exception as e: r = {}
                for z in r.get('features', []):
                    nm = z['attributes'].get('NAME')
                    if nm: [g.add([tuple(p) for p in pt], nm) for pt in z['geometry']['paths'] if len(pt) > 1]
            y += st
        x += st
    return g
def sname(g, c, r=25):
    sm = sample(c, 20); n = collections.Counter()
    for x, y in sm: n.update({q[2] for q in g.near(x, y, r)})
    return n.most_common(1)[0][0] if n and n.most_common(1)[0][1] >= .55 * len(sm) else ''
def split(g, c, r=22):
    """[(street, coords)] of a line without a name: cut where the street under it changes (cross streets of under 80 m are ignored)."""
    sm = sample(c, 10); nm = []
    for i, (x, y) in enumerate(sm):
        a, b = sm[max(0, i - 2)], sm[min(len(sm) - 1, i + 2)]; d = math.atan2(b[1] - a[1], (b[0] - a[0]) * .77); best = (1e9, '')
        near = g.near(x, y, r); by = collections.defaultdict(list)
        for q in near: by[q[2]].append(q)
        for n, q in by.items():
            z = min(hv(y, x, w[1], w[0]) for w in q); far = max(abs((w[0] - x) * .77 * math.cos(d) + (w[1] - y) * math.sin(d)) for w in q)
            best = min(best, (z - (12 if len(q) >= 3 and far > .00012 else 0), n))
        nm.append(best[1])
    runs = []
    for i, n in enumerate(nm):
        if runs and runs[-1][0] == n: runs[-1][2] = i
        else: runs.append([n, i, i])
    out = []
    for n, a, b in runs:
        if out and (b - a < 8 or out[-1][0] == n): out[-1][2] = b
        else: out.append([n, a, b])
    return [(n, sm[a:b + 2]) for n, a, b in out if len(sm[a:b + 2]) > 1]
def parts(g):
    if g is None or g.is_empty: return []
    return [[(p[0], p[1]) for p in q.coords] for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'LineString']
def imp(fn, key, src, rows, town, st=False, r=15):
    """rows = [(name, label, coords)]. Writes only the runs that are not within r metres of a route the app already has."""
    rows = [x for x in rows if len(x[2]) > 1]
    if not rows: return print(fn, 'nothing')
    xs = [p[0] for x in rows for p in x[2]]; ys = [p[1] for x in rows for p in x[2]]; b = (min(xs), min(ys), max(xs), max(ys))
    ex, n = existing(b, fn); sg = streets(b) if st else None; rows = [z for q in rows for z in ([(a, q[1], e) for a, e in split(sg, q[2])] if sg and not q[0] else [q])]; own = Grid(); grp = collections.defaultdict(list); tot = kept = noname = 0
    for nm, lab, c in sorted(rows, key=lambda z: -km(z[2])):
        tot += km(c)
        if not nm: noname += km(c); continue
        sm = sample(c); run = []; me = Grid()
        def flush(run):
            nonlocal kept
            if len(run) > 1 and km(run) >= .06:
                l = LineString(run).simplify(.000008); grp[(nm, lab)].append(list(l.coords)); kept += km(run)
        for x, y in sm:
            if ex.near(x, y, r) or own.near(x, y, r): flush(run); run = []
            else: run.append((x, y))
        flush(run); own.add(c)
    out = []
    for (nm, lab), ls in sorted(grp.items()):
        out.append({'id': 'a/' + hashlib.sha1(f'{key}|{nm}|{lab}'.encode()).hexdigest()[:12], 'name': nm, 'ref': None, 'kind': 'bicycle', 'network': None, 'operator': None, 'km': round(sum(map(km, ls)), 2),
                    'tags': {'bike_facility': lab}, 'source': src, 'url': None, 'lines': [[v for p in l for v in (round(p[1], 5), round(p[0], 5))] for l in ls]})
    print(f'{fn}: received {tot:.1f} km, app lines nearby {n}, no name {noname:.1f} km, ADDED {kept:.1f} km in {len(out)} routes', '|', '; '.join(x['name'] + ' ' + str(x['km']) for x in sorted(out, key=lambda z: -z['km'])[:9]))
    if W and out: json.dump(out, open(OUT + fn, 'w'), separators=(',', ':'))
PTS = []
def point(lat, lon, tags): PTS.append((lat, lon, tags))
def addpts():
    P = ROOT + '/data/user_official.json'; u = json.load(open(P)); g = collections.defaultdict(list)
    G = lambda a, o: (int(a / .0003), int(o / .0003))
    for f in (u, json.load(open(ROOT + '/data/city_pts.json'))):
        for r in f: g[G(r[1], r[2])].append((r[1], r[2], r[3].get('amenity')))
    n = collections.Counter(); d = collections.Counter()
    for a, o, t in PTS:
        i, j = G(a, o); q = t['amenity']; s = t['source'][:40]
        if any(z[2] == q and hv(a, o, z[0], z[1]) <= 10 for x in (-1, 0, 1) for y in (-1, 0, 1) for z in g.get((i + x, j + y), ())): d[s] += 1; continue
        u.append(['usr/' + hashlib.sha1(f'{a:.6f},{o:.6f},{q}'.encode()).hexdigest()[:10], round(a, 6), round(o, 6), t]); g[(i, j)].append((a, o, q)); n[s] += 1
    print('POINTS added', dict(n), 'already there / same spot', dict(d))
    if W: json.dump(u, open(P, 'w'), separators=(',', ':'), ensure_ascii=False)
def R(p, **k): return gpd.read_file(glob.glob(IN + p, recursive=True)[0], **k).to_crs(4326)
V = lambda v: '' if v is None or v != v else re.sub(r'\s+', ' ', str(v)).strip()
def T(s):
    s = s.title() if s.isupper() else s
    return re.sub(r"(\d)(St|Nd|Rd|Th)\b", lambda m: m[1] + m[2].lower(), s).replace("'S", "'s")
def rack(lat, lon, name, op, src, kind='bicycle_parking'):
    t = {'amenity': kind}; 
    if kind == 'bicycle_parking': t['bicycle_parking'] = 'stands'
    t.update(name=name, operator=op, access='yes', source=src); point(lat, lon, t)
# --- Cape May County NJ
d = R('549*/**/CMC_Bike_Trails.shp'); S = 'Cape May County NJ records reply #549-2026 (bike paths and trails GIS), Dec 2026'; rows = []
for _, r in d.iterrows():
    t, n = V(r.Type), V(r.Descriptio)
    if t not in ('Bicycle Lanes and Paths', 'Multi Use Paths') or re.search(r'zoo|walking (trail|path)s? (at|in|through)|basketball|sports complex|recreation center|complex', n, re.I): continue
    lab = BL if t[0] == 'B' else SUP; n = {'Bike Lane on Cape May - Lewes Ferry Approach Road': 'Lewes Ferry Approach Road'}.get(n, n)
    if 'Somers Point' in n: n = 'Ocean City Causeway (Route 52)'
    n = re.sub(r'^Bike Lane (and Walking Path )?([Oo]n|from) ', '', n); n = re.sub(r'^Multi Use Path (at|along) ', '', n); n = re.sub(r'\s*\(.*$| - .*$', '', n).strip()
    if lab == BL and not re.search('bike lane', V(r.Descriptio), re.I): lab = SUP
    rows += [(f"{n}, {V(r.Munic)}", lab, c) for c in parts(r.geometry)]
imp('cape_may_county_nj_bike.json', 'capemayconj', S, rows, 'Cape May')
# --- Cole County MO / Jefferson City
S = 'Cole County MO Sunshine reply (bike routes, greenway and trails GIS), Dec 2026'; rows = []
d = R('BikeRoutes-Trails/Greenway.shp')
for _, r in d[d.Developed == 'Existing'].iterrows():
    n = V(r.LOCATION); n = 'Jefferson City Greenway'; rows += [(n, SUP, c) for c in parts(r.geometry)]
d = R('BikeRoutes-Trails/Trails.shp')
for _, r in d[d.Use_ == 'Foot/Bike'].iterrows():
    n, p = V(r.Trail_Name), V(r.Park); n = (f'{p} trail' if not n or n in p else f'{n}, {p}') if n != 'Katy Trail' else n
    n = re.sub(r'^E\. Miller, E\. Miller$|^E\. Miller trail$', 'East Miller Park trail', n); n = {'McKay trail': 'McKay Park trail', 'Memorial trail': 'Memorial Park trail'}.get(n, n)
    rows += [(n, {'Natural': 'Unpaved multi-use trail', 'Chat': 'Gravel trail'}.get(V(r.Surface), 'Paved trail'), c) for c in parts(r.geometry)]
imp('cole_county_mo_bike.json', 'colecountymo', S, rows, 'Jefferson City')
d = R('BikeRoutes-Trails/Bike_Routes.shp'); imp('cole_county_mo_bike_routes.json', 'colecountymor', S, [('Jefferson City bike route', 'Bike route (on road)', c) for g in d.geometry for c in parts(g)], '')
# --- Colleyville TX, Sharon MA
d = R('Bike_Route/Bike_Route.shp'); imp('colleyville_tx_bike.json', 'colleyvilletx', 'City of Colleyville TX records reply (bike route GIS), Dec 2026', [('', 'Bike route', c) for g in d.geometry for c in parts(g)], '', st=True)
d = R('Bike_Routes/Bike_Routes.shp'); d = d[d.geometry.notna()]
imp('sharon_ma_bike.json', 'sharonma', 'Town of Sharon MA records reply (bike routes: bike lanes or wide shoulders), Dec 2026', [(T(V(r.STREETNAME)), 'Bike route (lane or wide shoulder)' + (', heavy traffic' if V(r.Level) == 'Dangerous' else ''), c) for _, r in d.iterrows() for c in parts(r.geometry)], '', st=True)
# --- Glastonbury CT
S = 'Town of Glastonbury CT records reply (bicycle GIS), Dec 2026'; G = 'MOBIlity/MOBIlity/'; rows = []
for _, r in R(G + 'PutnamBridgeTrailConnector.shp').iterrows(): rows += [('Putnam Bridge - Salmon Brook Trail Connector', SUP, c) for c in parts(r.geometry)]
for _, r in R(G + 'TownBikeRoutes.shp').iterrows(): rows += [('Glastonbury ' + V(r.ROUTETYPE).lower(), 'Existing bikeway' if 'Existing' in V(r.ROUTETYPE) else 'Bike route (on road)', c) for c in parts(r.geometry)]
for _, r in R(G + 'MTBikeRoutes.shp').iterrows(): rows += [('Addison Bog and Woodlands trail', MTB, c) for c in parts(r.geometry)]
for _, r in R(G + 'BikeRoutes.shp').iterrows(): rows += [(T(V(r.Layer)).replace('*', '-') + ' (Glastonbury ride)', 'Bike route (on road), ' + V(r.Difficulty).lower(), c) for c in parts(r.geometry)]
imp('glastonbury_ct_bike.json', 'glastonburyct', S, rows, '')
for _, r in R(G + 'BikeRackLocation.shp').iterrows():
    if 'Repair Station' in V(r.Facility): rack(r.geometry.y, r.geometry.x, 'Bike repair station, ' + re.sub(r'[ ,&-]*(Bike )?Repair Station[ ,&-]*', ' ', V(r.Facility)).strip(), 'Town of Glastonbury', S, 'bicycle_repair_station')
    rack(r.geometry.y, r.geometry.x, 'Bike rack, ' + V(r.Facility), 'Town of Glastonbury' if re.search('Municipal|Recreational', V(r.Category)) else V(r.Facility), S)
# --- Chatham IL
d = R('VOC*/**/VOC Bike Lanes.shp'); imp('chatham_il_bike.json', 'chathamil', 'Village of Chatham IL FOIA reply (bike lanes GIS), Dec 2026', [('', BL, c) for g in d.geometry for c in parts(g)], '', st=True)
# --- St. Joseph MI
S = 'City of St. Joseph MI FOIA reply 26-F-71 (bike paths GIS), Dec 2026'; rows = []
for f, l in (('MultiusePath', SUP), ('bikeLane', BL), ('nonMotorizedPath', 'Non-motorized path')):
    for _, r in R('archive__21_/**/' + f + '.shp').iterrows():
        n = V(r.get('Street')) or V(r.get('Name')); rows += [(n if n != 'Non-Motorized Path' else '', l, c) for c in parts(r.geometry)]
imp('st_joseph_mi_bike.json', 'stjosephmi', S, rows, '', st=True)
# --- Orem UT
S = 'City of Orem UT GRAMA reply (bike lane GIS), Dec 2026'; d = R('archive__23_/**/Bikelanes.shp')
fix = {'Reasearch Way': 'Research Way', 'Main S': 'Main Street', 'Skyline D': 'Skyline Drive', 'Orem Blvd': 'Orem Boulevard'}
imp('orem_ut_bike_lanes.json', 'oremut', S, [(fix.get(V(r.LOCATION), V(r.LOCATION)), BL, c) for _, r in d.iterrows() if V(r.LOCATION) for c in parts(r.geometry)], '', r=22)
for _, r in R('archive__23_/**/OremBikeRacksInParks.shp').iterrows():
    n = V(r.PARK); rack(r.geometry.y, r.geometry.x, 'Bike rack, ' + (n if 'Trailhead' in n else n + ' Park'), 'City of Orem', 'City of Orem UT GRAMA reply (bike racks in parks GIS), Dec 2026')
# --- Dorchester County MD
S = 'Dorchester County MD public information reply (bike paths and trails GIS), Dec 2026'
d = R('archive__25_/**/Bike Paths.shp'); imp('dorchester_county_md_rides.json', 'dorchestermd', S, [(V(r.RIDENAME), 'Bike route (on road)', c) for _, r in d.iterrows() if 'Ironman' not in V(r.RIDENAME) for c in parts(r.geometry)], '')
d = R('archive__25_/**/Trails.shp'); 0 and print(d[~d.MERGE_SRC.eq('DNR_WaterTrails')][['Name', 'Status', 'Surface', 'MERGE_SRC', 'Additional']].to_string()[:3000])
imp('dorchester_county_md_trails.json', 'dorchestermdt', S, [(V(r.Name), 'Paved trail', c) for _, r in d[(d.Status == 'Existing')].iterrows() if not re.search('pier|garden|tubman', V(r.Name), re.I) for c in parts(r.geometry)], '')
# --- Lehi UT
S = 'Lehi City UT GRAMA reply (existing bike facilities, 18 Dec 2026)'; d = R('archive__26_/Existing*/*.shp')
print(d.PrimaryUse.value_counts().to_dict(), d.Ownership.value_counts().head(12).to_dict())
LL = {'Shared Use Path': SUP, 'Sidepath': 'Side path', 'Park Trail': 'Park path open to bicycles', 'Buffered Bike Lane': 'Buffered bike lane', 'Bike Lane': BL, 'Protected Bike Lane': 'Protected bike lane', 'Marked Shared Roadway': 'Shared lane', 'Single Track Trail': MTB}
imp('lehi_ut_bike.json', 'lehiut', S, [(T(V(r.Name)), LL[r.Type], c) for _, r in d.iterrows() if r.Type in LL and not re.search('HOA|Private|LLC', V(r.Ownership)) for c in parts(r.geometry)], '', st=True)
for n, a, o in (('Historic Rail Trail, Shadow Ridge Park', 40.44911927, -111.89726625), ('Murdock Canal Trail, Bull River', 40.43185463, -111.87334691)): rack(a, o, 'Bike repair station, ' + n, 'Lehi City', 'Lehi City UT GRAMA reply (bike repair stations), Dec 2026', 'bicycle_repair_station')
# --- Thornton CO
S = 'City of Thornton CO records reply (trails and bike lanes GIS), Dec 2026'; g = glob.glob(IN + 'archive__22_/**/GISData.gdb', recursive=True)[-1]
b = gpd.read_file(g, layer='Bike_Lanes').to_crs(4326); t = gpd.read_file(g, layer='Trails').to_crs(4326)
rows = [(re.sub(r' (Bike Lane|Bke Lane|Shared Lane|Bl)$', '', T(V(r.NAME)), flags=re.I), 'Shared lane' if 'SHARED' in V(r.NAME).upper() else BL, c) for _, r in b[b.STATUS == 'EXIST'].iterrows() for c in parts(r.geometry)]
for _, r in t[(t.STATUS == 'EXIST') & t.TYPE.isin(['LOC', 'REG', 'LOCOUT', 'REGOUT'])].iterrows():
    n = V(r.NAME)
    if n and re.search(r'TRAIL|GREENWAY', n) and r.SUBTYPE not in ('STEP', 'DOCK', 'SHLD', 'XING') and not 0 < r.WIDTH < 8: rows += [(T(n), 'Unpaved multi-use trail' if r.SURFACE in ('SOFT', 'DIRT') else 'Multi-use trail', c) for c in parts(r.geometry)]
imp('thornton_co_bike.json', 'thorntonco', S, rows, '')
for _, r in gpd.read_file(g, layer='Bike_Racks').to_crs(4326).iterrows(): q = r.geometry if r.geometry.geom_type == 'Point' else r.geometry.geoms[0]; rack(q.y, q.x, 'Bike rack, ' + T(V(r.Location)), 'City of Thornton', 'City of Thornton CO records reply (bike racks GIS), Dec 2026')
# --- Oakland County MI
OT = [('Polly Ann Trail', 'Polly Ann'), ('Michigan Air Line Trail', 'Michigan Air'), ('Huron Valley Trail', 'Huron Valley'), ('Clinton River Trail', 'Clinton River'), ('Paint Creek Trail', 'Paint Creek'), ('West Bloomfield Trail', 'West Bloomfield')]
import functools
@functools.lru_cache
def oak():
    o = []
    for f in glob.glob(ROOT + '/data/trails/trails*.json.gz') + [ROOT + '/data/trails/paths.json.gz']:
        for r in json.load(gzip.open(f)):
            for t, k in OT:
                if k in (r.get('name') or ''): o += [(t, l[i], l[i + 1]) for l in r['lines'] if 42.3 < l[0] < 43 and -83.8 < l[1] < -83 for i in range(0, len(l) - 1, 2)]
    return o
for _, r in R('archive__29_/BikeRackRepair.shp').iterrows():
    if V(r.Status) != 'Existing': continue
    rep, w, y, x = 'Repair' in r.Feature, V(r.Location), r.geometry.y, r.geometry.x
    if not w: q = min(((hv(y, x, a, b), t) for t, a, b in oak()), default=(9e9, '')); w = q[1] if q[0] < 120 else 'Oakland County'
    rack(y, x, ('Bike repair station, ' if rep else 'Bike rack, ') + w, w, 'Oakland County MI FOIA reply (bike racks and repair stations GIS), Dec 2026', 'bicycle_repair_station' if rep else 'bicycle_parking')
# --- KMZ: Negaunee Township MI, Biddeford ME
def kml(p):
    z = zipfile.ZipFile(glob.glob(IN + p)[0]) if not p.startswith('/') else zipfile.ZipFile(p); x = z.read([n for n in z.namelist() if n.endswith('.kml')][0]).decode('utf8', 'ignore')
    return [[tuple(map(float, q.split(',')[:2])) for q in m.split()] for m in re.findall(r'<LineString>.*?<coordinates>(.*?)</coordinates>', x, re.S)]
imp('biddeford_me_bike.json', 'biddefordme', 'City of Biddeford ME FOAA reply (bike lane KMZ), Dec 2026', [('Pool Street', BL, c) for c in kml('/mnt/user-data/uploads/Downloads/Pavement_Marking_Lines.kmz')], '')
imp('negaunee_township_mi_trails.json', 'negauneemi', 'Negaunee Township MI FOIA reply (recreation trails KMZ), Dec 2026', [(n, 'Trail', c) for n, f in (('Kivela Recreation Trail', 'Kivela_Trails.kmz'), ('Community Center Recreation Trail', 'Community_Center_Trails.kmz')) for c in kml('archive__24_/' + f)], '')
addpts()
