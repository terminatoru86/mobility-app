"""30 Dec 2026: trails read off maps that cities sent as PDFs (Rice Lake WI, Poplar Bluff MO), laid over Census street crossings,
traced by colour, and compared with what the app has: only what is missing is added.
    python3 tool/maps_dec30b.py <folder of linked_layers> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'linked_layers_dec30.py')).read().split("\nif __name__ ==")[0]
exec(_h)
_m = open(os.path.join(ROOT, 'tool/replies_dec30_maps.py')).read(); exec(_m[_m.index('def roads'):_m.index('# --- St. Joseph MI')]); exec(_m[_m.index('def pdf('):_m.index('y = (1.0, 1.0, .45)')])
import pymupdf
_roads = roads
def roads(b, p):   # the Census server drops connections now and then
    for t in range(8):
        try: return _roads(b, p)
        except Exception: time.sleep(4)
    raise SystemExit('Census roads not reachable')
from skimage.morphology import skeletonize, binary_closing, disk
from scipy import ndimage as ndi
D = '/mnt/user-data/uploads/Downloads/'
def fitmap(b, CP, tol=30):
    P, Q = [], []
    for px, s, t in CP:
        c = cross(b, s, t)
        if c: P.append(px); Q.append(c)
        else: print('no crossing', s, t)
    P = np.array(P, float); Q = np.array(Q); k = math.cos(math.radians(Q[:, 1].mean())); X = np.c_[Q[:, 0] * k, Q[:, 1]]
    A = lambda p: np.r_[np.c_[p[:, 0], p[:, 1], np.ones(len(p)), np.zeros(len(p))], np.c_[-p[:, 1], p[:, 0], np.zeros(len(p)), np.ones(len(p))]]
    use = list(range(len(P)))
    while True:
        s = np.linalg.lstsq(A(P[use]), np.r_[X[use][:, 0], X[use][:, 1]], rcond=None)[0]; f = lambda x, y: ((s[0] * x + s[1] * y + s[2]) / k, s[1] * x - s[0] * y + s[3])
        res = [math.hypot((f(*P[i])[0] - Q[i][0]) * k, f(*P[i])[1] - Q[i][1]) * 111000 for i in use]
        if max(res) > tol and len(use) > 3: print('drop', CP[use[int(np.argmax(res))]], round(max(res))); use.pop(int(np.argmax(res)))
        else: break
    print('fit on', len(use), 'crossings, worst', round(max(res), 1), 'm'); return f
def trace(img, rgb, tol, skip=(), minlen=25):
    m = (np.abs(img.astype(int) - np.array(rgb)).max(2) <= tol)
    for x0, y0, x1, y1 in skip: m[y0:y1, x0:x1] = False
    m = binary_closing(m, disk(3)); lab, n = ndi.label(m, np.ones((3, 3))); sz = ndi.sum(m, lab, range(1, n + 1)); m = np.isin(lab, [i + 1 for i, v in enumerate(sz) if v > 150])
    sk = skeletonize(m); P = {(x, y) for y, x in zip(*np.nonzero(sk))}
    nb = lambda p: [(p[0] + i, p[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and (p[0] + i, p[1] + j) in P]
    node = {p for p in P if len(nb(p)) != 2}; seen = set(); out = []
    def walk(a, b):
        l = [a, b]; seen.add((a, b))
        while l[-1] not in node:
            z = [q for q in nb(l[-1]) if q != l[-2] and q not in l[-4:]]
            if not z: break
            l.append(z[0])
            if len(l) > 20000: break
        seen.add((l[-1], l[-2])); return l
    for a in node:
        for b in nb(a):
            if (a, b) not in seen: out.append(walk(a, b))
    return [l for l in out if len(l) >= minlen]
def img(f, dpi=150): p = pymupdf.open(D + f)[0].get_pixmap(dpi=dpi); return np.frombuffer(p.samples, 'u1').reshape(p.h, p.w, p.n)[:, :, :3]
def ll(f, l): return list(LineString([f(*p) for p in l[::4] + [l[-1]]]).simplify(.00003).coords)
if __name__ == '__main__' and 'washington' in sys.argv:   # coordinates inside the PDF; existing trails only
    z = pdf('/home/claude/att2/washtrail.pdf', (76.23529, 78.545459, 2134.5882, 1649.4546), [40.67278, -89.48713, 40.73766, -89.48647, 40.73695, -89.37472, 40.67207, -89.37549], [0, 0, 0, 1, 1, 1, 1, 0], lambda c, w, d: (MU if d.startswith('[]') else RT) if c == (0, .36, .9) and w == 6 else None)
    go('washington_il', 'City of Washington IL and Washington Park District, trails map (May 2025)', [('Washington Recreational Trail', k, l) for k in z for l in z[k] if km(l) > .03])
elif __name__ == '__main__':
    f = fitmap((-91.77, 45.47, -91.70, 45.535), [((882, 388), '%Lindy St', 'Lakeshore'), ((922, 851), '%Bundy St', 'Lakeshore'), ((731, 926), '%Knapp St', 'Hammond'), ((606, 652), 'North St', '%Wisconsin Ave'), ((839, 1451), '%Allen St', 'Macau'), ((895, 1688), '%Coleman St', '%Main St'), ((578, 1449), '%Allen St', '%Wisconsin Ave'), ((848, 2000), '%South St', '%Main St'), ((716, 2255), 'Kern', 'Pioneer'), ((848, 2384), 'Camelot', 'Co Hwy Ss')])
    R = []
    for l in trace(img('Parks & Rec Facility Map.pdf'), (255, 191, 127), 12, [(250, 440, 450, 610), (1200, 350, 1650, 1420)]):
        x, y = np.mean(l, 0); xs = [p[0] for p in l]; ys = [p[1] for p in l]
        n = 'Hwy O Trail' if 2235 < y < 2275 or x < 300 else 'South Main Trail' if x > 830 and y > 1980 and x < 860 else 'College Drive Trail' if x > 555 and 1700 < y < 2010 and x < 780 else 'Cedar Side Trail' if x < 735 and y > 1430 else 'Moon Lake Park trail' if x > 1000 and y > 1950 else 'Narrows Park trail' if x > 1100 else 'Wild Rivers Trail' if abs(x - (600 + (y - 340) * .165)) < 70 else 'Stein Street trail'
        R.append((n, MU, ll(f, l))); print(n, round(km(R[-1][2]), 2), [round(v) for v in (x, y)])
    go('rice_lake_wi', 'City of Rice Lake WI parks map (Jan 2025)', R)
    f = fitmap((-90.50, 36.71, -90.36, 36.82), [((520, 661), 'Oak Grove', 'Shelby'), ((581, 1205), 'State Hwy Pp', 'Shelby'), ((1109, 2316), 'State Hwy 142', 'Cravens Rd')])
    R = []
    for l in trace(img('PB-PARKS-2025.pdf'), (255, 128, 0), 40, [(730, 1220, 1060, 1310), (850, 1180, 1040, 1225), (1390, 330, 1600, 560)]):
        x, y = np.mean(l, 0); n = 'Hendrickson Trail' if x > 1040 else 'Highway PP shared bike path' if 1185 < y < 1230 and (l[0][0] - l[-1][0]) ** 2 > (l[0][1] - l[-1][1]) ** 2 else 'Shelby Trail'
        R.append((n, MU, ll(f, l))); print(n, round(km(R[-1][2]), 2), [round(v) for v in (x, y)])
    go('poplar_bluff_mo', 'City of Poplar Bluff MO parks and trails map (June 2025)', R)
