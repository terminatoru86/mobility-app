"""30 Dec 2026: Coconut Creek FL Smart Growth Transportation Map (records release PRR-2026-1467): existing bike lanes and shared-use paths along named roads, drawn on Census road lines. Future ones left out.
python3 tool/maps_dec30ao.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nS = 'City of Dublin")[0]
exec(_h)
from shapely.geometry import LineString, box
from shapely.ops import unary_union
_m = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'replies_dec30_maps.py')).read(); exec(_m[_m.index('def roads'):_m.index('# --- St. Joseph')])
b = (-80.206, 26.225, -80.155, 26.335); BL = 'Bike lane'
def X(p, q): c = cross(b, p, q); print(p, q, c); return c
ly, w = '%Lyons', '%State Road 7'
at, ck, co, sa, wi, wp, hb = X(ly, '%Atlantic'), X(ly, '%Coconut Creek'), X(ly, '%Copans'), X(ly, '%Sample'), X(ly, '%Wiles'), X(ly, 'Winston Park'), X(ly, '%Hillsboro')
O = []
def add(road, name, f, x0, y0, x1, y1):
    u = unary_union([r.intersection(box(x0, y0, x1, y1)) for r in roads(b, road)]); g = [l for l in (u.geoms if hasattr(u, 'geoms') else [u]) if l.geom_type == 'LineString' and len(l.coords) > 1]
    print(name, len(g), round(sum(l.length for l in g) * 105, 1), 'km'); O.extend((name, f, [(c[0], c[1]) for c in l.coords]) for l in g)
W0, E0 = -80.203, -80.160
add(ly, 'Lyons Road', BL, -80.2, at[1], -80.17, 26.3035)
add('Winston Park', 'Winston Park Boulevard', BL, W0, 26.28, ly and wp[0], 26.31)
add('%Wiles', 'Wiles Road', BL, W0, 26.28, E0, 26.30)
add('%Coconut Creek P', 'Coconut Creek Parkway', BL, -80.195, 26.23, E0, 26.26)
add('%Sample', 'Sample Road path', MU, sa[0], 26.26, E0, 26.285)
add('%Copans', 'Copans Road path', MU, -80.195, 26.25, E0, 26.27)
add('%Hillsboro', 'Hillsboro Boulevard path', MU, W0, 26.31, hb[0], 26.325)
go('coconut_creek_fl', 'City of Coconut Creek FL Smart Growth Transportation Map (records release PRR-2026-1467), Dec 2026', O)
