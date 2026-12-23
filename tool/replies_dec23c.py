"""23 Dec 2026: Hanover NH, existing bike facilities drawn from Figure 56 of the town's Walk Bike Plan, on Census street lines."""
import sys, json, warnings; warnings.filterwarnings('ignore')
X = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
from replies_dec22 import dump
from shapely.geometry import LineString, box
from shapely.ops import unary_union, linemerge
sys.path.insert(0, '/tmp/crawl'); from cov import *
D = json.load(open('/tmp/crawl/mob_tiger_local.json'))['hano']; I = build({'hanover_nh'}); O = []
def st(n, bb):
    g = unary_union([LineString(p) for _, m, Q in D if m == n for p in Q or [] if n or abs(LineString(p).bounds[2] - LineString(p).bounds[0]) < .003]).intersection(box(*bb)); g = linemerge(g) if g.geom_type == 'MultiLineString' else g; return list(getattr(g, 'geoms', [g]))
for n, lab, t, bb in [('W Wheelock St', None, 'Bike lane', (-72.2975, 43.70, -72.29148, 43.71)), ('E Wheelock St', None, 'Bike lane', (-72.28776, 43.70, -72.2830, 43.71)),
    ('Valley Rd', None, 'Advisory bike lane', (-72.283, 43.70, -72.2759, 43.71)), ('Lebanon St', None, 'Shared lane', (-72.2894, 43.6991, -72.2829, 43.702)), ('Tuck Dr', None, 'Shared lane', (-72.3, 43.70, -72.289, 43.71))]:
    for l in st(n, bb):
        if l.is_empty or l.geom_type != 'LineString': continue
        q = [z for x, y in l.coords for z in (y, x)]; print(lab or n, t, round(km(q), 2), 'already', round(frac(I, q), 2), [round(v, 4) for v in l.bounds])
        if km(q) > .03 and frac(I, q) < .7: O.append((lab or n, t, l))
if 'LINES' in X and O: dump('hanover_nh.json', 'hanovernh', O, 'Town of Hanover NH Walk Bike Plan, Figure 56 existing bike network (linked in the records reply), Dec 2026')
