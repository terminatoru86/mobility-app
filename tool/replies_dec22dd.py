"""22 Dec 2026 (night): hand-marked maps. Chowchilla CA, Frankenmuth MI (streets), Malden MA (downtown racks)."""
import sys, warnings; warnings.filterwarnings('ignore')
X = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
from replies_dec22 import dump, rack, add_pts
from replies_dec21 import P, pts, bad
from replies_dec16 import rep
sys.path.insert(0, '/tmp/crawl'); from cov import *
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union, linemerge
T = json.load(open('/tmp/crawl/mob_tiger_local.json')); pts.clear()
def st(k, ns, bb): 
    g = unary_union([LineString(p) for _, n, Q in T[k] if n in ns for p in Q or []]).intersection(box(*bb)); g = linemerge(g) if g.geom_type != 'LineString' else g
    return list(getattr(g, 'geoms', [g]))
BL, BR = 'Bike lane (Class II)', 'Bike route (Class III)'
R = {'chowchilla_ca': ('chow', 'City of Chowchilla CA records reply #26-140, existing bike facilities marked by the city, Dec 2026', [
        (['N 3rd St', 'S 3rd St', 'W 3rd St'], (-120.2662, 37.1147, -120.2532, 37.1265), BR), (['N 5th St', 'S 5th St', 'W 5th St'], (-120.268, 37.1155, -120.2567, 37.1252), BR),
        (['N 11th St', 'S 11th St'], (-120.2732, 37.1124, -120.2626, 37.1211), BR), (['Kings Ave', 'W Kings Ave'], (-120.2723, 37.1147, -120.26187, 37.12292), BL),
        (['Santa Cruz Blvd', 'Santa Cruz Bvd'], (-120.29, 37.1127, -120.28, 37.1201), BL), (['Washington Rd'], (-120.2822, 37.112, -120.2741, 37.114), BL)]),
     'frankenmuth_mi': ('frank', 'City of Frankenmuth MI bicycle map (linked in the records reply), Dec 2026', [
        (['W Genesee St', 'E Genesee St'], (-83.7548, 43.335, -83.7222, 43.337), 'Bike lane'), (['W Schleier St', 'E Schleier St'], (-83.7484, 43.339, -83.7400, 43.340), 'Bike lane'), (['Mayer Rd'], (-83.756, 43.329, -83.754, 43.336), 'Bike lane')]),
     'san_juan_island_wa': ('sji', 'Town of Friday Harbor WA records reply #2026-71, San Juan Island bike map brochure (roads with shoulders), Dec 2026', [
        (['Roche Harbor Rd'], (-123.16, 48.54, -123.02, 48.62), 'Paved shoulder (3-4 ft)'), (['Beaverton Valley Rd'], (-123.11, 48.538, -123.036, 48.548), 'Paved shoulder (2-3 ft)'),
        (['Cattle Point Rd'], (-123.04, 48.4857, -123.02, 48.5218), 'Paved shoulder (3-4 ft)')])}
I = build(set(R))
for k, (t, src, L) in R.items():
    O = []
    for ns, bb, ty in L:
        for g in st(t, ns, bb):
            q = [z for x, y in g.coords for z in (y, x)]; print(k, ns[0], round(km(q), 2), 'already', round(frac(I, q), 2))
            if km(q) > .02 and frac(I, q) < .7: O.append((ns[0].split(' ', 1)[1] if ns[0][:2] in ('N ', 'W ') else ns[0].replace('Bvd', 'Blvd'), ty, g))
    if 'LINES' in X and O: dump(k + '.json', k.replace('_', ''), O, src)
P('frankenmuthmi', 'r1', 43.325154, -83.738310, rep('City of Frankenmuth MI bicycle map (linked in the records reply), Dec 2026', 'Bike repair station and pump'))
C = [((118, 495), (-71.07342, 42.42733)), ((1395, 690), (-71.06829, 42.42669)), ((110, 770), (-71.07353, 42.4265)), ((598, 803), (-71.07152, 42.42641)), ((1310, 888), (-71.06865, 42.42613)), ((1552, 985), (-71.06764, 42.42579)), ((1040, 590), (-71.06971, 42.42705))]
k = math.cos(math.radians(42.4265)); A = []; B = []
for (x, y), (lo, la) in C: A += [[x, y, 1, 0], [-y, x, 0, 1]]; B += [lo * k, la]
s = np.linalg.lstsq(np.array(A, float), np.array(B), rcond=None)[0]; r = (np.array(A) @ s - B) * 111000; print('malden residuals m', np.round(r.reshape(-1, 2), 1).tolist())
S = 'City of Malden MA records reply 2026-0585, downtown bike rack map, Dec 2026'
for i, (x, y) in enumerate([(975, 570), (994, 572), (1012, 575), (563, 819), (574, 834), (588, 846), (1301, 944), (1314, 935), (1325, 924), (706, 558), (926, 596), (1385, 674), (1505, 727)]):
    P('maldenma', f'd{i}', float(np.array([-y, x, 0, 1]) @ s), float(np.array([x, y, 1, 0]) @ s) / k, rack(S, 'Bike rack'))
P('torranceca', 'mkg', 33.84284, -118.32976, dict(rack('City of Torrance CA records reply, Dec 2026', 'Bike lockers (8), Mary K. Giordano Regional Transit Center')))
print(len(pts), bad[:2], pts[1], pts[-1])
if 'ADD' in X: print('added, dup', add_pts.add(pts, 8))
