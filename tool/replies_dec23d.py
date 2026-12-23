"""23 Dec 2026: pages opened in the browser. Merced CA maps, Salem-Keizer OR layer, Lake Shelbyville IL trails, Myrtle Beach SC beach-access racks."""
import sys, re, json, math, collections, warnings; warnings.filterwarnings('ignore')
X = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
from replies_dec22 import dump, rack, add_pts
from replies_dec21 import P, pts, bad
from shapely.geometry import LineString
from shapely.ops import unary_union
sys.path.insert(0, '/tmp/crawl'); import os; os.chdir('/tmp/crawl'); from cov import *; from vfit import vfit, tg
pts.clear(); I = build({'merced_ca', 'salem_keizer_or_gis', 'lake_shelbyville_il_gis'})
def put(name, key, items, src, own=True):
    O = []; a = b = 0; seen = set()
    for n, t, l in items:
        q = [z for c in l.coords for z in (c[1], c[0])]; L = km(q); a += L
        if L < .02 or frac(I, q) >= .7: continue
        s = sam(q); g = [any(int(KEY(s[i, 0] + u * S, s[i, 1] + v * S)) in seen for u in (-1, 0, 1) for v in (-1, 0, 1)) for i in range(len(s))]
        if L > .1 and sum(g) > .85 * len(g): continue
        seen |= set(map(int, KEY(*s.T))); O.append((n, t, l)); b += L
    print(name, 'in map', round(a, 1), 'km, new', round(b, 1), dict(collections.Counter(o[1] for o in O)))
    if 'LINES' in X and O: dump(name + '.json', key, O, src)
bb = (-120.56, 37.24, -120.38, 37.41); st = [((178, 178, 178), 1.2), ((204, 204, 204), .72), ((178, 178, 178), 1.92)]
C = {(56, 168, 0): 'Bike path', (255, 0, 0): 'Bike lane', (255, 170, 0): 'Bike route'}; it = []; rk = []
for n, c in (('bike2', (37.29, -120.475)), ('bike1', (37.335, -120.475))):
    f = vfit(f'merced/{n}.pdf', 'merc', bb, (13.0, 13.9, .15), st, cen=c, rng_m=3000, box=(16, 16, 770, 590))
    out = lambda x, y: x > 614 and y > 428
    for (cl, w, _), LL in f.L.items():
        if cl in C and w > 3:
            for l in LL:
                if len(l) > 1 and not out(l[0].x, l[0].y): it.append(('Merced ' + C[cl].lower(), C[cl], LineString([f(p) for p in l])))
    import fitz
    for b in f.g.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if s['font'] == 'ESRIDefaultMarker' and s['text'].strip() == 'G':
                    x0, y0, x1, y1 = s['bbox']
                    if not out(x0, y0): rk.append(f(fitz.Point((x0 + x1) / 2, (y0 + y1) / 2)))
put('merced_ca', 'mercedca', it, 'City of Merced CA existing bikeways map, 2013 Bicycle Transportation Plan (linked in the records reply), Dec 2026')
for i, (x, y) in enumerate(rk): P('mercedca', f'bp{i}', y, x, rack('City of Merced CA existing bike parking map, 2013 Bicycle Transportation Plan (linked in the records reply), Dec 2026', 'Bike rack'))
print('merced racks', len(rk))
A = '/tmp/crawl/agd/'; J = lambda k: json.load(open(A + f'd23_{k}.json'))['f']; T = lambda s: (s or '').strip().title()
K = {'Multi-Use Path': 'Shared-use path', 'High-Traffic Street, Bike Lane or Wide Shoulder': 'Bike lane or wide shoulder', 'Medium-Traffic Street, Bike Lane or Wide Shoulder': 'Bike lane or wide shoulder', 'Low-Traffic Street with Bike Lane': 'Bike lane', 'Signed Bike Route': 'Bike route', 'Family Friendly Route': 'Bike route'}
put('salem_keizer_or_gis', 'salemkeizeror', [(T(x['attributes']['ROAD_NAME']) or T(x['attributes']['FENAME'] + ' ' + (x['attributes']['FETYPE'] or '')) or 'Salem area bikeway', K[x['attributes']['MapType']], LineString(p)) for x in J('salem') if x['attributes']['MapType'] in K and x.get('geometry') for p in x['geometry']['paths'] if len(p) > 1],
    'Mid-Willamette Valley Council of Governments bike map 2016 (linked by the City of Salem OR in the records reply), Dec 2026')
put('lake_shelbyville_il_gis', 'lakeshelbyvilleil', [(x['attributes']['TrailName'].strip(), 'Mountain bike trail' if M else 'Shared-use path', LineString(p)) for x in J('shelb') for M in [not re.search('Dacey|Bike Route', x['attributes']['TrailName'])] if re.search('Dacey|Bike Route|AG Pass|Skills|Pump|Boulder Loop|Split Rock', x['attributes']['TrailName']) and x.get('geometry') for p in x['geometry']['paths'] if len(p) > 1],
    'US Army Corps of Engineers, Lake Shelbyville hiking and biking trails, public GIS layer (referred by the City of Shelbyville IL), Dec 2026')
D = json.load(open('mob_tiger_local.json'))
if 'myrt' not in D: tg('myrt', '-78.94,33.655,-78.80,33.77'); D = json.load(open('mob_tiger_local.json'))
S1 = lambda f: unary_union([LineString(p) for _, m, Q in D['myrt'] if m and f(m) for p in Q or []]); oc = {k: S1(lambda m, k=k: re.match(rf'{k} Ocean B', m)) for k in 'NS'}
od = lambda n: f'{n}' + ('th' if 10 < n % 100 < 14 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')); m = 0
for sfx, L in (('N', [1, 2, 3, 4, 5, 6, 7, 8, 9, 34, 39, 41, 43, 44, 46, 48, 49, 51, 63, 66, 78, 79, 82]), ('S', [9, 16, 25, 29])):
    for n in L:
        g = S1(lambda q: re.fullmatch(rf'{od(n)} Ave {sfx}', q))
        if g.is_empty or oc[sfx].is_empty or g.distance(oc[sfx]) > .0004: print('no crossing', n, sfx); continue
        c = g.intersection(oc[sfx].buffer(.0004)).centroid; P('myrtlebeachsc', f'ba{n}{sfx}', c.y, c.x, rack('City of Myrtle Beach SC web page (linked in the records reply), Dec 2026', f'Bike rack at the beach access, {od(n)} Avenue {"North" if sfx == "N" else "South"}')); m += 1
print('myrtle racks', m, 'all', len(pts), bad[:2])
if 'ADD' in X: print('added, dup', add_pts.add(pts, 8))
