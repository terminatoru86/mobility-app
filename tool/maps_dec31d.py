"""31 Dec 2026: Woodridge IL bike path ownership map (FOIA reply 31 Dec 2026, vector PDF laid over Census street crossings). Private paths left out.  python3 tool/maps_dec31d.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nS = 'City of Dublin")[0]
exec(_h)
from shapely.geometry import LineString, box
from shapely.ops import unary_union
import numpy as np, math, pymupdf
_m = open('tool/replies_dec30_maps.py').read(); exec(_m[_m.index('def roads'):_m.index('# --- St. Joseph')])
b = (-88.10, 41.68, -87.98, 41.79)
CP = [((1153, 1149), '83rd St', 'Woodward'), ((1153, 850), '75th St', 'Woodward'), ((1360, 850), '75th St', 'Dunham'), ((901, 1148), '83rd St', 'Woodridge Dr'), ((1003, 850), '75th St', 'Janes'), ((828, 850), '75th St', 'Woodridge Dr'), ((1188, 1326), '%Boughton', 'Woodward'), ((1310, 1973), 'Internationale', 'Woodward'),
      ((1432, 850), '75th St', 'Lemont R'), ((1504, 1825), 'Lemont R', '101st'), ((655, 1149), '83rd St', '%Hwy 53')]
Z = [(p, cross(b, s, t), s + ' x ' + t) for p, s, t in CP]; Z = [z for z in Z if z[1]]; k = math.cos(math.radians(41.74))
def fit(Z):
    A = np.array([[x, y, 1] for (x, y), _, _ in Z], float); return np.linalg.lstsq(A, np.array([[c[0] * k, c[1]] for _, c, _ in Z]), rcond=None)[0]
while True:
    q = fit(Z); T_ = lambda x, y: ((x * q[0, 0] + y * q[1, 0] + q[2, 0]) / k, x * q[0, 1] + y * q[1, 1] + q[2, 1]); e = [math.hypot((T_(*p)[0] - c[0]) * k, T_(*p)[1] - c[1]) * 111000 for p, c, _ in Z]
    if max(e) > 30 and len(Z) > 5: i = int(np.argmax(e)); print('drop', Z[i][2], round(e[i])); Z.pop(i)
    else: break
print('fit', [(z[2], round(v)) for z, v in zip(Z, e)])
O = []
for z in pymupdf.open(D + 'Woodridge Bike Path Ownership 041726_Village miles_12.85 Miles.pdf')[0].get_drawings():
    c = tuple(round(v, 2) for v in z.get('color') or ()); r = z['rect']
    if c not in ((0, .44, 1), (1, .67, 0), (1, 0, .77), (.3, .9, 0), (0, .48, .5)) or z['type'] != 's' or r.x0 > 1185 and r.y1 < 660: continue
    cur = []
    for it in z['items']:
        if it[0] != 'l': continue
        a, d = (it[1].x, it[1].y), (it[2].x, it[2].y)
        if cur and cur[-1] == a: cur.append(d)
        else:
            if len(cur) > 1: O.append(('', MU, [T_(*p) for p in cur]))
            cur = [a, d]
    if len(cur) > 1: O.append(('', MU, [T_(*p) for p in cur]))
go('woodridge_il', 'Village of Woodridge IL FOIA reply (bike path ownership map, Apr 2026), Dec 2026', O, True)
