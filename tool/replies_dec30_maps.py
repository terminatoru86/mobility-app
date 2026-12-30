"""30 Dec 2026: places and routes read off maps sent as pictures or PDFs, laid over the street map:
St. Joseph MI rack map (picture, fitted on Census street crossings), Quincy Park District aerial pins, Peosta IA and Sullivan IL PDF maps (coordinates inside the PDF).
    python3 -I tool/replies_dec30_maps.py <folder with the unpacked files> [write]"""
import sys, os, json, math, collections, urllib.request, urllib.parse, time
sys.argv = [sys.argv[0]] + sys.argv[1:]; IN = sys.argv[1].rstrip('/') + '/'; W = 'write' in sys.argv
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'replies_dec30.py')).read().split('# --- Cape May County NJ')[0]; exec(src)
import numpy as np, pymupdf
D = '/mnt/user-data/uploads/Downloads/'
def roads(b, pat):
    o = []
    for lay in (2, 4, 6, 8):
        q = dict(geometry=','.join(map(str, b)), geometryType='esriGeometryEnvelope', inSR=4326, outSR=4326, outFields='NAME', where=f"NAME LIKE '{pat}%'", geometryPrecision=6, f='json')
        r = json.load(urllib.request.urlopen('https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Transportation/MapServer/%d/query?' % lay + urllib.parse.urlencode(q), timeout=60))
        o += [LineString(p) for z in r.get('features', []) for p in z['geometry']['paths'] if len(p) > 1]
    return o
def cross(b, p, q):
    from shapely.ops import unary_union
    A, B = unary_union(roads(b, p)), unary_union(roads(b, q))
    if A.is_empty or B.is_empty: return None
    i = A.intersection(B); 
    if i.is_empty:
        from shapely.ops import nearest_points
        a, c = nearest_points(A, B); return (a.x, a.y) if hv(a.y, a.x, c.y, c.x) < 25 else None
    c = i.centroid; return c.x, c.y
# --- St. Joseph MI
b = (-86.51, 42.08, -86.46, 42.125); CP = [((895, 1115), 'Columbia', 'Niles'), ((1186, 584), 'Michigan', 'Langley'), ((1094, 191), 'Port', 'Main'), ((893, 1012), 'Van Brunt', 'Niles'), ((1035, 1012), 'Van Brunt', 'Morrison'), ((908, 632), 'Wolcott', 'Niles'), ((910, 541), 'Harrison', 'Niles'), ((953, 372), 'Pearl', 'Main'), ((890, 1077), 'Botham', 'Niles'), ((1045, 632), 'Wolcott', 'Morton')]
P, Q = [], []
for px, s, t in CP:
    c = cross(b, s, t)
    if c: P.append(px); Q.append(c)
    else: print('no crossing', s, t)
k = math.cos(math.radians(42.1)); P = np.array(P, float); Q = np.array(Q); X = np.c_[Q[:, 0] * k, Q[:, 1]]
def fit(P, X):   # shift + scale + turn; the picture has north up
    A = np.r_[np.c_[P[:, 0], P[:, 1], np.ones(len(P)), np.zeros(len(P))], np.c_[-P[:, 1], P[:, 0], np.zeros(len(P)), np.ones(len(P))]]; return np.linalg.lstsq(A, np.r_[X[:, 0], X[:, 1]], rcond=None)[0]
use = list(range(len(P)))
while True:
    a, s, tx, ty = fit(P[use], X[use]); f = lambda x, y: (a * x + s * y + tx, -a * y + s * x + ty); res = [math.hypot(*(np.array(f(*P[i])) - X[i])) * 111000 for i in use]
    if max(res) > 25 and len(use) > 4: print('drop', CP[use[int(np.argmax(res))]], round(max(res))); use.pop(int(np.argmax(res)))
    else: break
print('St. Joseph fit', len(use), 'crossings, worst error', round(max(res), 1), 'm')
crop = lambda x, y: (650 + x / 2, 100 + y / 2)
for x, y in [(924.8, 221.6), crop(745, 250), crop(703, 305), crop(663, 375), crop(577, 423), crop(788, 385), (784.9, 389.4), (1136.1, 515.4), (740.2, 918.3), (970.4, 922.2)]:
    u, v = f(x, y); rack(v, u / k, 'Bike rack, St. Joseph', 'City of St. Joseph', 'City of St. Joseph MI FOIA reply 26-F-71 (bike rack map), Dec 2026'); print('  rack', round(v, 5), round(u / k, 5))
# --- Quincy IL (aerial pictures with pins)
S = 'Quincy Park District IL records reply (bike rack map pins and addresses), Dec 2026'
def J(u):
    time.sleep(1.1); return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'MOBIlity-app/1.0'}), timeout=40))
