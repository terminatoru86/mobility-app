"""22 Dec 2026 (night): shared Google maps and rack files the independent check found unopened."""
import sys, glob, re, collections, warnings; warnings.filterwarnings('ignore')
X = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
from replies_dec22 import dump, rack, add_pts
from replies_dec21 import P, pts, bad
from replies_dec16 import rep
sys.path.insert(0, '/tmp/crawl'); from cov import *
import geopandas as gpd, pyogrio; from shapely.geometry import LineString
pts.clear(); D = ' (map linked in the records reply), Dec 2026'
def rows(k, lay=''):
    f = glob.glob(f'/tmp/crawl/kml/{k}*')[0]
    for n, _ in pyogrio.list_layers(f):
        if re.search(lay, n):
            for r in gpd.read_file(f, layer=n).to_dict('records'): yield str(r.get('Name') or ''), r['geometry']
KEYS = {'collier_mpo_fl', 'hamilton_ny_towpath', 'kentucky_usbr'}; I = build(KEYS); NEW = np.array([], np.int64)
def coll(n):
    if re.search('sidewalk|proposed|planned', n, re.I) and not re.search('bike|SUP', n): return None
    return ('Collier County bikeway', 'Shared-use path' if re.search('SUP|shared|greenway|path', n, re.I) else 'Paved shoulder' if 'houlder' in n else 'Bike lane' if re.search('bike|BL', n, re.I) else None)
R = [('collier_mpo_fl', 'Collier MPO FL bicycle and pedestrian map, existing facilities', [('1wxr44WtN36', 'Existing Facilities')], coll),
     ('hamilton_ny_towpath', 'Town of Hamilton NY Chenango Canal Towpath Trail map', [('1Kr1BO8Wy', '')], lambda n: ('Chenango Canal Towpath Trail', 'Multi-use trail')),
     ('kentucky_usbr', 'Kentucky Transportation Cabinet US Bike Routes (AASHTO approved)', [('18Ev6iADd', ''), ('1pF7yFK', '')], lambda n: None if 'Alt' in n else ('US Bike Route', 'US Bike Route'))]
for k, src, ms, fn in R:
    O = []; names = collections.Counter()
    for m, lay in ms:
        for n, g in rows(m, lay):
            names[n] += 1; v = fn(n)
            if not v or not v[1] or g is None: continue
            for q in getattr(g, 'geoms', [g]):
                if q.geom_type != 'LineString': continue
                l = LineString([c[:2] for c in q.coords]).simplify(.00002); f = [z for x, y in l.coords for z in (y, x)]
                nm = v[0] if k != 'kentucky_usbr' else ('US Bike Route 76' if m[:3] == '18E' else 'US Bike Route 23')
                if km(f) > .015 and frac(I, f) < .7 and not (len(NEW) and frac(NEW, f, 0) > .9): O.append((nm, v[1], l)); NEW = np.unique(np.r_[NEW, KEY(*sam(f).T)])
    print(k, names.most_common(14), 'new', len(O), round(sum(km([z for x, y in g.coords for z in (y, x)]) for *_, g in O), 1))
    if 'LINES' in X and O: dump(k + '.json', k.replace('_', ''), O, src + D)
S = 'City of Greenfield MA records reply #26-963 (surveyed racks), Dec 2026'
for i, r in gpd.read_file('/tmp/verif/dl/a/Bike_Racks.shp').to_crs(4326).iterrows(): P('greenfieldma2', f's{i}', r.geometry.y, r.geometry.x, rack(S, 'Bike rack'))
for i, r in gpd.read_file(glob.glob('/tmp/verif/dl/b/**/BikeRacks.shp', recursive=True)[0]).to_crs(4326).iterrows(): P('escondidoca', f'b{i}', r.geometry.y, r.geometry.x, rack('City of Escondido CA records reply #26-2256, Dec 2026', 'Bike rack'))
for n, g in rows('1L1BMz0'):
    if g.geom_type == 'Point': P('libertyvilleil', n, g.y, g.x, rep('Village of Libertyville IL bike repair stations' + D, 'Bike repair station'))
print('points', len(pts), bad[:2])
if 'ADD' in X:
    U = '/home/claude/mob2/data/user_official.json'; B = json.load(open(U)); old = [x for x in B if 'Greenfield' in x[3].get('source', '') and x[3]['amenity'] == 'bicycle_parking']; new = [p for p in pts if '963' in p[3]['source']]
    near = [x for x in old if any(math.hypot((x[1] - n[1]) * 110570, (x[2] - n[2]) * 82000) < 150 for n in new)]; ids = {x[0] for x in near}; print('greenfield approximate points replaced', len(near), 'of', len(old))
    json.dump([x for x in B if x[0] not in ids], open(U, 'w'), separators=(',', ':')); print('added, dup', add_pts.add(pts, 8))
