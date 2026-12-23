"""22 Dec 2026 (late): files behind every link of every email since 19 Nov (6,975 emails) that the app did not have yet."""
import sys, json, glob, re, math, gzip, collections, warnings; warnings.filterwarnings('ignore')
X = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
import geopandas as gpd
from replies_dec22 import dump, rack, add_pts
from replies_dec21 import P, pts, bad
from replies_dec16 import rep
from shapely.geometry import LineString
s = open(__file__.replace('22u', '22s')).read(); exec(s[s.index('U ='):s.index('LAY =')])
kmc = lambda c: sum(math.hypot((b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1])), (b[1] - a[1]) * 110.57) for a, b in zip(c, c[1:]))
B = '/tmp/crawl/'; GEO = json.load(open(B + 'geo.json'))
def rd2(sub, layer):
    p = next(r[7] for r in GEO if sub in r[7] and r[5] == layer) if any(sub in r[7] and r[5] == layer for r in GEO) else glob.glob(sub)[0]
    d = gpd.read_file(p, layer=layer); d = d[d.geometry.notna()]; return d.to_crs(4326) if d.crs else d
V = lambda r, k: '' if str(r.get(k)) in ('None', 'nan', '<Null>', 'NaT') else re.sub(r'\s+', ' ', str(r.get(k))).strip()
T = lambda x: x.title().replace("'S", "'s") if x.isupper() else x
CL = {'1': 'Shared-use path (Class I)', '2': 'Bike lane (Class II)', '3': 'Bike route (Class III)', '4': 'Separated bikeway (Class IV)'}
REC = lambda w: f'{w} records reply (file released with the request), Dec 2026'
def kmlname(f, folder=None): return None
R = [
 ('florida_sun_trail', 'Florida DOT SUN Trail asset inventory (linked in the records reply), 2024-2025', '102_SUN', 'New_Alignment', lambda r: (V(r, 'Segment_Name') or V(r, 'Corridor'), 'Paved shared-use path') if V(r, 'Status') == 'EXISTING' else None),
 ('independence_or_polk', REC('City of Independence OR'), 'independenceor', 'x', lambda r: (T(V(r, 'ROADNAME')), {'Multi-Path': 'Shared-use path'}.get(V(r, 'TPBike')) or ('Bike lane' if 'Bike Lane' in (V(r, 'Bike_Facil'), V(r, 'Bike_Fac_1')) else 'Shoulder bikeway' if 'Shoulder' in V(r, 'Bike_Facil') + V(r, 'Bike_Fac_1') else 'Shared roadway')) if V(r, 'TPBike') in ('Existing Shared', 'Multi-Path') or re.search('Lane|Shoulder', V(r, 'Bike_Facil') + V(r, 'Bike_Fac_1')) else None),
 ('carson_ca', REC('City of Carson CA'), '89_Bikways', 'ExistingBikeways', lambda r: ('Carson bikeway', CL.get(V(r, 'CLASS')[:1], 'Bikeway'))),
 ('buffalo_mn', REC('City of Buffalo MN'), '75_City_Of_Buffalo', 'City_Of_Buffalo_Paths', lambda r: ('Buffalo trail', 'Shared-use path') if V(r, 'Type') == 'Trail' and V(r, 'Designated') == 'Yes' and V(r, 'Private') != 'Yes' else None),
 ('menlo_park_ca', REC('City of Menlo Park CA'), 'net_Bike_Routes', 'x', lambda r: (V(r, 'StreetName') if V(r, 'StreetName') != 'Trail' else 'Menlo Park trail', CL.get(V(r, 'BikeClass')[:1], 'Bike route'))),
 ('menlo_park_bay_trail_ca', REC('City of Menlo Park CA'), 'net_Bay_Trail', 'x', lambda r: ('San Francisco Bay Trail', 'Shared-use path' if V(r, 'Class')[:1] == '1' else 'Bike lane') if V(r, 'Status') == 'Existing' else None),
 ('monroe_wa', REC('City of Monroe WA'), '54_pkTrail', 'pkTrail', lambda r: (V(r, 'TrailName') or 'Monroe trail', 'Bike lane' if V(r, 'Type') == 'Bike Lane' else 'Shared-use path') if V(r, 'TrailStatu') == 'Existing' and V(r, 'Owner') == 'City of Monroe' and V(r, 'Surface') in ('Asphalt', 'Gravel') and 'edestrian' not in V(r, 'TrailName') else None),
 ('lakewood_oh', REC('City of Lakewood OH'), '92_Data_Layers', 'BikeLanes', lambda r: (T(V(r, 'StreetName')), 'Bike lane')),
 ('fort_bragg_ca', REC('City of Fort Bragg CA'), '93_Bikeways', 'Bikeways', lambda r: ('Fort Bragg bikeway', V(r, 'Class') or 'Bikeway') if V(r, 'Status') == 'Existing' else None),
 ('west_lafayette_in_trails', REC('City of West Lafayette IN'), '61_Trails_SegID', 'Trails_SegID', lambda r: (V(r, 'SEGNAME') or 'West Lafayette trail', 'Shared-use path') if V(r, 'STATUS') == 'Open' and '-1' in (V(r, 'ROADBIKE'), V(r, 'MULTIUSE')) else None),
 ('bartlett_il_paths', REC('Village of Bartlett IL'), 'bartlettil', 'x', lambda r: ((V(r, 'Along') + ' path').strip(), 'Shared-use path') if V(r, 'TYPE') == 'Existing' and V(r, 'OWNER') != 'Private' and V(r, 'Hide') != 'Yes' and V(r, 'Material') != 'Turf' else None),
 ('hermosa_beach_ca', REC('City of Hermosa Beach CA'), '43_26_928', 'BikeLaneClassification', lambda r: (V(r, 'LC_LABEL') or 'Hermosa Beach bikeway', CL[V(r, 'ExistingCl')[:1]]) if V(r, 'ExistingCl')[:1] in CL else None),
 ('watsonville_ca_city_trails', REC('City of Watsonville CA'), '80__Release', 'WatsonvilleTrails', lambda r: (V(r, 'NAME') or 'Watsonville trail', 'Multi-use trail') if V(r, 'STATUS') == 'Completed' and V(r, 'ROADCYCLE') == 'Yes' else None),
 ('huntington_in', REC('City of Huntington IN'), '90_2026_1217', 'CityTrails', lambda r: (V(r, 'Name') or 'Huntington trail', 'Shared-use path') if V(r, 'Completed') == 'Yes' else None),
 ('gig_harbor_wa', REC('City of Gig Harbor WA'), '91_GigHarbor', 'Bike_Lanes_GigHarbor', lambda r: ('Gig Harbor bike lane', 'Bike lane')),
 ('gig_harbor_wa', None, '91_GigHarbor', 'Shared_Use_Paths_GigHarbor', lambda r: ('Gig Harbor shared-use path', 'Shared-use path')),
 ('gig_harbor_wa', None, '91_GigHarbor', 'Paved_Trails_from_Pierce_County', lambda r: ('Cushman Trail', 'Paved shared-use path')),
 ('gig_harbor_wa', None, '91_GigHarbor', 'PavedShoulder_4Ftplus_from_Pierce_County', lambda r: (T(V(r, 'RoadName')), 'Paved shoulder (4 ft or more)')),
 ('davis_ca_paths', REC('City of Davis CA'), '44_26_648', 'Bike_Paths', lambda r: ('Davis bike path', 'Shared-use path') if V(r, 'Complete')[:1] == '1' else None),
 ('maitland_fl', 'City of Maitland FL bicycle map (linked in the records reply), Dec 2026', B + 'kml/1KZtB13NuCjW*.kml', None, None),
 ('good_neighbor_trail_fl', 'Good Neighbor Trail map (linked in the records reply), Dec 2026', B + 'kml/1ZX4uF0K2mVy*.kml', None, None)]
