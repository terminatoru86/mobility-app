"""30 Dec 2026: Stevens Point WI (city GIS linked in the reply), Nevada City CA motorcycle parking map, Reedy Road PA bike lanes, Barrington RI multiuse paths.
    python3 tool/maps_dec30c.py <folder of linked_layers> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30b.py')).read().split("\nif __name__ ==")[0]
exec(_h)
A2 = '/home/claude/att2/'
def sp(f): return [(x['attributes'], [(q[0], q[1]) for q in p]) for x in json.load(open(A2 + f))['features'] for p in (x.get('geometry') or {}).get('paths', []) if len(p) > 1]
S = 'City of Stevens Point WI'
go('stevens_point_wi_green_circle', S, [('Green Circle Trail - ' + V(a['name']), MU if a['segment_surface'] != 'Street' else RT, c) for a, c in sp('sp_Green_Circle_Trail.json') if V(a['name']) and a['segment_surface'] != 'Sidewalk'])
K = {'Urban Shoulder': SH, 'Multi-Use Path': MU, 'Bike Lane': BL, 'Signed Bike Route': RT, 'Shared Lane': 'Shared lane markings', 'Contraflow': BL}
go('stevens_point_wi', S, [('Stevens Point ' + K[a['facility_type']].lower() if a['facility_type'] == 'Multi-Use Path' else '', K[a['facility_type']], c) for a, c in sp('sp_Bike_Facilities.json') if a['status'] == 'Existing' and K.get(a['facility_type'])], True)
f = fitmap((-121.026, 39.256, -121.008, 39.270), [((845, 385), '%Broad St', 'Union'), ((565, 440), '%Spring St', 'S Pine'), ((602, 335), '%Broad St', 'S Pine'), ((450, 295), '%Broad St', 'N Pine'), ((485, 208), 'Commercial', 'N Pine'), ((895, 262), 'Commercial', 'Union'), ((110, 385), '%Spring St', 'Mill'), ((220, 232), '%Broad St', 'Mill'), ((895, 262), '%Main St', 'Union'), ((775, 120), 'Church', '%Main St')], 15)
for x, y, n in [(765, 240, 'Commercial Street'), (712, 343, 'Broad Street'), (672, 398, 'Broad Street public lot side')][:2]:
    lo, la = f(x, y); print('motorcycle', n, round(la, 6), round(lo, 6))
    rack(la, lo, 'Motorcycle parking, ' + n, 'City of Nevada City', 'City of Nevada City CA records reply (downtown parking map), Dec 2026', 'motorcycle_parking')
addpts()
from shapely.ops import linemerge, substring
def ad(q):
    j = json.load(urllib.request.urlopen('https://geocoding.geo.census.gov/geocoder/locations/onelineaddress?' + urllib.parse.urlencode(dict(address=q, benchmark=4, format='json')), timeout=60))['result']['addressMatches']
    return j and (j[0]['coordinates']['x'], j[0]['coordinates']['y'], j[0]['matchedAddress'])
c = ad('2400 Reedy Rd, Reading, PA 19608'); q = json.load(urllib.request.urlopen(urllib.request.Request('https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode(dict(q='Cacoosing Meadows Park, Berks County, PA', format='json', limit=1)), headers={'User-Agent': 'MOBIlity-app/1.0'}), timeout=60)); a = q and (float(q[0]['lon']), float(q[0]['lat']), q[0]['display_name'][:60]); print(a, c)
if a and c:
    from shapely.geometry import Point
    b = (min(a[0], c[0]) - .01, min(a[1], c[1]) - .01, max(a[0], c[0]) + .01, max(a[1], c[1]) + .01); m = linemerge(roads(b, 'Reedy Rd')) ; m = [m] if m.geom_type == 'LineString' else list(m.geoms); m = min(m, key=lambda l: l.distance(Point(a[:2])) + l.distance(Point(c[:2])))
    z = sorted((m.project(Point(a[:2])), m.project(Point(c[:2])))); p, q = m.project(Point(c[:2])), m.project(Point(a[:2])); L = list(substring(m, *sorted((p, p + math.copysign(700 / 95000, q - p)))).coords)   # the picture shows 700 m; print('Reedy Road', round(km(L), 2), 'km'); go('spring_twp_berks_pa', 'Spring Township (Berks County) PA', [('Reedy Road', BL, L)])
