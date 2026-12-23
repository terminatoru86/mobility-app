"""22 Dec 2026 (night): map PDFs that carry their own coordinates, found behind the links of the replies (+ Concord MA shapefiles)."""
import sys, re, warnings; warnings.filterwarnings('ignore')
X = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
from replies_dec22 import dump, rack, add_pts
from replies_dec21 import P, pts, bad
from replies_dec16 import rep
sys.path.insert(0, '/tmp/crawl'); import fitz, ext as E; from cov import *; from gx import path, georef
import geopandas as gpd
pts.clear(); D = ' (map linked in the records reply), Dec 2026'
E.E['oroville_ca'] = ('4ecb2d224ba1', {(0, 92, 230): ('Oroville bike path', 'Shared-use path (Class I)'), (132, 0, 168): ('Oroville bike lane', 'Bike lane (Class II)')}, [(1740, 1490, 2600, 1730)], 0)
SRC = {'atascadero_ca': 'City of Atascadero CA General Plan figure 6-2, existing routes', 'ham_lake_mn': 'City of Ham Lake MN bike facilities map 2026, existing', 'butte_silver_bow_mt': 'Butte-Silver Bow MT greenway map', 'lynden_wa': 'City of Lynden WA parks and trails network 2021',
       'whidbey_kettles_wa': 'Kettles Trails map, Whidbey Island WA 2024', 'jackson_mo': 'City of Jackson MO recreation trails completed', 'fairmont_mn': 'City of Fairmont MN existing trail network', 'blair_ne_2025': 'City of Blair NE walking and biking trail system 2025', 'oroville_ca': 'City of Oroville CA bicycle transportation plan, existing Class I and II'}
I = build(set(SRC) | {'concord_ma'})
def ext4(k):
    if k != 'oroville_ca': return E.ext(k)
    h, cs, bx, mn = E.E[k]; d = fitz.open(path(h)); f = georef(d, 25); O = []
    for (c, w, ds), L in E.lines(d[25]).items():
        for l in L:
            m = l[len(l) // 2]
            if c in cs and not (bx[0][0] <= m.x and bx[0][1] <= m.y): O.append((*cs[c], E.LineString([f(p) for p in l]), l))
    return O
NOB = None
def rows(k):
    o = []
    for n, t, g, l in ext4(k):
        q = [z for x, y in g.coords for z in (y, x)]
        if km(q) < .005 or frac(I, q) >= .7: continue
        if k == 'whidbey_kettles_wa' and any(nb.distance(g.interpolate(.5, True)) < .00012 for nb in NOB): continue
        o.append((n, t, g))
    return o
d = fitz.open(path('c0213d38b919')); f = georef(d, 0)
NOB = [E.LineString([f(p) for p in l]) for (c, w, _), L in E.lines(d[0]).items() if c == (255, 255, 0) and w >= 2.5 for l in L]
for k in SRC:
    r = rows(k); print(k, len(r), round(sum(km([z for x, y in g.coords for z in (y, x)]) for *_, g in r), 1))
    if 'LINES' in X and len(r) > 1: dump(k + '.json', k.replace('_', ''), r, SRC[k] + D)
rd = lambda n: gpd.read_file(f'/tmp/crawl/conc/{n}.shp').set_crs(2249, allow_override=True).to_crs(4326)
L = [(n, 'Shared-use path', q) for s, n in (('concord_bfrt', 'Bruce Freeman Rail Trail'), ('reformatory_branch', 'Reformatory Branch Trail')) for g in rd(s).geometry for q in getattr(g, 'geoms', [g])]
L = [(n, t, E.LineString([c[:2] for c in g.coords])) for n, t, g in L]; L = [r for r in L if frac(I, [z for x, y in r[2].coords for z in (y, x)]) < .7]
print('concord', len(L), round(sum(km([z for x, y in g.coords for z in (y, x)]) for *_, g in L), 1))
if 'LINES' in X and len(L) > 1: dump('concord_ma.json', 'concordma', L, 'Town of Concord MA records reply PRR2026-1085 (shared folder), Dec 2026')
C = 'Town of Concord MA records reply PRR2026-1085 (shared folder), Dec 2026'
for i, r in rd('bicycle_racks').iterrows(): P('concordma', f'r{i}', r.geometry.centroid.y, r.geometry.centroid.x, rack(C, 'Bike rack' + (' - ' + r.location if isinstance(r.location, str) else '')))
for i, r in rd('bicycle_repair_stand').iterrows(): P('concordma', f's{i}', r.geometry.centroid.y, r.geometry.centroid.x, rep(C, 'Bike repair stand'))
NB = dict(zip([2, 3, 4, 5, 6, 7, 9, 10, 11, 13, 14, 15, 16, 17, 20, 22, 23, 25, 27, 28, 29, 30], ['Leisure Center', 'Meadow Hill Aquatic Center', 'Meadow Hill Park', 'Sports Center', 'Techny Prairie', 'YMCA', 'Greenbriar School', 'Meadowbrook School', 'Westmoor School', 'Woodoaks', 'Stanley Field School', 'Wescott School', 'Northbrook Jr. High', 'Temple Beth El', 'Garden Fresh', 'REI / Whole Foods', 'Sunset Foods', 'Baskin Robbins', 'Butterfields / Goodwill', 'Village Hall', 'Northbrook Library', 'Metra station']))
d = fitz.open(path('706661a4c2aa')); g = d[0]; f = georef(d, 0); W = g.get_text('words')
for w in W:
    if re.fullmatch(r'\d{1,2}', w[4]):
        c = fitz.Point((w[0] + w[2]) / 2, (w[1] + w[3]) / 2)
        if c.x > 960 or not any(p.get('fill') and 15 < p['rect'].width < 20 and p['rect'].contains(c) for p in g.get_drawings()): continue
        n = int(w[4]); nm = NB.get(n) or {(19, True): 'Northbrook Court', (19, False): 'Shabonee School'}.get((n, c.x > 500)) or {(8, True): 'Glenbrook North High School', (8, False): 'Maple School'}.get((n, c.y > 560))
        if nm: x, y = f(c); P('northbrookil', f'n{n}{round(c.x)}', y, x, rack('Village of Northbrook IL bike rack location map' + D, 'Bike rack - ' + nm))
d = fitz.open(path('f00a6493841e')); g = d[0]; f = georef(d, 0); n = 0
for b in g.get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            if s['font'].startswith('ESRIDefaultMarker') and s['color'] == 11075814:
                c = fitz.Point((s['bbox'][0] + s['bbox'][2]) / 2, (s['bbox'][1] + s['bbox'][3]) / 2)
                if 560 < c.x < 2140 and 60 < c.y < 1660: x, y = f(c); P('melrosema', f'm{round(c.x)}_{round(c.y)}', y, x, rack('City of Melrose MA bike rack location map 2019' + D, 'Bike rack')); n += 1
print('melrose', n, 'points', len(pts), bad[:3])
if 'ADD' in X: print('added, dup', add_pts.add(pts, 12))