def kml(f):
    import pyogrio
    for n, g in pyogrio.list_layers(f):
        d = gpd.read_file(f, layer=n)
        for r in d.to_dict('records'): yield n, r
OUT = collections.OrderedDict()
for f, src, sub, lay, fn in R:
    rows = []
    if lay is None:
        for n, r in kml(glob.glob(sub)[0]):
            t = 'Bike lane' if 'Lanes (' in n and 'Shared' not in n else 'Shared lane' if 'Shared-Use Lanes' in n else 'Shared-use path'; rows.append(((V(r, 'Name') or 'Bikeway'), t, r['geometry']))
    else:
        for r in rd2(sub, lay).to_dict('records'):
            v = fn(r)
            if v: rows.append((v[0] or 'Bikeway', v[1], r['geometry']))
    L = [(a, b, LineString([c[:2] for c in q.coords])) for a, b, g in rows for q in getattr(g, 'geoms', [g]) if q.geom_type == 'LineString' and len(q.coords) > 1]
    o = OUT.setdefault(f, [src, []]); o[1] += L
cells = {(int(l.coords[0][0] * 10) + i, int(l.coords[0][1] * 10) + j) for s, L in OUT.values() for *_, l in L for i in (-1, 0, 1) for j in (-1, 0, 1)}; g = Grid()
def addl(l):
    if len(l) > 3 and (int(l[1] * 10), int(l[0] * 10)) in cells: g.add(l)
