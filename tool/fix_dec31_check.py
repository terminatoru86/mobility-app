"""31 Dec 2026, after the independent check of the day's data: walking paths out, streets of different towns split, names cleaned.   python3 tool/fix_dec31_check.py"""
import json, re, math, os, hashlib
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); T = 'data/trails_user/'
def km(ls): return sum(math.hypot((a[i] - a[i + 2]) * 110.54, (a[i + 1] - a[i + 3]) * 111.32 * math.cos(math.radians(a[i]))) for a in map(flat, ls) for i in range(0, len(a) - 3, 2))
def flat(l): return l if l and not isinstance(l[0], list) else [c for p in l for c in p]
def load(f): return json.load(open(T + f))
def save(f, d): json.dump(d, open(T + f, 'w'), ensure_ascii=False, separators=(',', ':'))
# trails of the SW Pennsylvania layer known to be open to bicycles; the layer itself does not say who may use a path
OK = re.compile(r"Alameda Park Multi|Armstrong Trail|Butler-Freeport|Cherrington Bikeway|Coal & Coke|Connoquenessing Valley Heritage|Five Star|Funk Bikeway|Ghost Town|Great Allegheny|Greene River|Harmony Trail|Indian Creek Valley|Montour|National Pike|Nine Mile Run|North Park Community|Ohio River Greenway|Carrie Fur|Roaring Run|Rock Furnace|Sheepskin|Summit Station Community Bike|Three Rivers Heritage|West Penn Trail|Westmoreland Heritage|Coal and Coke")
LONG = re.compile(r'Trail|Greenway|Passage|Ride|Route \d|Bicycle Route|Heritage|Prosperity|Cruise|Roundabout|Monongahela')
BAD = re.compile(r"^(Parking Lot|Lexington Lot|Red|Campbell|Neighborway|Paved Multi-Use Trail|Trail)$|Proposed County Pathway|Alliance Road Sidewalk|Vado Walking|use sidewalks|Chehalis River Bridge Ped|Pedestrian Bridge Connecting|Emergency Access Road|^Access ")
FIX = [('Herrron', 'Herron'), ('Playgrouind', 'Playground'), ('Carrie Furance', 'Carrie Furnace'), ('Maintanence', 'Maintenance'), ('Grinkgo', 'Ginkgo'), ('286h', '286th'), ('Dowtown', 'Downtown'), ('BiPass', 'Bypass'), ('10 th', '10th'), ('Blvd,/NM136', 'Blvd / NM 136'), ('Colorado Bikeway / Dld Segment', 'Colorado Bikeway'), ('Colorado Bikeway / Big Five Segment', 'Colorado Bikeway'), ('Phase 1 Proposed Trail ITC/White Lake Township', 'ITC Trail, White Lake Township'), ('Guintoli', 'Giuntoli')]
def split(r, far=3.0):
    L = r['lines']; P = [flat(l) for l in L]; g = list(range(len(L)))
    def near(a, b):
        return any(math.hypot((a[i] - b[j]) * 110.54, (a[i + 1] - b[j + 1]) * 84) < far for i in range(0, len(a) - 1, 2) for j in range(0, len(b) - 1, 2))
    def root(i):
        while g[i] != i: i = g[i]
        return i
    for i in range(len(L)):
        for j in range(i): 
            if root(i) != root(j) and near(P[i], P[j]): g[root(i)] = root(j)
    C = {}
    for i in range(len(L)): C.setdefault(root(i), []).append(L[i])
    return list(C.values())
import glob, subprocess
new = subprocess.check_output(['git', 'diff', '--name-only', '--diff-filter=A', '97d1eff', 'HEAD', '--', T]).decode().split()
for p in new:
    f = p.split('/')[-1]; D = load(f); out = []; gone = []; ns = 0
    for r in D:
        n = r['name']
        if BAD.search(n) or f == 'spc_pa_links.json' and r['tags'].get('bike_facility') == 'Shared-use path' and not OK.search(n): gone.append(n); continue
        for a, b in FIX: n = n.replace(a, b)
        if f == 'roseville_ca_links.json':
            if r['tags'].get('bike_facility') == 'Bike lane': n = re.sub(r' Lane$', ' bike lane', n)
            if r['tags'].get('bike_facility') == 'Bike route': n = re.sub(r' Route$', ' bike route', n)
        r['name'] = n
        G = split(r) if f in ('spc_pa_links.json', 'oakland_county_mi_trails_links.json') and not (r['km'] > 8 or OK.search(n) and 'spc' in f) else [r['lines']]
        for i, ls in enumerate(G):
            q = dict(r, lines=ls)
            if i: q['id'] = 'a/' + hashlib.md5((r['id'] + str(i)).encode()).hexdigest()[:12]; ns += 1
            if len(G) > 1: q['km'] = round(km(ls), 2)
            out.append(q)
    if gone or ns or out != load(f): save(f, out); print(f, len(D), '->', len(out), 'removed', len(gone), 'split', ns, gone[:6] if 'spc' not in f else '')
# points
p = 'data/user_official.json'; U = json.load(open(p)); o = []
TY = [(' Hayden Pw', ' Hayden Pkwy'), ('Roseville Pw', 'Roseville Pkwy'), (' & AT ', ' at '), (' & OPP ', ' opposite '), ('1675 E Of NE', '1675 NE'), ('N and 18th (east side) Streets', 'N and 18th Streets, east side'), (', @ Starbucks', ', Starbucks'), ('Townshp', 'Township')]
for r in U:
    if r[0] == 'usr/bcf61a4765': continue
    n = r[3].get('name')
    if n and 'records' in str(r[3].get('source')) + 'records':
        m = n
        for a, b in TY: m = m.replace(a, b)
        if m.startswith('Bike loop, bus stop'): m = re.sub(r'\bBl\b', 'Blvd', re.sub(r'\bWy\b', 'Way', m))
        if r[0] in ('usr/0827ce2cc3', 'usr/7e662081ba', 'usr/ab64fe1002', 'usr/a117ba6cb0', 'usr/0dd2a24e4c'): m = re.sub(r' (Hist|Note|Max)$', '', m)
        if m != n: r[3]['name'] = m; print(n, '->', m)
    if r[0] in ('usr/88775c33c3', 'usr/a302e265a2'): r[3]['access'] = 'private'; r[3]['note'] = 'School rack, for students'
    if r[0] == 'usr/93092714e3': r[1], r[2] = 45.4189, -122.49914; r[3].pop('addr:postcode', None)
    if r[0] == 'usr/13d05923f2': r[3]['note'] = 'Position approximate, not confirmed'
    o.append(r)
json.dump(o, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print(len(U), len(o))
p = 'data/ride_parks_own.json'; D = json.load(open(p))
for r in D['places']:
    if 'BMX track' in r[3]['name']: r[3]['ride'] = 'BMX track'
    elif 'Bike & Skate' in r[3]['name']: r[3]['ride'] = 'Skatepark'
json.dump(D, open(p, 'w'), ensure_ascii=False, indent=1)
# the source list of the regional layers too, so that a rerun does not bring them back
p = 'tool/spc_oakland_routes.json'; S = json.load(open(p)); S = [r for r in S if not BAD.search(r[1]) and not (r[0] == 'SPC' and r[2] == 'Shared-use path' and not OK.search(r[1]))]; json.dump(S, open(p, 'w'), separators=(',', ':'))
