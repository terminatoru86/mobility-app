"""22 Dec 2026 (night): picture-type map PDFs behind the reply links, placed by their street names on the Census streets (af.py), existing routes only."""
import sys, warnings; warnings.filterwarnings('ignore')
X = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
from replies_dec22 import dump
sys.path[:0] = ['/tmp/crawl', '/tmp/mf']; from af import *; from cov import *
from PIL import Image, ImageDraw
D = ' (map linked in the records reply, placed on the streets), Dec 2026'
SU, BL, BR = 'Shared-use path', 'Bike lane', 'Bike route'
M = [('ashwaubenon_wi', '34e3d103993a', 0, '-88.13,44.44,-88.01,44.53', {}, {(242, 110, 38): ('Ashwaubenon trail', SU), (0, 112, 255): ('Ashwaubenon bike lane', BL)}, [(.80, .70, 1, 1)], 'Village of Ashwaubenon WI trails, parks and bike lanes 2026', 1.5),
     ('willmar_mn', '0856de2dc3f2', 0, '-95.13,45.06,-94.97,45.18', {}, {(108, 0, 249): ('Willmar bike trail', SU), (0, 216, 0): ('Willmar bike road route', BR)}, [(.70, .74, 1, .90)], 'City of Willmar MN bike trails map', 5),
     ('modesto_ca', '61e75580d794', 38, '-121.11,37.57,-120.89,37.74', dict(sc=(21, 31), it=150000), {(227, 36, 23): ('Modesto bike route', BR), (0, 197, 255): ('Modesto bike lane', BL), (0, 77, 168): ('Modesto buffered bike lane', 'Buffered bike lane'), (26, 128, 51): ('Modesto shared-use path', SU), (76, 230, 0): ('Modesto separated bikeway', 'Separated bikeway')}, [(0, 0, .20, 1), (.655, .70, 1, 1)], 'City of Modesto CA non-motorized transportation plan 2024, existing bikeways', 1.5),
     ('manteca_ca', 'd186c64836f6', 33, '-121.34,37.74,-121.13,37.87', dict(sc=(12, 30), it=150000), {(197, 0, 255): ('Manteca bike lane', 'Bike lane (Class II)'), (255, 124, 24): ('Manteca bike route', 'Bike route (Class III)'), (76, 230, 0): ('Manteca bike path', 'Shared-use path (Class I)')}, [(.80, .20, 1, .40)], 'City of Manteca CA bicycle master plan, existing route system', 1.1),
     ('hollister_ca', '616267f0c750', 0, '-121.46,36.80,-121.33,36.90', dict(sc=(10, 22), it=100000), {(168, 0, 0): ('Hollister bike lane', 'Bike lane (Class II)'), (179, 0, 0): ('Hollister bike lane', 'Bike lane (Class II)'), (170, 0, 0): ('Hollister bike lane', 'Bike lane (Class II)')}, [(0, .72, .30, 1)], 'City of Hollister CA figure 3-5, existing bikeways', .9)]
I = build({m[0] for m in M})
for k, h, pg, bb, kw, cs, ex, src, mw in M:
    if k == 'hollister_ca':
        g, _ = upright(fitz.open(path(h)), pg); print([(a, round(sum(abs(q - p) for l in b for p, q in zip(l, l[1:])))) for a, b in lines(g).items() if a[0][0] > 120 and a[0][0] > a[0][1] + 50 or a[0][1] > a[0][2] + 60][:8])
    box = None if k != 'modesto_ca' else (158, 12, 792, 550)
    f = fit(h, pg, bb, box, rc=None if k in ('ashwaubenon_wi', 'brookings_sd', 'hollister_ca') else set(cs) if k != 'willmar_mn' else {(108, 0, 249), (0, 216, 0), (171, 173, 176)}, **kw)
    g, _ = upright(fitz.open(path(h)), pg); W, H = g.rect.width, g.rect.height; O = []
    for (c, w, d), L in lines(g).items():
        if c not in cs or w < mw: continue
        for l in L:
            m = l[len(l) // 2]
            if any(a * W <= m.x <= cc * W and b * H <= m.y <= dd * H for a, b, cc, dd in ex): continue
            G = LineString([f(p) for p in l]); q = [z for x, y in G.coords for z in (y, x)]
            if km(q) > .02 and frac(I, q) < .7: O.append((*cs[c], G))
    print(k, len(O), 'new km', round(sum(km([z for x, y in g.coords for z in (y, x)]) for *_, g in O), 1))
    w, s, e, n = map(float, bb.split(',')); c = math.cos(math.radians((s + n) / 2)); Z = 1300 / max((e - w) * c, (n - s)); px = lambda p: ((p[0] - w) * c * Z, (n - p[1]) * Z)
    im = Image.new('RGB', (int((e - w) * c * Z), int((n - s) * Z)), 'white'); dr = ImageDraw.Draw(im)
    for l, nm, P in json.load(open('/tmp/crawl/mob_tiger_local.json'))['af_' + h]:
        for p in P or []: dr.line([px(q) for q in p], fill=(150, 150, 150))
    for _, t, G in O: dr.line([px(p) for p in G.coords], fill=(220, 0, 0) if 'path' in t else (0, 0, 220), width=2)
    im.save(f'/tmp/crawl/aa_{k}.png')
    if 'LINES' in X and O: dump(k + '.json', k.replace('_', ''), O, src + D)
