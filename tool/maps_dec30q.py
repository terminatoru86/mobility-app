"""30 Dec 2026: Village of Oak Brook IL 2024 Bike Route Map (vector; Oak Brook Park District site). Village routes, park district and forest preserve paths; the private and
the unknown lines are left out. The map's release and liability terms were accepted by the project owner on 30 Dec 2026.   python3 tool/maps_dec30q.py <folder> [fit|write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30n.py')).read().split("\nd_ =")[0]
exec(_h)
MW = np.array([[0.00012831154530744336, -4.113123885197237e-07], [-6.022662133830956e-07, -9.593853604593804e-05], [-88.00751130093002, 41.86688427204481]])   # fitted on the drawn streets against the Census streets: median 7 m
f = lambda x, y: tuple(float(v) for v in np.array([x, y, 1]) @ MW)
VI, PD, FP = (.67, .4, .8), (1.0, .67, 0.0), (.22, .66, 0.0)
W = {VI: ('Oak Brook bike route', RT), PD: ('Oak Brook Park District path', MU), FP: ('DuPage forest preserve trail', MU)}
R = vec(G + 'oak.pdf', 0, lambda c, w, d, r, t: W.get(c) if w == 2.0 and t == 's' and not (r.x1 < 125 and r.y0 < 150) else None, f)
BX = (-88.03, 41.79, -87.89, 41.88)
import geopandas as gpd
if 'fit' in sys.argv:
    for t in {x[0] for x in R}: print(t, round(sum(km(x[2]) for x in R if x[0] == t), 1))
    sys.exit()
FO = [('Fullersburg Woods', 41.82, 41.832, -87.945, -87.925), ('York Woods', 41.852, 41.858, -87.94, -87.93), ('Mayslake Forest Preserve', 41.82, 41.8325, -87.965, -87.945)]
def nm(x):
    if x[0] != 'DuPage forest preserve trail': return x
    lo, la = np.mean([p[0] for p in x[2]]), np.mean([p[1] for p in x[2]])
    return (next((n + ' trail' for n, a, b, c, d in FO if a < la < b and c < lo < d), 'DuPage County Forest Preserve trail'),) + tuple(x[1:])
R = [nm(x) for x in R]
print(Counter(x[0] for x in R))
go('oak_brook_il', 'Village of Oak Brook IL 2024 Bike Route Map', R, True)
