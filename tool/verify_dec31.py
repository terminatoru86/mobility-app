"""31 Dec 2026, independent check of the data added since 30 Dec: only clear mistakes are corrected.   python3 tool/verify_dec31.py [write]"""
import json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = 'write' in sys.argv
km = lambda l: sum(math.hypot((l[i] - l[i + 2]) * 110.54, (l[i + 1] - l[i + 3]) * 111.32 * math.cos(math.radians(l[i]))) for i in range(0, len(l) - 3, 2))
save = lambda p, d: json.dump(d, open(p, 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)

# --- points
GONE = {'usr/b6b278cbf6', 'usr/49e4f91dcb', 'usr/b958ac63dd',  # 'Carlsbad' racks that lie in downtown San Diego
        'usr/c9c95d07d9', 'usr/e1ad0c9e1e', 'usr/079fae5275', 'usr/6b22879742',  # Lincoln NE parks layer: the same racks are in the city's rack inventory
        'usr/de14e2f6df',  # Saint Paul, Landmark Plaza Park: held already
        'usr/4ec859c3a2', 'usr/70a0e61175'}  # Villa Park IL: the same racks in the village's other map, with better names
P = ROOT + '/data/user_official.json'; D = json.load(open(P, encoding='utf-8')); n = len(D)
D = [r for r in D if r[0] not in GONE]; e = 0
for r in D:
    if r[3].get('name') == 'Bike rack, 604 Main Street' and r[3]['source'].startswith('Franklin, LA'):
        r[1], r[2] = 29.7917, -91.5003; print('moved', r[0])  # the geocoder put 'Main St' 5 km out of town; it is West Main Street, downtown
    if 'Dec 2026' in (r[3].get('source') or ''):
        for k in [k for k, v in r[3].items() if v is None]: del r[3][k]; e += 1
print('points removed', n - len(D), 'empty values removed', e)
if W: save(P, D)

# --- streets drawn between two ends: cut at the ends the office named (they ran about 120 m over, some much more)
CUT = {'west_plains_mo': ((36.70919, -91.88201), (36.72375, -91.88332), 0), 'fitzgerald_ga': ((31.71478, -83.24388), (31.71479, -83.26487), 0),
       'fitzgerald_ga2': ((31.70584, -83.25425), (31.72384, -83.25449), 40), 'riverside_mo': ((39.17338, -94.63128), (39.17537, -94.63914), 0),
       'tallmadge_oh': ((41.11845, -81.4403), (41.11823, -81.41543), 0), 'fairfield_id': ((43.35027, -114.79204), (43.36978, -114.79204), 40),
       'topeka_ks_dec31': ((39.01439, -95.81668), (39.0216, -95.8167), 0),  # K-4 joins Auburn Road here, 1.1 km south of the end drawn
       'topeka_ks_dec31b': ((39.0152, -95.64014), (39.01514, -95.61424), 40)}  # the turnpike crosses 29th Street at -95.6401, not at -95.6746
def cut(l, a, b, side):
    k = math.cos(math.radians(a[0])); f = lambda p: ((p[1] - a[1]) * k, p[0] - a[0]); x, y = f(b); L2 = x * x + y * y
    t = lambda p: (f(p)[0] * x + f(p)[1] * y) / L2
    off = lambda p: abs(f(p)[0] * y - f(p)[1] * x) / math.sqrt(L2) * 111000
    pts = list(zip(l[::2], l[1::2]))
    if side and min(off(p) for p in pts) > side: return []  # a side street with the same name
    o = []
    for p, q in zip(pts, pts[1:]):
        u, v = t(p), t(q); s = [0.0, 1.0]
        if u == v:
            if not 0 <= u <= 1: continue
        else:
            c = sorted(((0 - u) / (v - u), (1 - u) / (v - u))); s = [max(0, c[0]), min(1, c[1])]
            if s[0] >= s[1]: continue
        g = [(round(p[0] + (q[0] - p[0]) * w, 5), round(p[1] + (q[1] - p[1]) * w, 5)) for w in s]
        for z in g:
            if not o or o[-1] != z: o.append(z)
    return [c for p in o for c in p]
def edit(fn, change):
    p = f'{ROOT}/data/trails_user/{fn}_links.json'; J = json.load(open(p, encoding='utf-8')); old = [(r['name'], r['km']) for r in J]
    J = change(J)
    for r in J: r['km'] = round(sum(km(l) for l in r['lines']), 2)
    print(fn, old, '->', [(r['name'], r['km'], len(r['lines'])) for r in J])
    if W: save(p, J)
for fn, (a, b, side) in CUT.items():
    def ch(J):
        for r in J:
            r['lines'] = [c for c in (cut(l, a, b, side) for l in r['lines']) if len(c) > 3 and km(c) > .02] or r['lines']
            if fn == 'tallmadge_oh': r['name'] = 'Howe Road bike lanes (opening soon, spring 2027)'
        return J
    edit(fn + '_mail', ch)
def rockland(J):  # the lane goes on to Route 17
    for r in J:
        for l in r['lines']:
            if l[-2:] == [44.12277, -69.1188]: l += [44.12322, -69.118, 44.12355, -69.11741]
    return J
edit('rockland_me_mail', rockland)
edit('topeka_ks_dec31c_mail', lambda J: [r for r in J if r['id'] != 'a/af25597e02e4'])  # only NW 46th Terrace and a stub past Rochester Road; the path itself is a/06e2e0db756b
def utah(J):
    J = [r for r in J if r['id'] != 'a/53949d1f144a']; return J  # South Maple Hollow (Hiking)
p = ROOT + '/data/trails_user/utah_trails_links.json'; J = json.load(open(p, encoding='utf-8')); K = utah(J); print('utah', len(J), '->', len(K))
if W and len(K) < len(J): save(p, K)