for r in json.load(gzip.open('/tmp/aud/trails.json.gz')):
    if r['kind'] in ('bicycle', 'mtb'): [addl(l) for l in r['lines']]
for f in glob.glob(U + '*.json'):
    if f.split('/')[-1][:-5] not in OUT: [addl(l) for r in json.load(open(f)) for l in r['lines']]
flat = lambda l: [z for c in l.coords for z in (c[1], c[0])]
for f, (src, L) in OUT.items():
    keep = []; a = 0
    for n, t, l in sorted(L, key=lambda r: -r[2].length):
        k = kmc(list(l.coords)); a += k; q = flat(l)
        if k < .003 or g.cover(q, .00015) >= .8 or re.search(r'proposed|future|planned', n, re.I): continue
        keep.append((n, t, l)); g.add(q)
    print(f, 'in file', round(a, 1), 'new', round(sum(kmc(list(l.coords)) for *_, l in keep), 1), collections.Counter(t for _, t, _ in keep).most_common(4))
    if 'LINES' in X and keep: dump(f + '.json', f.replace('_', ''), keep, src)
def points(sub, lay, key, src, fn):
    n = 0
    for i, r in enumerate(rd2(sub, lay).to_dict('records')):
        t = fn(r, src)
        if t: c = r['geometry'].centroid; P(key, f'u{lay}{i}', c.y, c.x, {k: v for k, v in t.items() if v not in (None, '', '0')}); n += 1
    print(key, lay, n)
