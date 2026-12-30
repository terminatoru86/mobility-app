"""30 Dec 2026: Concord NC (GIS shapefiles) and Oak Creek WI (Parks and Open Space Plan map 2.2, Oct 2025, vector lines) from shared folders in the replies.
Existing bikeways only; what the app has already is skipped.   python3 tool/maps_dec30i.py <folder of linked_layers> [fit|write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30g.py')).read().split("\nBX = ")[0]
exec(_h)
import geopandas as gpd
def fitcp(BX, CP, lim=45):
    P, Q, G = [], [], []
    for px, s, t in CP:
        c = cross(BX, s, t)
        if c: P.append(px); Q.append(c); G.append(s + '/' + t)
        else: print('no crossing', s, t)
    P = np.array(P); Q = np.array(Q); k = math.cos(math.radians(Q[:, 1].mean())); keep = list(range(len(P)))
    while True:
        A = np.c_[P[keep], np.ones(len(keep))]; sx = np.linalg.lstsq(A, Q[keep][:, 0], rcond=None)[0]; sy = np.linalg.lstsq(A, Q[keep][:, 1], rcond=None)[0]
        r = np.hypot((A @ sx - Q[keep][:, 0]) * k, A @ sy - Q[keep][:, 1]) * 111000
        if r.max() < lim or len(keep) < 6: break
        print('drop', G[keep[int(r.argmax())]], round(r.max())); keep.pop(int(r.argmax()))
    print('affine fit', len(keep), [(G[i], round(v)) for i, v in zip(keep, r)]); return lambda x, y: (float(sx @ (x, y, 1)), float(sy @ (x, y, 1)))
p_ = lambda x, y: (x * 72 / 88, y * 72 / 88)
f = fitcp((-87.96, 42.83, -87.82, 42.94), [(p_(160, 346), '27th St', 'Drexel Ave'), (p_(160, 485), '27th St', 'Puetz Rd'), (p_(160, 207), '27th St', 'Rawson Ave'), (p_(501, 485), 'Shepard Ave', 'Puetz Rd'), (p_(501, 622), 'Shepard Ave', 'Ryan Rd'), (p_(640, 484), 'Pennsylvania Ave', 'Puetz Rd'),
    (p_(640, 621), 'Pennsylvania Ave', 'Ryan Rd'), (p_(640, 344), 'Pennsylvania Ave', 'Drexel Ave'), (p_(846, 621), 'Chicago Rd', 'Ryan Rd'), (p_(500, 763), 'Shepard Ave', 'Oakwood Rd')] if False else [(p_(160, 346), 'S 27th St', '%Drexel Ave'), (p_(160, 485), 'S 27th St', '%Puetz Rd'), (p_(160, 207), 'S 27th St', '%Rawson Ave'), (p_(501, 485), 'S Shepard Ave', '%Puetz Rd'), (p_(501, 622), 'S Shepard Ave', '%Ryan Rd'), (p_(640, 484), 'S Pennsylvania Ave', '%Puetz Rd'), (p_(640, 621), 'S Pennsylvania Ave', '%Ryan Rd'), (p_(640, 344), 'S Pennsylvania Ave', '%Drexel Ave'), (p_(846, 621), 'S Chicago Rd', '%Ryan Rd'), (p_(500, 763), 'S Shepard Ave', '%Oakwood Rd')])
R = []; col = lambda c: tuple(round(v, 2) for v in c or ()); LB = {(1., 0., 0.): MU, (0., .36, .9): RT}
pg = pymupdf.open('/home/claude/att5/oc/Bike Data/Bike and Trail System.pdf')[0]
for q in pg.get_drawings():
    c = col(q.get('color')); w = q.get('width') or 0
    if q['type'] != 's' or not 1.8 < w < 2.2 or (q.get('dashes') or '[] 0') != '[] 0': continue
    lab = LB.get(c) or ('Bike lane' if c and c[2] > .7 and .4 < c[0] < .9 and c[1] < .3 else None)
    if not lab: print('other', c, q['rect']); continue
    if q['rect'].x0 > 975: continue   # legend
    pts = []
    for it in q['items']:
        s = [(p.x, p.y) for p in it[1:] if hasattr(p, 'x')]
        if it[0] == 'c': a, b, e, d = s; s = [tuple((1 - t) ** 3 * a[i] + 3 * (1 - t) ** 2 * t * b[i] + 3 * (1 - t) * t * t * e[i] + t ** 3 * d[i] for i in (0, 1)) for t in [j / 8 for j in range(9)]]
        if pts and math.hypot(pts[-1][-1][0] - s[0][0], pts[-1][-1][1] - s[0][1]) < .05: pts[-1] += s[1:]
        else: pts.append(list(s))
    for l in pts:
        l = [f(*p) for p in l]
        if len(l) > 1: R.append(('', lab, list(LineString(l).simplify(.00002).coords)))
print(len(R), {t: round(sum(km(x[2]) for x in R if x[1] == t), 1) for t in {x[1] for x in R}})
if 'fit' in sys.argv: sys.exit()
go('oak_creek_wi', 'City of Oak Creek WI, existing bikeways map (Oct 2025)', R, True)
# Concord NC
Z = '/home/claude/att5/cnc/MOBILity Data/'
def shp(n):
    d = gpd.read_file(glob.glob(Z + n + '/**/*.shp', recursive=True)[0]).to_crs(4326)
    for _, r in d.iterrows():
        g = r.geometry
        if not hasattr(g, "is_empty") or g.is_empty: continue
        yield r, [g] if g.geom_type in ('Point', 'LineString') else list(getattr(g, 'geoms', []))
S = 'City of Concord NC records reply (GIS), Dec 2026'; Rr = []
for r, G in shp('BikeRacks'): rack(G[0].y, G[0].x, 'Bike rack, ' + V(r.Facility), 'City of Concord', S)
Y = lambda v: str(v) == 'Yes'
for r, G in shp('Pathways'):
    if Y(r.Private) or str(r.Status) in ('Concept', 'Planned'): continue
    if Y(r.MountainBi): lab = MTB
    elif Y(r.GreenwayEx) or Y(r.MultiusePa): lab = MU
    else: continue
    if not V(r.Name): continue   # unnamed
    Rr += [(V(r.Name), lab, [(c[0], c[1]) for c in g.coords]) for g in G]
for r, G in shp('BikeLanes'): Rr += [(V(r.LOCATION), 'Bike lane' if r.Type == 'Lane' else 'Marked shared lane', [(c[0], c[1]) for c in g.coords]) for g in G]
# Oak Creek schools with bicycle parking (Safe Routes to School Action Plan, 2018, sent by the City)
import urllib.parse
for n in ('Carollton Elementary School', 'Deerfield Elementary School', 'East Middle School', 'Edgewood Elementary School', 'Meadowview Elementary School', 'Shepard Hills Elementary School', 'West Middle School'):
    j = json.load(urllib.request.urlopen(urllib.request.Request('https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode(dict(q=n + ', Oak Creek, Wisconsin', format='json', limit=2, countrycodes='us')), headers={'User-Agent': 'MOBIlity-app/1.0'}), timeout=40)); time.sleep(1.2)
    j = [m for m in j if m['class'] in ('amenity', 'building')]; print(n, [(m['lat'], m['lon'], m['display_name'][:70]) for m in j[:1]])
    if j: rack(float(j[0]['lat']), float(j[0]['lon']), 'Bike rack, ' + n, 'Oak Creek-Franklin Joint School District', 'City of Oak Creek WI records reply (Safe Routes to School Action Plan), Dec 2026')
addpts(); go('concord_nc', 'City of Concord NC (GIS, records reply)', Rr)
