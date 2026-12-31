"""30 Dec 2026: City of San Dimas CA bike lanes (records release R000399-120126), existing class 2 and 3 only.   python3 tool/maps_dec30ad.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nR_ = lambda n, op")[0]
exec(_h)
X = []
for r in gpd.read_file('/home/claude/gq/sd/SanDimasBikeLanes.shp').itertuples():
    g = r.geometry; n = TT(s_(r.NAME).title())
    if g is None or not n or n in ('None', 'Nan') or str(r.CLASS_E) not in ('2', '3'): continue
    n = re.sub(r'\bAv$', 'Ave', n)
    X += [(n, 'Bike lane' if str(r.CLASS_E) == '2' else RT, [(c[0], c[1]) for c in l.coords]) for l in ([g] if g.geom_type == 'LineString' else g.geoms)]
go('san_dimas_ca', 'City of San Dimas CA bike lanes GIS (records release R000399-120126), Dec 2026', X)
