"""30 Dec 2026: Kettering OH (city GIS: bike routes, repair stations with racks), Sedona AZ (public GIS viewer linked in the records reply: trails open to bikes,
shared paths, bike lanes, racks) and Gibraltar MI (nonmotorized pathways map, October 2022, vector). Proposed parts, gaps, sidewalks and trails closed to bikes are left out;
Sedona racks last checked in 2012 wait for the city's confirmation. What the app has already is skipped.   python3 tool/maps_dec30n.py <folder of linked_layers> [fit|write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30l.py')).read().split("\nS = 'City of Wheaton")[0]
exec(_h)
G = sys.argv[1]; U = ''
from collections import Counter
MW = np.array([[5.5568196387e-05, -5.5674908e-07], [5.6868784e-07, -5.5966277312e-05], [-83.249502064, 42.117710752]])   # fitted on the parcel and street lines of the drawing against the Census streets
f = lambda x, y: tuple(float(v) for v in np.array([x, y, 1]) @ MW)
d_ = pymupdf.open(G + 'gib.pdf')[2]
if 'fit' in sys.argv:
    print(Counter((col(q.get('color')), round(q.get('width') or 0, 2), (q.get('dashes') or '')[:12], q['type']) for q in d_.get_drawings() if (q.get('width') or 0) > 2).most_common(20)); sys.exit()
K = 'City of Kettering OH GIS portal, named in the records reply, Dec 2026'
L = lambda n: json.load(open(G + n))['features']
for x in L('ket_Fixit_Stations.json'):
    a = x['attributes']; g = x['geometry']; n = re.sub(r'\s*,\s*9,', ',', V(a['Location'])); c = V(a['Comments'])
    point(g['y'], g['x'], {'amenity': 'bicycle_repair_station', 'name': 'Bike repair station, ' + n, 'operator': 'City of Kettering', 'service:bicycle:pump': 'yes', 'service:bicycle:tools': 'yes', 'access': 'yes', 'source': K})
    m = re.search(r'(\d+) (helix |loop )?(?:bike )*racks|(\d+) bike bike racks', c)
    if 'rack' in c: point(g['y'] + .00004, g['x'], {'amenity': 'bicycle_parking', 'bicycle_parking': 'stands', 'name': 'Bike racks, ' + n, 'operator': 'City of Kettering', 'access': 'yes', 'source': K, 'description': c})
Z = 'City of Sedona AZ public GIS viewer, linked in the records reply, Dec 2026'
for x in L('sed75.json'):
    a = x['attributes']; g = x['geometry']
    if V(a['UPDATED'])[:4] > '2014': point(g['y'], g['x'], {'amenity': 'bicycle_parking', 'bicycle_parking': 'stands', 'name': 'Bike rack, ' + V(a['PLACE']), 'operator': 'City of Sedona', 'access': 'yes', 'source': Z})
addpts()
def ket(a):
    if V(a['Status']) != 'Existing': return None
    p = V(a['Path_Type']).lower(); n = V(a['Name_1']); n = {'19': 'Kettering Route 19', '25': 'Creekside Trail'}.get(n, ('Kettering Route ' + n) if re.match(r'K\d', n) else n) or TT(V(a['Street']).title())
    n = n.replace('Wilmignton', 'Wilmington'); return (n, MU) if 'path' in p else (n, 'Bike lane') if p == 'lane' else (n, RT) if p in ('road', 'street') else None
go('kettering_oh', 'City of Kettering OH GIS, bike routes', ln(L('ket_Bike_Routes.json'), ket), True)
def sed(a):
    d, t = V(a['DESCRIPTION']), V(a['TYPE']); n = TT(V(a['NAME']).title()); s = V(a['STREETNAME'])
    if 'NO BIKES' in d or V(a['MAINTAINED']) == 'PRIVATE' or V(a['OWNER']) == 'PRIVATE' or t == 'UNDERCONSTRUCTION' or re.search(r'(?i)\bohv\b|elm?mersvil+e|elmervil+e|elmersvil+e|emersvil+e', n): return None
    if t == 'BIKE LANE': return n or TT(s.title()), 'Bike lane'
    if t == 'BIKE ROUTE': return n or TT(s.title()), RT
    if t == 'SHAREDUSEPATH': return n or TT(s.title()), MU
    if t in ('TRIAL', 'TRAILCONNECTOR') and 'BIKES' in d: return n, MTB
go('sedona_az', 'City of Sedona AZ public GIS viewer, trails and paths open to bikes', ln(L('sed7.json'), sed), True)
print('trails with no word on bikes left out:', sum(V(x['attributes']['TYPE']) == 'TRIAL' and not V(x['attributes']['DESCRIPTION']) for x in L('sed7.json')))
GR, BL_, RD = (.54, .8, .4), (0.0, .3, .66), (.8, .4, .4)
o = f(0, 0); print('1 mile bar gives', round(km([f(595 * .816, 700), f(915 * .816, 700)]) / 1.609, 3), 'and north', round(km([f(500, 200), f(500, 461)]) / 1.609, 3))
R = vec(G + 'gib.pdf', 2, lambda c, w, d, r, t: ('Lake Erie Metropark path' if c == RD else 'Downriver Linked Greenways trail', MU) if c in (GR, BL_, RD) and w == 10.08 else None, f)
print(sorted(round(km(x[2]), 2) for x in R))
R = [x for x in R if km(x[2]) > .2]   # the gaps are drawn as short pieces
go('gibraltar_mi', 'City of Gibraltar MI Nonmotorized Pathways Map, October 2022 (records reply)', R)
