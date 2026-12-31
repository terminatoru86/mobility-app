"""30 Dec 2026, bike maps released through the offices' records portals. Maps with coordinates inside the PDF: Algonquin IL (paths and 55 racks), Glenview IL, Huntley IL,
Fayetteville GA, Clearfield UT, Libertyville IL. Only what is drawn as existing; private, association, school, future and unbuilt lines are left out.
python3 tool/maps_dec30s.py <folder> [write]"""
import sys, os
_T = os.path.dirname(os.path.abspath(__file__))
_h = open(os.path.join(_T, 'maps_dec30n.py')).read().split("\nd_ =")[0]
exec(_h)
import ast
from scipy import ndimage as ndi
from skimage.morphology import skeletonize, disk, binary_closing
_b = open(os.path.join(_T, 'maps_dec30b.py')).read(); exec(_b[_b.index('def trace('):_b.index('def img(')])
P_ = sys.argv[1] + 'nr2/pdf/'
sys.path.insert(0, '/tmp')
def vps(path):
    d = pymupdf.open(path); p = d[0]; H = p.mediabox.height; t, v = d.xref_get_key(p.xref, 'VP'); o = []
    if t == 'xref': v = d.xref_object(int(v.split()[0]), compressed=True)
    for s in ([d.xref_object(int(i), compressed=True) for i in re.findall(r'(\d+) 0 R', v)] if '/BBox' not in v else re.split(r'(?=<</Type/Viewport)', v)):
        b = re.search(r'/BBox\s*\[([^\]]+)\]', s); m = re.search(r'/Measure (\d+) 0 R', s); ms = d.xref_object(int(m.group(1)), compressed=True) if m else s
        g = re.search(r'/GPTS\s*\[([^\]]+)\]', ms); l = re.search(r'/LPTS\s*\[([^\]]+)\]', ms)
        if not (b and g): continue
        B = [float(x) for x in b.group(1).split()]; g = np.array([float(x) for x in g.group(1).split()]).reshape(-1, 2); L = np.array([float(x) for x in (l.group(1) if l else '0 0 0 1 1 1 1 0').split()]).reshape(-1, 2)
        A = np.c_[B[0] + L[:, 0] * (B[2] - B[0]), H - (B[1] + L[:, 1] * (B[3] - B[1])), np.ones(len(L))]; o.append((abs((B[2] - B[0]) * (B[3] - B[1])), np.linalg.lstsq(A, g[:, ::-1], rcond=None)[0]))
    M = max(o, key=lambda z: z[0])[1]; return lambda x, y: tuple(float(v) for v in np.array([x, y, 1]) @ M)
def pic(path, z): p = pymupdf.open(path)[0].get_pixmap(matrix=pymupdf.Matrix(z, z)); return np.frombuffer(p.samples, 'u1').reshape(p.h, p.w, p.n)[:, :, :3]
def tr(I, f, z, rgb, tol, skip, ml=25): return [list(LineString([f(x / z, y / z) for x, y in l[::3] + [l[-1]]]).simplify(.00002).coords) for l in trace(I, rgb, tol, skip, ml)]
# ---- Algonquin IL
f = vps(P_ + 'algonquin.pdf'); z = 2550 / 1224; I = pic(P_ + 'algonquin.pdf', z)
S = [(0, int(560 * z), int(230 * z), 1650), (0, 0, int(480 * z), int(32 * z)), (int(1160 * z), 0, 2550, int(75 * z))]
R = []
for c, tol, n, t in (((255, 0, 0), 60, 'Village of Algonquin bike path', MU), ((76, 230, 0), 45, 'Prairie Trail', MU), ((255, 170, 0), 30, 'Kane County bike path', MU), ((68, 79, 166), 45, 'Village of Carpentersville bike path', MU)):
    for l in tr(I, f, z, c, tol, S, 14):
        if km(l) > .04: R.append((n, t, l))
print({n: round(sum(km(x[2]) for x in R if x[0] == n), 1) for n in {x[0] for x in R}})
go('algonquin_il', 'Village of Algonquin IL bike path and bike racks map (records release 26-1859, Dec 2026)', R)
RK = [(1072.3, 55.4, 1, 'Pioneer Road'), (740.4, 126.5, 3, 'North Huntington Drive'), (1159.0, 156.7, 2, 'Highland Avenue'), (1149.4, 157.7, 2, 'Highland Avenue'), (426.5, 172.1, 1, 'Bunker Hill Drive'), (969.6, 173.5, 3, 'North Harrison Street riverfront'), (896.4, 183.6, 4, 'Prairie Trail'), (553.9, 202.3, 1, 'Stonegate Road'), (946.6, 215.8, 4, 'La Fox River Drive'), (564.2, 224.9, 1, 'Harnish Drive'), (905.3, 228.5, 3, 'South Main Street'), (901.7, 237.4, 8, 'Prairie Trail at Main Street'), (863.8, 253.7, 2, 'Circle Drive'), (275.8, 259.9, 3, 'Wintergreen Terrace'), (103.0, 265.2, 1, 'Square Barn Road'), (1046.2, 329.0, 3, 'North Vista Drive'), (1151.5, 464.6, 2, 'Sandbloom Road'), (1145.8, 469.7, 2, 'Sandbloom Road'), (578.6, 470.6, 1, 'Dorchester Avenue'), (972.3, 171.0, 3, 'North Harrison Street riverfront'), (560.8, 221.2, 1, 'Harnish Drive'), (918.4, 214.1, 4, 'Main Street')]   # position on the page, number of racks (the labels add up to the 55 in the title), nearest street
for x, y_, c, n in RK:
    lo, la = f(x, y_); point(la, lo, {'amenity': 'bicycle_parking', 'bicycle_parking': 'stands', 'name': ('Bike racks, ' if c > 1 else 'Bike rack, ') + n, 'operator': 'Village of Algonquin', 'access': 'yes', 'description': f'{c} rack' + ('s' if c > 1 else ''), 'source': 'Village of Algonquin IL bike racks map (records release 26-1859), Dec 2026'})
