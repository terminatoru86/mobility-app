"""30 Dec 2026: Greater Princeton Area Bike Map (2020), linked in the Princeton NJ records reply G001464-122226: bike parking outside the centre, bike lanes, quiet streets, paved and wide unpaved trails.
Position from a fit on Census roads (median 2 m). Left out: walk-only, narrow trails, sidewalk links, roads not recommended.   python3 tool/maps_dec30aj.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nR_ = lambda n, op")[0]
exec(_h)
import pymupdf, numpy as np
B = np.array(json.load(open('/home/claude/lk/prin_fit.json'))); f = lambda x, y: tuple(float(v) for v in np.array([x, y, 1.]) @ B)
IN = lambda x, y: 13 < x < 1528 and 13 < y < 1325 and not (x < 238 and y < 921) and not (248 < x < 620 and y < 142) and not (x > 1361 and y < 412)
PF = '/home/claude/gq/pr1598.pdf'; S = 'Municipality of Princeton NJ, Greater Princeton Area Bike Map (2020), linked in the records reply, Dec 2026'
G = pymupdf.open(PF)[0].get_drawings(); n = 0
for q in G:
    r = q['rect']; x, y = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
    if q['type'] in ('f', 'fs') and tuple(round(v, 2) for v in q.get('fill') or ()) == (.85, .12, .28) and 2 < r.width < 4.5 and 2 < r.height < 4.5 and IN(x, y):
        o, a = f(x, y); n += 1; point(round(a, 6), round(o, 6), {'amenity': 'bicycle_parking', 'bicycle_parking': 'stands', 'name': 'Bike parking, Princeton area', 'access': 'yes', 'source': S, 'note': 'Read from the map; position accurate to about 15 m'})
print('icons', n); addpts()
KIND = {((.7, .41, .67), 1.4, True): MU, ((.7, .41, .67), 2.0, False): 'Unpaved trail', ((.99, .69, .3), 2.5, False): RT, ((.88, .56, .33), 4.8, True): 'Bike lane'}
X = []
for q in G:
    if q['type'] != 's': continue
    k = KIND.get((tuple(round(v, 2) for v in q['color']), round(q['width'], 1), q['dashes'].startswith('[]')))
    if not k: continue
    cur = []; seg = []
    for it in q['items']:
        P = [(p.x, p.y) for p in it[1:] if hasattr(p, 'x')]
        if len(P) == 4: P = [tuple((1 - t) ** 3 * np.array(P[0]) + 3 * t * (1 - t) ** 2 * np.array(P[1]) + 3 * t * t * (1 - t) * np.array(P[2]) + t ** 3 * np.array(P[3])) for t in (0, .33, .67, 1)]
        if len(P) < 2: continue
        if not cur or math.hypot(cur[-1][0] - P[0][0], cur[-1][1] - P[0][1]) > .3: seg.append(cur); cur = [P[0]]
        cur += P[1:]
    seg.append(cur)
    for c in seg:
        run = []
        for p in c + [None]:
            if p and IN(*p): run.append(f(*p)); continue
            if len(run) > 1: X.append(('', k, run))
            run = []
print({k: sum(1 for x in X if x[1] == k) for k in KIND.values()})
go('princeton_nj_area', S, X, True)
