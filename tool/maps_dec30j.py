"""30 Dec 2026: Burlingame CA (GIS shapefiles: racks, streets with bike lanes), Logan UT (master plan map 2.1, vector) and Dallas OR (Rickreall Creek Trail System map, vector).
What the app has already is skipped.   python3 tool/maps_dec30j.py <folder of linked_layers> [fit|write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30i.py')).read().split("\np_ = lambda")[0]
exec(_h)
U = '/mnt/user-data/uploads/Downloads/'; col = lambda c: tuple(round(v, 2) for v in c or ())
def vec(path, page, want, f):
    R = []
    for q in pymupdf.open(U + path)[page].get_drawings():
        r = want(col(q.get('color')), round(q.get('width') or 0, 2), q.get('dashes') or '[] 0', q['rect'], q['type'])
        if not r: continue
        pts = []
        for it in q['items']:
            s = [(p.x, p.y) for p in it[1:] if hasattr(p, 'x')]
            if it[0] == 'c': a, b, e, d = s; s = [tuple((1 - t) ** 3 * a[i] + 3 * (1 - t) ** 2 * t * b[i] + 3 * (1 - t) * t * t * e[i] + t ** 3 * d[i] for i in (0, 1)) for t in [j / 8 for j in range(9)]]
            if len(s) < 2: continue
            if pts and math.hypot(pts[-1][-1][0] - s[0][0], pts[-1][-1][1] - s[0][1]) < .05: pts[-1] += s[1:]
            else: pts.append(list(s))
        for l in pts:
            l = [f(*p) for p in l]
            if len(l) > 1: R.append((r[0], r[1], list(LineString(l).simplify(.00002).coords)))
    print(path[:20], len(R), {t: round(sum(km(x[2]) for x in R if x[1] == t), 1) for t in {x[1] for x in R}}); return R
s_ = 72 / 118   # Logan drawing read at 1300 px for 792 pt
q_ = lambda x, y: (x * 792 / 1300, y * 792 / 1300)
f = fitcp((-111.90, 41.68, -111.77, 41.79), [(q_(370, 636), '% 1000 W', '% 200 N'), (q_(545, 510), '%Main St', '% 1000 N'), (q_(540, 636), '%Main St', '% 200 N'), (q_(467, 507), '% 400 W', '% 1000 N'), (q_(573, 510), '% 200 E', '% 1000 N'), (q_(573, 446), '% 200 E', '% 1400 N'), (q_(735, 512), '% 1200 E', '% 1000 N'),
    (q_(467, 636), '% 400 W', '% 200 N'), (q_(552, 719), '% 100 E', '% 300 S'), (q_(655, 592), '% 700 E', '% 500 N'), (q_(372, 765), '% 1000 W', '% 600 S'), (q_(382, 505), '% 1000 W', '% 1000 N')])
LG = {(.32, .52, .2): ('', MU), (.2, .65, .92): ('', 'Bike lane'), (.92, .79, .27): ('', RT)}
R1 = vec('Logan Bicycle & Pedestrian Master Plan  - Existing Bike Paths Pg 22-23.pdf', 0, lambda c, w, d, r, t: LG.get(c) if t == 's' and w == 1.01 and not (r.x0 > 465 and r.y0 > 540) else None, f)
z_ = lambda x, y: (x * 1008 / 1286, y * 1008 / 1286)
f2 = fitcp((-123.35, 44.90, -123.27, 44.95), [(z_(162, 268), '%James Howe Rd', '%Ellendale Ave'), (z_(473, 289), '%Levens St', '%Ellendale Ave'), (z_(614, 270), '%Orchard Dr', '%Ellendale Ave'), (z_(766, 247), '%Polk Station Rd', '%Ellendale Ave'), (z_(813, 237), '%La Creole Dr', '%Ellendale Ave'), (z_(1132, 300), '%Fir Villa Rd', '%Ellendale Ave'),
    (z_(550, 470), '%Jefferson St', '%Mill St'), (z_(521, 470), '%Main St', '%Mill St'), (z_(521, 520), '%Main St', '%Washington St'), (z_(1132, 530), '%Fir Villa Rd', '%Miller Ave'), (z_(521, 626), '%Main St', '%Birch St'), (z_(670, 332), '%Uglow Ave', '%Hankel St'), (z_(905, 550), '%Godsey Rd', '%Miller Ave')], 60)
R2 = vec('RCTS Map.pdf', 0, lambda c, w, d, r, t: ('Rickreall Creek Trail', MU) if c == (.94, .4, .15) and w == 2.78 and t == 's' and not (r.x0 > 715 and r.y0 > 460) else None, f2)
if 'fit' in sys.argv: sys.exit()
Z = '/home/claude/att5/bur/'; S = 'City of Burlingame CA records reply (GIS), Dec 2026'
def nearest(lo, la):
    j = json.load(urllib.request.urlopen(urllib.request.Request('https://nominatim.openstreetmap.org/reverse?' + urllib.parse.urlencode(dict(lat=la, lon=lo, format='json', zoom=17)), headers={'User-Agent': 'MOBIlity-app/1.0'}), timeout=40)); time.sleep(1.2)
    a = j.get('address', {}); return a.get('park') or a.get('leisure') or a.get('amenity') or a.get('road') or 'Burlingame'
import urllib.parse
for _, r in gpd.read_file(Z + 'Park_Infrastructure_Bike_Racks.shp').to_crs(4326).iterrows():
    if r.Permanent1 != 'Yes' or not hasattr(r.geometry, 'x'): continue
    rack(r.geometry.y, r.geometry.x, 'Bike rack, ' + nearest(r.geometry.x, r.geometry.y), 'City of Burlingame', S)
Rb = []
for _, r in gpd.read_file(Z + 'Street_Classifications.shp').to_crs(4326).iterrows():
    g = r.geometry
    for l in ([g] if g.geom_type == 'LineString' else g.geoms): Rb.append((TT(r.rd_name.title()), 'Bike lane', list(l.coords)))
addpts(); go('burlingame_ca', 'City of Burlingame CA (GIS, records reply)', Rb)
go('logan_ut', 'City of Logan UT Bicycle and Pedestrian Master Plan map, existing bikeways', R1, True)
go('dallas_or', 'City of Dallas OR, Rickreall Creek Trail System map', R2)
