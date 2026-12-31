"""30 Dec 2026: City of Carlsbad CA (records release R006821-113026: rack inventory, work orders 2023-2025, bike lane striping) and Warrenville IL (release C000580-120326: regional trails).
python3 tool/maps_dec30ai.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nR_ = lambda n, op")[0]
exec(_h)
G = '/home/claude/gq/'; S = 'City of Carlsbad CA GIS files (records release R006821-113026), Dec 2026'
def R(n, t, **k): return {'amenity': 'bicycle_parking', 'bicycle_parking': t, 'name': n, 'operator': 'City of Carlsbad', 'access': 'yes', 'source': S, **k}
TY = {'Inverted U': 'stands', 'Wave': 'wave', 'Wheel Bender': 'wall_loops'}
for r in gpd.read_file(G + 'cb/BikeRackType.shp').itertuples():
    a, o = r.geometry.y, r.geometry.x
    point(round(a, 6), round(o, 6), R('Bike rack, Carlsbad Village' if 33.150 < a < 33.167 and -117.355 < o < -117.340 else 'Bike rack, Carlsbad', TY.get(r.rack_tpe, 'stands')))
for a, o, n, c in ((33.162821, -117.349928, '2727 Roosevelt St', '6'), (33.161986, -117.350588, '2742 State St', '6'), (33.160251, -117.352735, '2775 Carlsbad Blvd', '4')):
    point(a, o, R('Bike racks, ' + n, 'stands', capacity=c, source=S.replace('GIS files', 'work orders 2023-2025')))
addpts()
X = []
for r in gpd.read_file(G + 'cb/BikeLanes.shp').to_crs(4326).itertuples():
    n = s_(r.LOCATION); g = r.geometry
    if g is None or n in ('', '<Null>', 'nan', 'None') or r.UNITTYPE not in ('CW', 'SG'): continue
    n = TT(n.title())
    for p, q in ((r'\bAv$', 'Ave'), (r'\bBl$', 'Blvd'), (r'\bPy$', 'Pkwy'), (r'\bWy$', 'Way')): n = re.sub(p, q, n)
    d = s_(r.DETAILS); f = RT if 'III' in d else 'Bike lane' if 'II' in d else 'Buffered bike lane' if 'uffer' in d else MU if 'Class I ' in d else 'Bike lane'
    X += [(n, f, [(c[0], c[1]) for c in l.coords]) for l in ([g] if g.geom_type == 'LineString' else g.geoms)]
go('carlsbad_ca', S, X)
W = []
for r in gpd.read_file(G + 'wv/9e01287f-5282-4f68-8611-f299c605081f.gdb', layer='Trails').to_crs(4326).itertuples():
    if s_(r.TrailName): W += [(r.TrailName.replace('GWT-IPP', 'Great Western Trail - Prairie Path').replace('Prairie Path - ', 'Illinois Prairie Path, ') if 1 else '', MU, [(c[0], c[1]) for c in l.coords]) for l in r.geometry.geoms]
go('warrenville_il', 'City of Warrenville IL trails GIS (records release C000580-120326), Dec 2026', W)
