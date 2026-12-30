"""30 Dec 2026: Willmar MN bike map (Bike, Pedestrian + Trail Plan, June 2025, page 81): vector lines and the yellow racks / fix-it stations.
    python3 tool/maps_dec30g.py <folder of linked_layers> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30b.py')).read().split("\nif __name__ ==")[0]
exec(_h)
import time, shapely.wkt as W_
_rd = roads; RC = '/tmp/roads_cache.json'; rc = json.load(open(RC)) if os.path.exists(RC) else {}
def roads(b, p):
    k = p + str(b)
    if k not in rc: rc[k] = [l.wkt for l in _rd(b, p)]; json.dump(rc, open(RC, 'w'))
    return [W_.loads(x) for x in rc[k]]
BX = (-95.10, 45.09, -94.99, 45.17); pt = lambda x, y: (x / 4.5833 + 709, y / 4.5833 + 268)
CP = [(pt(976, 1225), '1st St S', 'Willmar Ave'), (pt(1402, 1227), 'Lakeland Dr', 'Willmar Ave'), (pt(553, 1394), '15th St SW', '19th Ave SW'), (pt(122, 1394), '30th St SW', '19th Ave SW'), (pt(977, 302), '1st St', '26th Ave NE'),
      (pt(552, 1224), '15th St SW', 'Willmar Ave SW'), (pt(730, 1560), '10th St SW', '28th Ave SW'), (pt(1087, 1394), '5th St SE', '19th Ave SE'), (pt(1117, 1228), '7th St SE', 'Willmar Ave SE'), (pt(1403, 970), 'Lakeland Dr', 'Becker Ave SE'), (pt(1402, 555), 'Lakeland Dr', 'Civic Center Dr'), (pt(730, 1450), '10th St SW', 'Richland Ave'), (pt(735, 887), '9th St NW', 'Ella Ave'), (pt(1605, 975), '24th Ave SW', 'x')][:-1]
P, Q, G = [], [], []
for px, s, t in CP:
    c = cross(BX, s, t)
    print(s, t, c)
    if c: P.append(px); Q.append(c); G.append(s + '/' + t)
P = np.array(P); Q = np.array(Q); k = math.cos(math.radians(45.12)); keep = list(range(len(P)))
while True:
    A = np.c_[P[keep], np.ones(len(keep))]; sx = np.linalg.lstsq(A, Q[keep][:, 0], rcond=None)[0]; sy = np.linalg.lstsq(A, Q[keep][:, 1], rcond=None)[0]
    r = np.hypot((A @ sx - Q[keep][:, 0]) * k, A @ sy - Q[keep][:, 1]) * 111000
    if r.max() < 45 or len(keep) < 6: break
    print('drop', G[keep[int(r.argmax())]], round(r.max())); keep.pop(int(r.argmax()))
print('affine fit', len(keep), 'residuals m', [(G[i], round(v)) for i, v in zip(keep, r)])
f = lambda x, y: (float(sx @ (x, y, 1)), float(sy @ (x, y, 1)))
if 'fit' in sys.argv: sys.exit()
pg = pymupdf.open('/home/claude/att3/willmar.pdf')[41]; R = []; col = lambda c: tuple(round(v, 1) for v in c or ())
for q in pg.get_drawings():
    c = col(q.get('color')); w = q.get('width') or 0
    if q['type'] != 's' or not 1.2 < w < 1.45 or c not in ((.4, .3, .6), (.4, .3, .7), (.3, .7, .3), (0, .6, .3)) and not (c and (c[2] > .55 and c[0] < .5 or c[1] > .6 and c[0] < .4)): continue
    if q['rect'].y0 > 560 and q['rect'].x0 > 1018: continue   # legend
    pts = []
    for it in q['items']:
        s = [(p.x, p.y) for p in it[1:] if hasattr(p, 'x')]
        if it[0] == 'c': a, b, e, d = s; s = [tuple((1 - t) ** 3 * a[i] + 3 * (1 - t) ** 2 * t * b[i] + 3 * (1 - t) * t * t * e[i] + t ** 3 * d[i] for i in (0, 1)) for t in [j / 8 for j in range(9)]]
        if pts and math.hypot(pts[-1][-1][0] - s[0][0], pts[-1][-1][1] - s[0][1]) < .05: pts[-1] += s[1:]
        else: pts.append(list(s))
    for l in pts:
        l = [f(*p) for p in l]
        if len(l) > 1: R.append(('', MU if c[2] > c[1] else RT, list(LineString(l).simplify(.00002).coords)))
print(len(R), collections.Counter(x[1] for x in R), {t: round(sum(km(x[2]) for x in R if x[1] == t), 1) for t in (MU, RT)})
YB = [(783.8, 552.3), (847.2, 515.5), (873.4, 496.7), (891.8, 490.2), (901.5, 490.5), (902.2, 484.6), (912.8, 511.1), (896.6, 475.8), (915.6, 479), (1013.1, 515.7), (936, 554.1), (925.2, 607.4), (764.9, 390), (1029.3, 381.5), (1044.9, 349.9), (958.5, 428.7), (1099.6, 342.5), (770, 535.6)]
SRC = 'Willmar MN Bike, Pedestrian and Trail Plan (June 2025) map, records reply, Dec 2026'
for x, y in YB: a = f(x, y); rack(a[1], a[0], 'Yellow bike rack', 'City of Willmar', SRC); print('rack', round(a[1], 5), round(a[0], 5))
for x, y, n in ((900.7, 486.8, 'Selvig Park'), (799.4, 531.8, 'Swansson Field'), (1100.8, 340.7, 'Civic Center')):
    a = f(x, y); point(a[1], a[0], {'amenity': 'bicycle_repair_station', 'name': 'Fix It Station, ' + n, 'operator': 'City of Willmar', 'access': 'yes', 'source': SRC, 'note': 'Read from the city map, about 30 m'})
addpts(); go('willmar_mn', 'City of Willmar MN bike map (June 2025)', R, True)
