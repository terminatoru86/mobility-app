"""23 Dec 2026: Golden CO (records reply, folder opened by the requester) and Farmington MN trails."""
import sys, re, json, zipfile, collections, warnings; warnings.filterwarnings('ignore')
X = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
from replies_dec22 import dump, rack, add_pts
from replies_dec21 import P, pts, bad
from shapely.geometry import LineString
import geopandas as gpd
sys.path.insert(0, '/tmp/crawl'); from cov import *
pts.clear(); I = build({'golden_co', 'farmington_mn'})
def put(name, key, items, src):
    O = []; a = b = 0
    for n, t, g in items:
        for l in getattr(g, 'geoms', [g]):
            q = [z for c in l.coords for z in (c[1], c[0])]; a += km(q)
            if km(q) > .02 and frac(I, q) < .7: O.append((n, t, LineString([c[:2] for c in l.coords]))); b += km(q)
    print(name, 'bike', round(a, 1), 'km, new', round(b, 1), collections.Counter(o[1] for o in O).most_common())
    if 'LINES' in X and O: dump(name + '.json', key, O, src)
g = gpd.read_file('/tmp/crawl/gold/Golden_Trails.shp').to_crs(4326); s = lambda v: '' if v is None or v != v else str(v).strip()
N = {'Shared Use Path': 'Shared-use path', 'Neighborhood Bikeway': 'Bike route', 'Bike Trail - Paved': 'Shared-use path', 'Complete Street': 'Bike route', 'Climbing Lane': 'Bike lane', 'Contra Flow': 'Contraflow bike lane', 'Paved Shoulder': 'Paved shoulder', 'Separated Bike Lane': 'Separated bikeway', 'Buffered Bike Lane': 'Buffered bike lane'}
L = []
for _, r in g.iterrows():
    if s(r.Classifica) == 'Proposed' or s(r.UseType) == 'Pedestrian Only' or s(r.PrimaryUse) == 'Non Mechanized' or s(r.Custodian) == 'Private' or s(r.BikeDesign) in ('', 'Not a Bike Trail or Route') or r.geometry is None: continue
    t = N.get(s(r.BikeDesign), s(r.BikeDesign)); t = 'Unpaved shared-use path' if t == 'Shared-use path' and 'Unpaved' in s(r.UseType) else t
    L.append((s(r.TrailName) or 'Golden bikeway', t, r.geometry))
put('golden_co', 'goldenco', L, 'City of Golden CO records reply (Golden Trails GIS file), Dec 2026')
t = zipfile.ZipFile('/tmp/crawl/gold/Downtown_Bike_Parking_Draft_Locations.kmz'); t = t.read([n for n in t.namelist() if n.endswith('.kml')][0]).decode()
ex = re.search(r'<Folder>\s*<name>Existing</name>(.*?)</Folder>', t, re.S)[1]
for i, m in enumerate(re.findall(r'<Placemark.*?</Placemark>', ex, re.S)):
    lo, la = map(float, re.search(r'<Point>.*?<coordinates>\s*([-\d.]+),([-\d.]+)', m, re.S).groups())
    P('goldenco', f'dt{i}', la, lo, rack('City of Golden CO records reply (downtown bike parking, existing racks), Dec 2026', 'Bike rack'))
d = json.load(open('/tmp/crawl/agd/bd4fdddf1709.json'))['f']
put('farmington_mn', 'farmingtonmn', [(s(x['attributes'].get('trail_name')) or 'Farmington trail', 'Shared-use path', LineString(p)) for x in d if x.get('geometry') and s(x['attributes']['type']) in ('Paved Trail', 'Paved') for p in x['geometry']['paths'] if len(p) > 1], 'City of Farmington MN trails, official GIS (linked in the records reply), Dec 2026')
print('racks', len(pts), bad[:2])
if 'ADD' in X: print('added, dup', add_pts.add(pts, 8))
