"""22 Dec 2026 (night): Farmington UT cycleways (city mobile map package) and Detroit Lakes MN bike path map 2017."""
import sys, re, json, math, warnings; warnings.filterwarnings('ignore')
X = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
from replies_dec22 import dump
sys.path.insert(0, '/tmp/crawl'); from cov import *
import fitz, gx, cv2; from shapely.geometry import LineString
from fut2 import O2
I = build({'farmington_ut', 'detroit_lakes_mn'}); O = []; tot = 0
for n, cl, t, mi, k, parts in O2:
    if t != 'cycleway': continue
    for p in parts:
        G = LineString([(b, a) for a, b in p]); q = [z for a, b in p for z in (a, b)]; tot += km(q)
        if km(q) > .02 and frac(I, q) < .7: O.append((re.sub(r'^[\d.]+\s*', '', n).strip() if 're' in globals() else n, 'Mountain bike trail' if cl == 'mountain bike' else 'Shared-use path', G))
print('farmington', len(O), 'new km', round(sum(km([z for x, y in g.coords for z in (y, x)]) for *_, g in O), 1), 'of', round(tot, 1), sorted({o[0] for o in O}))
if 'LINES' in X: dump('farmington_ut.json', 'farmingtonut', O, 'City of Farmington UT trails mobile map (records reply), bike trails, Dec 2026')
S = np.load('/tmp/crawl/dlfit.npy'); w, s, KX, KY = -96.02, 46.68, math.cos(math.radians(46.8)) * 111320, 110570
def F(p):
    x, y = p.x - S[4], -p.y - S[5]; a, b = S[0] * math.cos(S[1]), S[0] * math.sin(S[1]); return (w + (a * x - b * y + S[2]) / KX, s + (b * x + a * y + S[3]) / KY)
C = {(255, 0, 0): 'Detroit Lakes city bike trail', (255, 127, 0): 'Becker County bike trail', (255, 0, 255): 'Heartland State Trail'}
g = fitz.open('/tmp/crawl/f/4cb6d2d0f6b8.pdf')[0]; O = []; tot = {}
for (c, wd, _), L in gx.lines(g).items():
    if c not in C or wd < 3: continue
    for l in L:
        m = l[len(l) // 2]
        if 290 < m.x < 520 and 640 < m.y < 700 or 110 < m.x < 300 and 380 < m.y < 420 and c[2] or 570 < m.x < 740 and 680 < m.y < 710 and c[2]: continue
        G = LineString([F(p) for p in l]); q = [z for x, y in G.coords for z in (y, x)]; tot[C[c]] = tot.get(C[c], 0) + km(q)
        if km(q) > .02 and frac(I, q) < .7: O.append((C[c], 'Shared-use path', G))
print('detroit lakes', len(O), round(sum(km([z for x, y in g.coords for z in (y, x)]) for *_, g in O), 1), {k: round(v / 1.609, 1) for k, v in tot.items()})
Z = .05; T = json.load(open('/tmp/crawl/mob_tiger_local.json'))['dl']; im = np.full((1350, 1150, 3), 255, np.uint8)
px = lambda x, y: (int(((x + 95.95) * KX) * Z * 1.05), int(((46.905 - y) * KY) * Z * 1.05))
for _, n, P in T:
    for p in P or []: cv2.polylines(im, [np.array([px(*a[:2]) for a in p], np.int32)], False, (190, 190, 190))
for n, _, G in O: cv2.polylines(im, [np.array([px(*a) for a in G.coords], np.int32)], False, (0, 0, 220) if 'city' in n else (200, 0, 200) if 'Heart' in n else (0, 140, 255), 2)
cv2.imwrite('/tmp/crawl/dl_ov.png', im)
if 'LINES' in X: dump('detroit_lakes_mn.json', 'detroitlakesmn', O, 'City of Detroit Lakes MN bike path map 2017 (linked by Becker County in the records reply), Dec 2026')
