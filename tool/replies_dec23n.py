"""24 Dec 2026: Pacoima Wash bike path, San Fernando CA (records reply maps: existing Class I path beside the wash, 4th St to 8th St),
drawn along the Census line of the wash, because the city's maps are PDF only."""
import sys, urllib.parse; YY = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
from replies_dec23i import *
from shapely.geometry import MultiLineString
from shapely.ops import substring
sys.path.insert(0, '/tmp/aud'); from ag import J as AJ
r = AJ('https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Hydro/MapServer/0/query?' + urllib.parse.urlencode(dict(where="NAME='Pacoima Wash'", geometry='-118.45,34.27,-118.40,34.31', geometryType='esriGeometryEnvelope', inSR=4326, outSR=4326, outFields='NAME', geometryPrecision=6)))
w = max((LineString(p) for f in r['features'] for p in f['geometry']['paths']), key=lambda l: l.bounds[3])
R_ = json.load(open('/tmp/crawl/mob_tiger_local.json'))['sanfer']
def cut(n):
    s = MultiLineString([p for _, m, P in R_ if m == n for p in P or [] if len(p) > 1]); q = w.intersection(s); b = min((g for g in getattr(q, 'geoms', [q]) if not g.is_empty), key=lambda g: 0, default=None)
    if b is None: a = min(range(1001), key=lambda i: s.distance(w.interpolate(i / 1000, True))); print(n, 'nearest', round(s.distance(w.interpolate(a / 1000, True)) * 1e5), 'm'); return a / 1000 * w.length
    return w.project(b)
a, b = sorted((cut('4th St'), cut('8th St'))); l = substring(w, a, b); K = km([z for x, y in l.coords for z in (y, x)]); print(round(K, 2), list(l.coords)[0], list(l.coords)[-1])
if 'LINES' in YY: dump('san_fernando_ca_path.json', 'sanfernandoca', [('Pacoima Wash Bike Path', SUP, l)], 'City of San Fernando CA records reply (Pacoima Wash Bikeway maps, existing Class I path; drawn along the wash), Dec 2026')
