"""30 Dec 2026, corrections after the second check: pieces that repeat, slightly shifted, a trail of the same name the app already had; motor, horse and foot trails; names with notes or numbers only; drawn markers.
python3 tool/fix_dec30_check2.py [write]"""
import json, glob, gzip, math, os, re, subprocess, sys, collections, numpy as np, shapely
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
W = 'write' in sys.argv
fs = [l.split('\t')[1] for l in subprocess.run(['git', '-C', R, 'diff', '--name-status', '5a71a84', 'HEAD', '--', 'data/trails_user'], capture_output=True, text=True).stdout.splitlines() if l[0] != 'D']
D = {f: json.load(open(R + f)) for f in fs}; ids = {r['id'] for d in D.values() for r in d}
GEN = {'trail', 'trails', 'trl', 'path', 'the', 'bike', 'route', 'lane', 'of', 'and', 'multi', 'use', 'shared', 'st', 'rd', 'dr', 'ave', 'blvd', 'street', 'road', 'avenue', 'drive', 'way', 'review', 'needs', 'boulevard', 'bikeway'}
key = lambda s: frozenset(set(re.findall(r'[a-z0-9]+', re.sub(r'\(.*?\)', '', s.lower()))) - GEN)
SEP = lambda s: 1 if re.search(r'(?i)side ?path|bike path| path$|trail|greenway', s) else 0
old = collections.defaultdict(list); seen = set(); byid = {}
PAIR = {'a/e7ee364d387f': 'a/421f2ed74066', 'a/6a9e48035014': 'a/f960bdbee992', 'a/a8fb32059a34': 'a/050704f3ada4', 'a/0a73e5c94f3e': 'a/e3c64ac368bc'}
for f in glob.glob(R + 'data/trails/tiles/*.gz'):
    for r in json.load(gzip.open(f)):
        if r[2] in ('bicycle', 'mtb') and r[0] not in ids and r[0] not in seen:
            seen.add(r[0]); k = key(r[1]); byid[r[0]] = [np.array(l, float).reshape(-1, 2) for l in r[8] if len(l) > 3]
            if k: old[k] += [(SEP(r[1]), np.array(l, float).reshape(-1, 2)) for l in r[8] if len(l) > 3]
ALLT = [a for v in byid.values() for a in v]
MOTOR = set('a/c7fc5d052ed8 a/7fee9ee65c10 a/e467d693b7e4 a/2e0f24bf4969 a/4f0bb935be11 a/945fd9479d8d a/7f5fffff29b1 a/2f15bbc223ac a/a85fed00fd06 a/3da3ba40398f a/0b9106f48644 a/840cb0a9c1c4 a/d2193f3398c0 a/a5674e8d2ed8 a/922be6dbd2ae a/e1f162eed6d5 a/fc0edcf51f23 a/0d130adaa199'.split())
def ln(l):
    a = np.array(l, float).reshape(-1, 2); return a
def km(L): 
    t = 0
    for l in L:
        a = ln(l); t += float(np.hypot(np.diff(a[:, 0]) * 110.54, np.diff(a[:, 1]) * 111.32 * math.cos(math.radians(a[0, 0]))).sum())
    return t
cut = collections.Counter(); n0 = n1 = 0
for f, d in D.items():
    out = []
    for r in d:
        k0 = km(r['lines']); n0 += k0; b = os.path.basename(f)
        if r['id'] in MOTOR: cut[b] += k0; continue
        lim = 65 if 'yakima' in f else 45
        c = [a for s, a in old.get(key(r['name']), []) if s == SEP(r['name'])]
        c += byid.get(PAIR.get(r['id']), []); stl = 'st_louis_county' in f
        if stl: c = [a for a in ALLT if 38.3 < a[0, 0] < 38.9 and -90.9 < a[0, 1] < -90.1]
        L = []
        for l in r['lines']:
            a = ln(l); kx = 111320 * math.cos(math.radians(a[0, 0])); P = np.c_[a[:, 1] * kx, a[:, 0] * 110540]; g = shapely.LineString(P)
            if 'cape_fear_rides' in f and g.length < 200 and np.hypot(*(P[0] - P[-1])) < 5: continue
            bx = g.buffer(100).bounds; near = []
            for o in c:
                q = np.c_[o[:, 1] * kx, o[:, 0] * 110540]
                if q[:, 0].max() < bx[0] or q[:, 0].min() > bx[2] or q[:, 1].max() < bx[1] or q[:, 1].min() > bx[3]: continue
                near.append(shapely.LineString(q))
            if stl and g.length > 200: near = []
            if not near: L.append(l); continue
            left = g.difference(shapely.unary_union(near).buffer(lim)); ps = [p for p in getattr(left, 'geoms', [left]) if p.length >= 150]
            if sum(p.length for p in ps) > .97 * g.length: L.append(l); continue
            for p in ps: L.append([round(v, 5) for x, y in p.coords for v in (y / 110540, x / kx)])
        k1 = km(L)
        if k1 < k0 - .001: cut[b] += k0 - k1
        if L:
            if L != r['lines']: r['lines'] = L; r['km'] = round(k1, 2)
            n = r['name']; m = re.sub(r'\s*\((Needs )?Review\)', '', n)
            m = {'<Null>': 'Boulder bike route', 'City Center Trail Phase 1': 'City Center Trail', 'Coffee Rd Phase 1': 'Coffee Rd', 'Sunnyslope Rd Phase 3': 'Sunnyslope Rd', 'Black Rock Ridge Phase 2 And 3': 'Black Rock Ridge'}.get(m, m)
            if re.fullmatch(r'\d+', m):
                if 'nc_statewide' in f: m = 'State Road ' + m + (' side path' if 'paths' in f else '')
                else: cut[b] += k1; continue
            if m != n: print(b, n, '->', m); r['name'] = m
            n1 += k1; out.append(r)
    if W:
        if out: json.dump(out, open(R + f, 'w'), ensure_ascii=False, separators=(',', ':'))
        else: os.remove(R + f)
print('km', round(n0), '->', round(n1)); [print(round(v, 1), k) for k, v in cut.most_common(45)]
u = json.load(open(R + 'data/user_official.json')); c = 0
for r in u:
    t = r[3]
    if r[0] == 'usr/b9375601c6': t['bicycle_parking'] = 'lockers'; c += 1
    if t.get('operator') == 'Cape Cod Commission' and t.get('amenity') == 'bicycle_repair_station': del t['operator']; c += 1
    if 'MacMillian' in t.get('name', ''): t['name'] = t['name'].replace('MacMillian', 'MacMillan'); c += 1
print('points corrected', c)
if W: json.dump(u, open(R + 'data/user_official.json', 'w'), ensure_ascii=False, separators=(',', ':'))
