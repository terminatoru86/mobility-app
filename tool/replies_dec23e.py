"""23 Dec 2026: O'Fallon IL, the one existing on-road facility of the 2024 Bike Trail Master Plan map the app did not have (the other lines were already covered)."""
import sys; X = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
from replies_dec22 import dump
import numpy as np; from shapely.geometry import LineString
C = [((986, 783), (-89.91098, 38.59231)), ((752, 1142), (-89.92908, 38.57056)), ((272, 897), (-89.96621, 38.58538)), ((270, 1140), (-89.96606, 38.57082))]
fx = np.polyfit([a[0] for a, _ in C], [b[0] for _, b in C], 1); fy = np.polyfit([a[1] for a, _ in C], [b[1] for _, b in C], 1)
l = LineString([(float(np.polyval(fx, x)), float(np.polyval(fy, y))) for x, y in [(988, 472), (990, 200), (997, 185), (1010, 178), (1125, 180), (1250, 181), (1463, 187)]])
print(l.length * 95, l.coords[0], l.coords[-1])
if 'LINES' in X: dump('ofallon_il.json', 'ofallonil', [("O'Fallon Troy Road", 'Paved shoulder', l)], "City of O'Fallon IL 2024 Bike Trail Master Plan, existing on-road facilities (linked in the records reply), Dec 2026")
