"""22 Dec 2026: second round of corrections after the second inspection. Edits the published files only; imports no other script."""
import json, math, re, collections
from shapely.geometry import LineString
U = '/home/claude/mob2/data/trails_user/'
rd = lambda f: json.load(open(U + f + '.json'))
kmf = lambda l: sum(math.hypot((b[1] - a[1]) * 111.32 * math.cos(math.radians(a[0])), (b[0] - a[0]) * 110.57) for a, b in zip(zip(l[::2], l[1::2]), zip(l[2::2], l[3::2])))
tot = lambda d: sum(kmf(l) for r in d for l in r['lines'])
def wr(f, d, a):
    for r in d: r['km'] = round(sum(map(kmf, r['lines'])), 2)
    d = [r for r in d if r['lines']]; json.dump(d, open(U + f + '.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(f, round(a, 2), '->', round(tot(d), 2))
def drop(f, bad):
    d = rd(f); a = tot(d)
    for r in d: r['lines'] = [l for l in r['lines'] if not bad(r, l)]
    wr(f, d, a)
class Grid:
    def __init__(s): s.c = collections.defaultdict(list)
    @staticmethod
    def pts(l, step):
        g = LineString(list(zip(l[1::2], l[::2]))); n = max(3, int(g.length / step)); return [(p.x, p.y) for p in (g.interpolate(i / n, normalized=True) for i in range(n + 1))]
    def add(s, l):
        for x, y in s.pts(l, .00008): s.c[(int(x / .0002), int(y / .0002))].append((x, y))
    def cover(s, l, r=.00011):
        P = s.pts(l, .0002); h = 0
        for x, y in P:
            a, b = int(x / .0002), int(y / .0002); k = math.cos(math.radians(y)); h += any(((x - u) * k) ** 2 + (y - v) ** 2 < r * r for i in (-1, 0, 1) for j in (-1, 0, 1) for u, v in s.c.get((a + i, b + j), ()))
        return h / len(P)
def grid(L):
    g = Grid(); [g.add(l) for l in L if len(l) > 3]; return g
LAY = json.load(open('/mnt/user-data/uploads/Downloads/mob_lay1.json'))
def src(k, test): return [[v for c in p for v in (c[1], c[0])] for x in LAY if k in x['u'] for a, g in x['F'] if test(a) for p in g or [] if len(p) > 1]
S = lambda a, k: str(a.get(k) or '').strip()
def like(k, test):
    g = grid(src(k, test)); return lambda r, l: g.cover(l, .00004) > .95
prop = like('Loveland', lambda a: 'Proposed' in json.dumps(a)) if any('Loveland' in x['u'] for x in LAY) else None
if prop is None:
    ks = {x['u'] for x in LAY if any('Proposed' in json.dumps(a) for a, g in x['F'][:4000]) and 'RecTrail' in x['u']}; print('loveland layers', ks); prop = like(next(iter(ks)), lambda a: 'Proposed' in json.dumps(a)) if ks else None
near = lambda pts: (lambda r, l: any(abs(l[i] - p[0]) < .0004 and abs(l[i + 1] - p[1]) < .0004 for p in pts for i in range(0, len(l), 2)) and 'ecreation' in (r['name'] or ''))
drop('loveland_co', prop or near([(40.4091, -105.0682), (40.3986, -105.0732)]))
drop('salem_or', lambda r, l: re.search(r'\b(future|proposed|planned)\b', r['name'] or '', re.I))
drop('iron_belle_biking_mi', like('Iron_Belle_Trail/FeatureServer/0', lambda a: 'need some new sidewalk' in json.dumps(a) or S(a, 'phase') == 'Planning' and 'sidewalk' in S(a, 'descriptio').lower()))
PUB = re.compile(r'city of|county|metro|district|castle pines|state|public|\bROW\b|^$', re.I)
OWN = collections.Counter(S(a, 'Ownership') for x in LAY if 'Parks_Trails_BikeLanes' in x['u'] for a, g in x['F']); print([(PUB.search(k) is not None, v) for k, v in OWN.most_common(12)])
drop('castle_pines_co', like('Parks_Trails_BikeLanes', lambda a: re.search('corp|trust', S(a, 'Ownership'), re.I) or not re.search(PUB, S(a, 'Ownership'))))
drop('ellensburg_wa_gis', like('Ellensburg_NonMotorized_Plan/FeatureServer/1', lambda a: S(a, 'USERS').lower().startswith('ped') and 'bi' not in S(a, 'USERS').lower()))
FP = 'maps.fishers.in.us/arcgis/rest/services/Paths'; ok = lambda a: S(a, 'TYPE_') in ('MUL_USE_TR', 'PATHWAY', 'BIC_TRAIL', 'BIC_LANE') and S(a, 'TRAIL_USE') != 'PED' and not re.search('private|assn|propos', S(a, 'TRAIL_OWNE'), re.I)
good = like(FP, ok); badf = like(FP, lambda a: not ok(a)); drop('fishers_in_paths', lambda r, l: badf(r, l) and not good(r, l))
d = rd('fishers_in'); a = tot(d)
for r in d:
    if r['tags'].get('bike_facility') == 'Bike lane' and 'multi-use' in r['name']: r['name'] = 'Fishers bike lane'
wr('fishers_in', d, a)
drop('sewrpc_wi_paths', lambda r, l: any(abs(l[i] - 42.6359) < .0004 and abs(l[i + 1] + 88.6501) < .0004 for i in range(0, len(l), 2)))
drop('hattiesburg_ms', lambda r, l: '(Future)' in (r['name'] or ''))
import glob
for f in glob.glob(U + 'south_haven*.json'):
    d = json.load(open(f)); a = tot(d)
    for r in d: r['name'] = re.sub(r'^nan bike path$', 'South Haven bike path', r['name'] or 'Bike path')
    wr(f.split('/')[-1][:-5], d, a)
d = rd('massgis_bike_trails'); a = tot(d)
for r in d: r['source'] = 'MassGIS public GIS (Bike Trails: MassDOT / DCR inventory, mainly 2020), read Dec 2026'
wr('massgis_bike_trails', d, a)
for big, small in (('florida_dep_trails', 'tallahassee_trails_fl'), ('san_bernardino_county_ca', 'redlands_ca'), ('marin', 'san_rafael_ca'), ('southern_nv', 'henderson_nv_trails'), ('washoe_nv', 'washoe_county_trails_nv')):
    F = [f.split('/')[-1][:-5] for f in glob.glob(U + big + '*.json') if small not in f]; g = grid([l for r in rd(small) for l in r['lines']])
    for f in F: drop(f, lambda r, l: len(l) > 3 and g.cover(l) >= .85)