addpts()
# ---- Glenview IL
f = vps(P_ + 'glenview.pdf'); z = 4; I = pic(P_ + 'glenview.pdf', z); S = [(int(500 * z), int(30 * z), int(770 * z), int(150 * z)), (0, int(540 * z), int(260 * z), 2448)]
R = []
for c, tol, n, t in (((255, 170, 0), 45, 'Village of Glenview multi-use path', MU), ((197, 0, 255), 60, 'Shermer Road bike lane', 'Bike lane'), ((0, 92, 230), 45, 'Glenview Park District path', MU), ((56, 230, 0), 50, 'North Branch Trail', MU)):
    for l in tr(I, f, z, c, tol, S, 25):
        if km(l) > .05: R.append((n, t, l))
print({n: round(sum(km(x[2]) for x in R if x[0] == n) / 1.609, 2) for n in {x[0] for x in R}}, 'map says 15.18 / 1.63 / 2.64 / 7.46 miles')
go('glenview_il', 'Village of Glenview IL multi-use paths map (records release 26-2715, Dec 2026)', R)
# ---- Huntley IL (complete only)
f = vps(P_ + 'huntley.pdf')
R = vec(P_ + 'huntley.pdf', 0, lambda c, w, d, r, t: ('Village of Huntley multi-use path', MU) if c == (.22, .66, 0.0) and not (r.x1 < 160 and r.y0 > 1010) else None, f) if False else [x for x in vec(P_ + 'huntley.pdf', 0, lambda c, w, d, r, t: ('Village of Huntley multi-use path', MU) if c == (.22, .66, 0.0) and not (r.x1 < 160 and r.y0 > 1010) else None, f)]
print('huntley', round(sum(km(x[2]) for x in R), 1)); go('huntley_il', 'Village of Huntley IL multi-use paths map, 22 Dec 2026 (records release FOIA-716-2026)', R)
# ---- Fayetteville GA (existing pathways, drawn dashed)
f = vps(P_ + 'fayetteville.pdf'); z = 4; I = pic(P_ + 'fayetteville.pdf', z)
m = (np.abs(I.astype(int) - np.array((85, 255, 0))).max(2) <= 90); m[int(545 * z):, :int(180 * z)] = False
m = ndi.binary_closing(m, disk(17)); J = np.where(m[:, :, None], np.array([0, 255, 0], 'u1'), np.array([255, 255, 255], 'u1'))
R = [('Fayetteville multi-use pathway', MU, l) for l in tr(J, f, z, (0, 255, 0), 10, [], 40) if km(l) > .1]; print('fayetteville', round(sum(km(x[2]) for x in R), 1))
go('fayetteville_ga', 'City of Fayetteville GA existing multi-use pathways map (records release 26-1602, Dec 2026)', R)
# ---- Clearfield UT
f = vps(P_ + 'clearfield.pdf'); C3 = {(1.0, 0.0, 0.0): ('Clearfield Class 1 trail', MU), (.22, .66, 0.0): ('Clearfield Class 2 bikeway', 'Bike lane'), (0.0, .44, 1.0): ('Clearfield Class 3 bikeway', RT)}
R = vec(P_ + 'clearfield.pdf', 0, lambda c, w, d, r, t: C3.get(c) if w == 3.4 and not (r.x1 < 250 and r.y0 > 330) else None, f)
print('clearfield', [(x[0], round(km(x[2]), 2), [round(v, 4) for v in x[2][0]]) for x in R]); go('clearfield_ut', 'Clearfield City UT existing trails map, October 2018 (records release 26-1947, Dec 2026)', R)
# ---- Libertyville IL
f = vps(P_ + 'libertyville.pdf'); C4 = {(.3, .9, 0.0): ('Libertyville bike path', MU), (0.0, .77, 1.0): ('Libertyville bike route', RT)}
z = 2; I = pic(P_ + 'libertyville.pdf', z); R = []
for c, tol, (n, t) in (((56, 168, 0), 28, C4[(.3, .9, 0.0)]), ((0, 112, 255), 40, C4[(0.0, .77, 1.0)])):
    for l in tr(I, f, z, c, tol, [(0, 1840 * z, 640 * z, 2592 * z), (0, 0, 640 * z, 380 * z)], 25):
        if km(l) > .05: R.append((n, t, l))
print('libertyville', {n: round(sum(km(x[2]) for x in R if x[0] == n), 1) for n in {x[0] for x in R}}); go('libertyville_il', 'Village of Libertyville IL bike paths map, 2021 (records release 26-1346, Dec 2026)', R)
