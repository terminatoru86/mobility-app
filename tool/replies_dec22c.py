"""22 Dec 2026 (evening): plans linked in earlier replies (Avon CT, Lakewood WA, Fort Lupton CO) and the MnDOT statewide bikeway layer behind the Big Stone County map."""
import sys, json, collections, hashlib
if len(sys.argv) < 2: sys.argv.append('x')
from replies_dec22 import *
from replies_dec21 import geo2, P, pts, bad
import replies_dec17 as r17
from shapely.geometry import LineString, MultiLineString, box
from shapely.ops import linemerge, unary_union
from shapely.strtree import STRtree
N = '/tmp/n22/'; DEC = ', Dec 2026'; D = '/mnt/user-data/uploads/Downloads/'
TYPES = {'Off Road Shared-Use Path': 'Shared-use path', 'Off Road Sidepath': 'Sidepath', 'Off Road Mountain Bike': 'Mountain bike trail', 'On Road Paved Shoulder': 'Bikeable shoulder', 'On Road Bicycle Lane': 'Bike lane', 'On Road Sharrows': 'Shared lane (sharrows)', 'Off Road Separated Bicycle Lane': 'Separated bike lane', 'On Road Separated Bicycle Lane': 'Separated bike lane', 'On Road Buffered Bicycle Lane': 'Buffered bike lane', 'On Road Bicycle Boulevard': 'Bicycle boulevard', 'On Road Advisory Bicycle Lane': 'Advisory bike lane', 'Off Road Bicycle-Only Trail': 'Bike trail', 'On Road Shared Bicycle/Bus Lane': 'Shared bike and bus lane', 'Off Road Fat-Tire Bike': 'Fat-tire bike trail'}
def minnesota():
    """Open facilities whose type says bicycles are served; what a Minnesota city already gave us is kept instead."""
    import glob
    have = []
    for f in glob.glob('/home/claude/mob2/data/trails_user/*.json'):
        if f.endswith('minnesota_mndot.json'): continue
        for r in json.load(open(f)):
            for l in r['lines']:
                if 43.4 < l[0] < 49.5 and -97.3 < l[1] < -89.4 and len(l) > 3: have.append(LineString(list(zip(l[1::2], l[::2]))).buffer(.00022))
    T = STRtree(have); print('existing MN lines', len(have))
    blank = lambda v: not v or str(v).strip().lower() in ('unknown', 'none', 'null', 'n/a', '')
    grp = collections.defaultdict(list); skip = 0
    for nm, sy, sh, ft, st, su, org, paths in json.load(open(D + 'mob_mn_bikeways.json')):
        if st != 'Open' or ft not in TYPES: continue
        for p in paths:
            if len(p) < 2: continue
            l = LineString(p)
            i = T.query(l)
            if len(i):
                c = l.difference(unary_union([have[j] for j in i]))
                if c.length < .3 * l.length: skip += 1; continue
            n = next((str(v).strip() for v in (nm, sy, sh) if not blank(v)), None) or (f'{org} bikeway' if not blank(org) else TYPES[ft])
            x, y = l.interpolate(.5, normalized=True).coords[0]
            grp[(n, TYPES[ft], int(x / .15), int(y / .1))].append(l)
    out = []; seen = 0
    for (n, l, cx, cy), ls in sorted(grp.items()):
        u = unary_union([q for q in ls if q.length > 0]); g = linemerge(u) if u.geom_type == 'MultiLineString' else u
        gs = list(g.geoms) if g.geom_type in ('MultiLineString', 'GeometryCollection') else [g]
        gs = [list(q.simplify(.00003).coords) for q in gs if q.geom_type == 'LineString']
        km = sum(r17.km([c[:2] for c in q]) for q in gs)
        if km < .1: continue
        out.append({'id': 'a/' + hashlib.sha1(f'mndot|{n}|{l}|{cx}|{cy}'.encode()).hexdigest()[:12], 'name': n, 'ref': None, 'kind': 'mtb' if 'ountain' in l else 'bicycle', 'network': None, 'operator': None, 'km': round(km, 2), 'tags': {'bike_facility': l}, 'source': 'Minnesota Department of Transportation (Bikeways in Minnesota GIS), Dec 2026', 'url': None, 'lines': [[v for c in q for v in (round(c[1], 5), round(c[0], 5))] for q in gs]})
    json.dump(out, open('/home/claude/mob2/data/trails_user/minnesota_mndot.json', 'w'), separators=(',', ':'))
    print('MN', len(out), 'routes', round(sum(r['km'] for r in out)), 'km; skipped as already given', skip); print(collections.Counter(r['tags']['bike_facility'] for r in out))
def lakewood():
    O = json.load(open(N + 'lw_out.json'))
    dump('lakewood_wa.json', 'lakewoodwa', [(f'Lakewood {k.lower()}', k, LineString(l)) for k, v in O.items() for l in v], 'City of Lakewood WA records reply (Non-Motorized Plan 2023, existing facilities map, georeferenced to streets)' + DEC)
def points():
    S = 'Town of Avon CT records reply (Bicycle and Pedestrian Master Plan maps, georeferenced to streets)' + DEC
    R = [(a, b) for _, a, b in json.load(open(N + 'av_out.json'))]
    m, K1, K0 = 2.8448, 111030, 111320 * math.cos(math.radians(41.79))
    for x, y in ((588, 289), (451, 873)): R.append((41.79 + (284.72 - y) * m / K1, -72.86 + (x - 586.85) * m / K0))
    for i, (a, b) in enumerate(R): P('avonct', str(i), a, b, rack(S, 'Bike rack'))
    geo2('Lancaster Park', 'Fort Lupton, CO', 'fortlupton', rack('City of Fort Lupton CO records reply (Parks and Trails Master Plan; located by name)' + DEC, 'Bike rack - Lancaster Park'), poi=True)
if __name__ == '__main__':
    if 'LINES' in sys.argv: minnesota(); lakewood()
    points(); print('points', len(pts), 'bad', bad)
    if 'ADD' in sys.argv: print('added, dup', add_pts.add(pts, 8))
