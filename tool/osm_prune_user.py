"""Drop from data/trails_osm the stretches that run within 25 m of a line in data/trails_user (office data came in after the OpenStreetMap cut of 26 Dec 2026). Pieces under 80 m go too.
python3 tool/osm_prune_user.py [write]"""
import json, gzip, glob, sys, numpy as np, shapely
from scipy.spatial import cKDTree
KX = lambda a: 111320 * np.cos(np.radians(a))
def dens(l, step=12):
    a = np.array(l, 'f8').reshape(-1, 2); o = [a[:1]]
    for p, q in zip(a, a[1:]):
        n = int(np.hypot((q[0] - p[0]) * 110570, (q[1] - p[1]) * KX(p[0])) / step) + 1; o.append(p + (q - p) * (np.arange(1, n + 1) / n)[:, None])
    return np.vstack(o)
# one unit = one metre; longitude scaled by the latitude of a 0.5 degree band
E3 = lambda a: np.c_[6371000 * np.cos(np.radians(a[:, 0])) * np.cos(np.radians(a[:, 1])), 6371000 * np.cos(np.radians(a[:, 0])) * np.sin(np.radians(a[:, 1])), 6371000 * np.sin(np.radians(a[:, 0]))]
P = []
for f in glob.glob('data/trails_user/*.json'):
    for r in json.load(open(f)): P += [dens(l).astype('f4') if 0 else dens(l) for l in r['lines'] if len(l) > 3]
T = cKDTree(E3(np.vstack(P))); print('user points', T.n)
km = lambda l: float(sum(np.hypot((q[0] - p[0]) * 110.57, (q[1] - p[1]) * KX(p[0]) / 1000) for p, q in zip(l, l[1:])))
for f in sorted(glob.glob('data/trails_osm/*.json.gz')):
    D = json.load(gzip.open(f)); out = []; a = b = 0; cut = 0
    for r in D:
        L = []; ch = False
        for l in r['lines']:
            d = dens(l, 20); near = T.query(E3(d), distance_upper_bound=25)[0] < 25; a += km(d)
            k = 0
            while k < len(d):   # a line that only crosses (under 90 m together) is not the same path
                m = k
                while m < len(d) and near[m] == near[k]: m += 1
                if near[k] and km(d[k:m]) < .09 and not (k == 0 and m == len(d)): near[k:m] = False
                k = m
            if not near.any(): L.append(l); b += km(d); continue
            ch = True; i = 0
            while i < len(d):
                if near[i]: i += 1; continue
                j = i
                while j < len(d) and not near[j]: j += 1
                s = d[i:j]
                if len(s) > 1 and km(s) >= .08:
                    g = np.array(shapely.LineString(s).simplify(.000008).coords); L.append([round(float(v), 5) for q in g for v in q]); b += km(s)
                i = j
        cut += ch
        if L: out.append(dict(r, lines=L, km=round(sum(km(np.array(l).reshape(-1, 2)) for l in L), 2)) if ch else r)
    print(f, len(D), '->', len(out), 'routes', f'{a:.0f} -> {b:.0f} km', 'changed', cut)
    if 'write' in sys.argv:
        with gzip.GzipFile(f, 'w', mtime=0) as z: z.write(json.dumps(out, separators=(',', ':'), ensure_ascii=False).encode())