def park(q, fx, fy, n, kind='bicycle_parking'):
    r = J('https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode(dict(q=q, format='json', limit=1)))
    if not r: return print('  not found', q)
    s, n2, w, e = map(float, r[0]['boundingbox']); la, lo = n2 - (n2 - s) * fy, w + (e - w) * fx; print('  ', n, round(la, 5), round(lo, 5), r[0]['display_name'][:60], round(hv(s, w, n2, e)), 'm across'); rack(la, lo, n, 'Quincy Park District', S, kind)
def addr(q, n, dx=0, dy=0):
    r = J('https://geocoding.geo.census.gov/geocoder/locations/onelineaddress?' + urllib.parse.urlencode(dict(address=q + ', Quincy, IL', benchmark=4, format='json')))['result']['addressMatches']
    if not r or r[0]['matchedAddress'].split()[:2] != q.upper().split()[:2]: return print('  no address', q, r and r[0]['matchedAddress'])
    c = r[0]['coordinates']; la, lo = c['y'] + dy / 110540, c['x'] + dx / 85300; print('  ', n, round(la, 5), round(lo, 5), r[0]['matchedAddress']); rack(la, lo, n, 'Quincy Park District', S)
park('Washington Park, Quincy, IL', .70, .15, 'Bike rack, Washington Park'); park('Madison Park, Quincy, IL', .40, .87, 'Bike rack, Madison Park')
for q, n, dx in (('2161 N 12th St', 'Bike rack, Bill Klingner Trail at 12th St', -35), ('2247 N 5th St', 'Bike rack, Bill Klingner Trail at 5th St', -10), ('1500 S 5th St', 'Bike rack, Indian Mounds Pool', 0), ('201 N Front St', 'Bike rack, Clat Adams Park', 0)): addr(q, n, dx)
rack(39.9298, -91.4152, 'Bike rack, Edgewater Park', 'Quincy Park District', S)   # pin in the middle of the park
# --- PDF maps with coordinates inside
def pdf(path, box, gpts, lpts, want):
    p = pymupdf.open(path)[0]; H = p.rect.height; x0, y0, x1, y1 = box; g = np.array(gpts).reshape(-1, 2); l = np.array(lpts, float).reshape(-1, 2)
    A = np.c_[l, l[:, 0] * l[:, 1], np.ones(len(l))]; ca = np.linalg.lstsq(A, g, rcond=None)[0]; out = collections.defaultdict(list)
    for z in p.get_drawings():
        lab = want(tuple(round(v, 2) for v in z.get('color') or ()), round(z.get('width') or 0, 1), (z.get('dashes') or '[] 0'))
        if not lab: continue
        cur = []
        def pt(q): u, v = (q.x - x0) / (x1 - x0), ((H - q.y) - y0) / (y1 - y0); la, lo = np.array([u, v, u * v, 1]) @ ca; return lo, la
        for it in z['items']:
            Z = [it[1], it[2]] if it[0] == 'l' else [it[1], it[4]] if it[0] == 'c' else []
            if not Z: continue
            if any(not (x0 - 3 <= q.x <= x1 + 3 and y0 - 3 <= H - q.y <= y1 + 3) for q in Z):
                if len(cur) > 1: out[lab].append(cur)
                cur = []; continue   # drawn past the edge of the printed map
            Z = [pt(q) for q in Z]
            if cur and abs(cur[-1][0] - Z[0][0]) + abs(cur[-1][1] - Z[0][1]) < 1e-6: cur += Z[1:]
            else:
                if len(cur) > 1: out[lab].append(cur)
                cur = Z
        if len(cur) > 1: out[lab].append(cur)
    return out
y = (1.0, 1.0, .45); a = pdf(glob.glob(IN + 'archive__33_/*In Town.pdf')[0], (20, 23, 591, 703), [39.58472, -88.62281, 39.61134, -88.62292, 39.61141, -88.59406, 39.58479, -88.59396], [0, 0, 0, 1, 1, 1, 1, 0], lambda c, w, d: c == y and w > 3 and 'r')
c2 = pdf(glob.glob(IN + 'archive__33_/*Country.pdf')[0], (8, 15, 786, 539), [39.5612, -88.646, 39.59017, -88.64613, 39.59031, -88.59053, 39.56134, -88.59043], [0, 0, 0, 1, 1, 1, 1, 0], lambda c, w, d: c == (.98, .2, .07) and w > 2 and 'r')
imp('sullivan_il_rotary_route.json', 'sullivanil', 'City of Sullivan IL FOIA reply (Rotary Bike Route maps), Dec 2026', [('Sullivan Rotary Bike Route', 'Bike route (on road)', l) for l in a['r'] + c2['r']], '')
st = collections.Counter((tuple(round(v, 2) for v in z.get('color') or ()), round(z.get('width') or 0, 1), z.get('dashes')) for z in pymupdf.open(D + 'Peosta Trail Map 11.20.2026.pdf')[0].get_drawings() if (z.get('width') or 0) > 4)
pe = pdf(D + 'Peosta Trail Map 11.20.2026.pdf', (19.04, 18, 2575.04, 1710), [42.4641, -90.8771, 42.43454, -90.87764, 42.43392, -90.81738, 42.46347, -90.81681], [0, 1, 0, 0, 1, 0, 1, 1], lambda c, w, d: w > 5 and len(c) == 3 and d.startswith('[]') and (SUP if c[1] > .55 and c[0] < .4 and c[2] < .3 else 'Paved shoulder' if c[2] > .9 and c[0] < .6 else None))
S = 'City of Peosta IA records reply (trail map 20 Nov 2026, existing only), Dec 2026'
imp('peosta_ia_trails.json', 'peostaia', S, [('Peosta multi-use trail', SUP, l) for l in pe[SUP] if km(l) > .06], '')
imp('peosta_ia_shoulder.json', 'peostaias', S, [('', 'Paved shoulder', l) for l in pe['Paved shoulder'] if km(l) > .06], '', st=True)
addpts()
