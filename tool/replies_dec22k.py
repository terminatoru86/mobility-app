"""22 Dec 2026 (night): Riverside MO trails (city's own My Maps), Hubbardston MA Main Street shared-use path, racks named in replies (River Grove IL, Riverside MO, Cambridge VT)."""
import sys, json, gzip, glob, base64, re, math
if len(sys.argv) < 2: sys.argv.append('x')
from replies_dec22 import *
from replies_dec21 import geo2, pts, bad
from shapely.geometry import LineString
from shapely.ops import linemerge, substring
from shapely.strtree import STRtree
src = open(__file__.replace('22k', '22i')).read(); exec(src[src.index('D = '):src.index('load([(')])
def dec(s):
    o = []; v = []; r = k = 0
    for c in s.encode():
        c -= 63; r |= (c & 31) << k; k += 5
        if c < 32: v.append(~(r >> 1) if r & 1 else r >> 1); r = k = 0
    y = x = 0
    for a, b in zip(v[::2], v[1::2]): y += a; x += b; o.append((x / 1e5, y / 1e5))
    return o
load([(-94.8, 39.1, -94.5, 39.35), (-72.1, 42.4, -71.9, 42.6)], ('riverside_mo.json', 'hubbardston_ma.json'))
NM = {'PlatteLandingPark': 'Platte Landing Park trail', 'EnglishLandingS': 'English Landing Park trail (south)', 'EnglishLandingN': 'English Landing Park trail (north)', '152HwyTrail': 'Highway 152 Trail', 'SouthernPlattePass': 'Southern Platte Pass', 'KCK_Connect': 'Kansas City KS connector', 'RennerBrennerPark': 'Renner Brenner Park loop', 'Missouri Riverfront': 'Missouri Riverfront Trail', 'Linear': 'Linear Trail', 'Horizons Pkwy': 'Horizons Parkway Trail', 'Trail Extension': 'Vivion Road Trail extension', 'MRT to Trailhead': 'Missouri Riverfront Trail - trailhead link', 'MRT to EHY': 'Missouri Riverfront Trail to E.H. Young Park', '0.8onMRTtoEHY': 'x'}
rv = []
for l in base64.b64decode(open('/tmp/aud/riv.b64').read()).decode().split('\n'):
    n, p = l.split('\t'); b = re.sub(r'\s*\(.*', '', n); b = 'E.H. Young Park loop' if b.startswith('EHYoung') else 'Renner Brenner Park loop' if b.startswith('RennerB') else NM.get(b, b)
    if b != 'x' and 'in Riverside' not in b: rv.append((b, 'Shared-use trail', LineString(dec(p))))
print(len(rv), round(sum(kmc(list(r[2].coords)) for r in rv), 1)); rv = fresh(rv)
T = json.load(open(D + 'mob_tiger9.json'))['hub']; print(sorted({n for l, n, p in T if n})[:80])
R = lambda w, n: rack(f'{w} records reply (place named in the reply), Dec 2026', n)
W = 'Village of River Grove IL'
for q, n in (('Thatcher Woods', 'Thatcher Woods Park'), ('Lions Park', 'Lions Park'), ('Trumbull Park', 'Trumbull Park'), ('Scheltens Field', 'Scheltens Field'), ('River Grove station', 'River Grove Metra (covered / rental spaces)')): geo2(q, 'River Grove, IL', 'rivergroveil', R(W, f'Bike rack - {n}'), poi=True)
geo2('Riverside Community Center aquatic center', 'Riverside, MO', 'riversidemo', R('City of Riverside MO', 'Bike rack - Aquatic Center (4 spaces)'), poi=True)
geo2('Cambridge Junction Covered Bridge', 'Cambridge, VT', 'cambridgevt', R('Town of Cambridge VT', 'Bike rack - Cambridge Junction rail trail park'), poi=True)
print('points', pts, 'bad', bad)
if 'LINES' in sys.argv: dump('riverside_mo.json', 'riversidemo', rv, 'City of Riverside MO records reply (city trail map), Dec 2026')
if 'ADD' in sys.argv: print('added, dup', add_pts.add(pts, 8))