num = lambda v: str(int(float(v))) if re.fullmatch(r'\d+(\.0+)?', str(v or '')) and 0 < float(v) < 300 else None
own = lambda r, k: 'customers' if 'private' in V(r, k).lower() else None
SUN = 'Florida DOT SUN Trail asset inventory (linked in the records reply), 2024-2025'
points('102_SUN', 'Trailside_Facilities_Amenities', 'fdotsun', SUN, lambda r, s: rack(s, 'Bike rack (SUN Trail)') if V(r, 'Amenity_Type')[:2] in ('5', '5.') else rep(s, 'Bike repair / air station (SUN Trail)') if V(r, 'Amenity_Type')[:2] in ('6', '6.') else None)
points('44_26_648', 'Bike_Rack_Lockers', 'davisca', REC('City of Davis CA'), lambda r, s: rack(s, 'Bike lockers' if V(r, 'rack_type') == 'Bike Locker' or V(r, 'FNG_TYPE_C')[:1] == '3' else 'Bike rack', capacity=num(V(r, 'rack_space'))))
points('92_Data_Layers', 'Racks', 'lakewoodoh', REC('City of Lakewood OH'), lambda r, s: rack(s, ('Bike rack - ' + V(r, 'Notes')) if re.search('park|MS|school|downtown|library|beach', V(r, 'Notes'), re.I) else 'Bike rack'))
points('cityofalamedaca', 'x', 'alamedaca', REC('City of Alameda CA'), lambda r, s: rack(s, 'Bike rack' + (' - ' + V(r, 'locationna') if V(r, 'locationna') else ''), capacity=num(V(r, 'bikecapaci'))) if V(r, 'rackowner').startswith('Public') and V(r, 'norack')[:1] != '0' else None)
points('Park_Furniture__Bike_Racks', 'x', 'menloparkca', REC('City of Menlo Park CA'), lambda r, s: rack(s, 'Bike rack' + (' - ' + V(r, 'FacilityNa') if V(r, 'FacilityNa') else '')) if 'Unable' not in V(r, 'RevComment') else None)
points('Park_City_Bike_Parking', 'x', 'parkcityut', REC('Park City UT'), lambda r, s: rack(s, 'Bike rack - ' + V(r, 'establishm'), capacity=num(V(r, 'parking_sp')), access=own(r, 'Ownership')) if 'temporary' not in V(r, 'bike_parki') else None)
points('91_GigHarbor', 'Bike_Racks', 'gigharborwa', REC('City of Gig Harbor WA'), lambda r, s: rack(s, 'Bike rack' + (' - ' + V(r, 'Park') if V(r, 'Park') else ''), access=own(r, 'Owner')))
points('58_Bike_Racks_22', 'Bike_Racks_09142016', 'ferndalemi', REC('City of Ferndale MI'), lambda r, s: rack(s, 'Bike rack', capacity=num(V(r, 'NOTES'))))
points('89_Bikways', 'BikeRacks', 'carsonca', REC('City of Carson CA'), lambda r, s: rack(s, 'Bike rack'))
points('43_26_928', 'BikeRacks', 'hermosabeachca', REC('City of Hermosa Beach CA'), lambda r, s: rack(s, 'Bike rack'))
points('FOIA_26_6303', 'Bike_Racks', 'rockfordil', REC('City of Rockford IL'), lambda r, s: rack(s, 'Bike rack'))
def kp(pat, key, src, fold, fn):
    n = 0; seen = set()
    for i, (l, r) in enumerate(kml(glob.glob(B + 'kml/' + pat)[0])):
        q = r['geometry']
        if fold and not re.search(fold, l) or q is None or q.geom_type != 'Point': continue
        t = fn(l, r, src); k = (round(q.x, 5), round(q.y, 5))
        if t and k not in seen: seen.add(k); P(key, f'k{i}', q.y, q.x, {a: b for a, b in t.items() if b}); n += 1
    print(key, n)
kp('10jbqNWHQFCt*', 'wiltonmanorsfl', 'City of Wilton Manors FL bicycle rack map (linked in the records reply), Dec 2026', None, lambda l, r, s: rack(s, 'Bike rack - ' + V(r, 'Name')))
kp('1axrAAwWTCsM*', 'brightonmi', 'City of Brighton MI downtown map (linked in the records reply), Dec 2026', 'Bicycle Racks', lambda l, r, s: rack(s, 'Bike rack - downtown Brighton'))
kp('1ouKUiOaJewc*', 'champaignil', 'Champaign County RPC IL repair stand map (linked in the records reply), Dec 2026', None, lambda l, r, s: rep(s, 'Bike repair stand - ' + V(r, 'Name')) if not re.search('Durst|Bikeworks|Bike Shop|Bike Project|Champaign Cycle|Cycle', V(r, 'Name')) else None)
print('points', len(pts), 'bad', bad[:3])
if 'ADD' in X: print('added, dup', add_pts.add(pts, 8))
