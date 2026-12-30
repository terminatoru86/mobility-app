"""30 Dec 2026, after the independent review: places offices named that were still missing, copies of the same rack from two geocoders removed,
one rack moved, and foot-only trails taken out.   python3 tool/replies_dec30_review.py [write]"""
import hashlib, json, math, os, sys, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = 'write' in sys.argv
U = ROOT + '/data/user_official.json'; u = json.load(open(U)); ix = {r[0]: r for r in u}
hv = lambda a, b, c, d: math.hypot((a - c) * 110540, (b - d) * 111320 * math.cos(math.radians(a)))
def census(q):
    for t in range(8):
        try:
            m = json.load(urllib.request.urlopen('https://geocoding.geo.census.gov/geocoder/locations/onelineaddress?' + urllib.parse.urlencode(dict(address=q, benchmark=4, format='json')), timeout=30))['result']['addressMatches']
            return (m[0]['coordinates']['y'], m[0]['coordinates']['x'], m[0]['matchedAddress']) if m else None
        except Exception: time.sleep(3)
# new copy -> record kept (its number of spaces moves over when the kept one has none)
DUP = '''22a5b1e51c 07060c498e|95f91a001d 459e524d69|67ba5700ae 148f7c53c7|98665ac2c0 61e5f37320|fd92bd183c 197a4e4c1c|7360289ba9 195fa78da4|fbf3a89035 3e1c10e7d2|ab224ca17c a48ae90de5|6fad51e848 b67b2be62b|83ff2ffd01 76f0b37204|fdf921f750 e4ddea23ae|dc98c6e869 1d1f2063cd'''
gone = set()
for p in DUP.split('|'):
    a, b = ('usr/' + x for x in p.split())
    if a in ix and b in ix:
        A, B = ix[a], ix[b]; print('copy', round(hv(A[1], A[2], B[1], B[2])), 'm |', A[3].get('name'), '->', B[3].get('name'), '|', A[3].get('capacity'), B[3].get('capacity'))
        if A[3].get('capacity') and not B[3].get('capacity'): B[3]['capacity'] = A[3]['capacity']
        gone.add(a)
u = [r for r in u if r[0] not in gone]
if 'usr/a8d7c31ff3' in ix: ix['usr/a8d7c31ff3'][1:3] = [40.601638, -78.335757]
B, F = 'bicycle_parking', 'bicycle_repair_station'
P = [(29.061813, -82.054138, B, 'Bike rack, Lake Lillian Park', '5', 'City of Belleview'), (42.975684, -73.791109, B, 'Bike rack, Malta Town Hall', '', 'Town of Malta'),
 (41.607271, -87.753648, B, 'Bike rack, Central Park', '10', 'Oak Forest Park District'), (45.598735, -122.99606, B, 'Bike rack, Jessie Mays Community Center', '', 'City of North Plains'),
 (41.961572, -73.444788, B, 'Bike rack, 42 Ethan Allen Street', '', 'Town of Salisbury'), (42.039712, -101.04919, B, 'Bike rack, Village Swimming Pool', '', 'Hooker County'),
 (45.078634, -93.263681, B, 'Bike lockers, 61st Ave NE at University Ave', '', 'City of Fridley'), (39.95177, -91.351059, B, 'Bike rack, Moorman Park', '', 'Quincy Park District'),
 (39.956972, -91.412659, F, 'Bike repair station, Parker Heights Park', '', 'Quincy Park District'), (38.700731, -90.359913, B, 'Bike rack, Overland Community Center', '', 'City of Overland'),
 (44.332854, -85.214374, B, 'Bike rack, Veterans Memorial Park', '', 'City of Lake City'), (44.329418, -85.207514, B, 'Bike rack, Maple Grove Park', '', 'City of Lake City'),
 (44.297288, -91.230706, B, 'Bike rack, Blair Aquatic Center, Riverside Park', '', 'City of Blair'), (45.610883, -123.94355, B, 'Bike rack, Anchor Street Park', '', 'City of Rockaway Beach'),
 ('844 N Tuckahoe St, Bellwood, PA 16617', 0, B, 'Bike rack, Logan Valley Trail trailhead', '', 'Antis Township'), ('N Main St & Congress St, St Albans, VT', 0, B, 'Bike rack, Congress Street at North Main Street', '', 'City of St. Albans'),
 ('Concord St & N Jefferson St, Abbeville, LA', 0, B, 'Bike rack, Concord Street at North Jefferson Street', '5', 'City of Abbeville'), (44.379742, -73.228718, F, 'Bike repair station, Pierson Library', '', 'Town of Shelburne')]
for a, o, k, n, c, op in P:
    if isinstance(a, str):
        z = census(a); print('census', a, z)
        if not z or k == 'try': continue
        a, o = z[:2]
    near = [(round(hv(a, o, r[1], r[2])), r[3].get('name'), r[0]) for r in u if abs(r[1] - a) < .012 and abs(r[2] - o) < .015 and r[3].get('amenity') == k and hv(a, o, r[1], r[2]) < 500]
    lock = 'lockers' in n; have = [x for x in near if x[0] < 60 and 'Malta' not in n and 'Pierson' not in n]
    print('HAVE' if have else 'new ', n, '|', op, sorted(near)[:4])
    if have: continue
    t = {'amenity': k, 'name': n, 'operator': op, 'access': 'yes', 'source': f'{op} records reply, Dec 2026', 'note': 'Position from the address or the place name, not surveyed'}
    if k == B: t['bicycle_parking'] = 'lockers' if lock else 'stands'
    if c: t['capacity'] = c
    u.append(['usr/' + hashlib.sha1(f'{a:.6f},{o:.6f},{k}{n if "Malta" in n else ""}'.encode()).hexdigest()[:10], round(a, 6), round(o, 6), t])
# skate parks named by the office; bicycles only where the office said so
f = ROOT + '/data/ride_parks_own.json'; d = json.load(open(f)); H = {p[0] for p in d['places']}
for i, a, o, t in [('own/centerville-mn-lamotte-skatepark', 45.158387, -93.059269, {'name': 'Skate park, Laurie LaMotte Memorial Park', 'ride': 'Skatepark', 'in_park': 'Laurie LaMotte Memorial Park', 'bikes': 'yes', 'hours': 'seasonal', 'operator': 'City of Centerville MN'}),
                   ('own/dorr-mi-north-park-skatepark', 42.726488, -85.729813, {'name': 'Dorr Skate Park', 'ride': 'Skatepark', 'in_park': 'North Park', 'street': '142nd Ave', 'operator': 'Dorr Township'}),
                   ('own/balcones-heights-tx-rogiers-skatepark', 29.48608, -98.552734, {'name': 'Rogiers Park skate park', 'ride': 'Skatepark', 'in_park': 'Rogiers Park', 'street': '209 Pleasant Dr', 'operator': 'City of Balcones Heights'})]:
    if i not in H: d['places'].append([i, a, o, {**t, 'source': 'Records reply, Dec 2026'}]); print('ride', t['name'])
# trails: hikers only (NPS Rancho Sierra Vista brochure; Los Alamos County White Rock Canyon page) or inside the Dome Wilderness
X = {'thousand_oaks_ca_cosca_links': ['Satwiwa Loop', 'Windmill Trail', 'Old Cabin Trail', 'Hidden Valley Overlook (NPS)'], 'los_alamos_nm_links': ['Red Dot Trail', 'Blue Dot Trail', 'River Trail', 'St Peters Dome', 'Capulin', 'Turkey Spring', 'Medio Dia', 'Alamo Spring']}
for k, names in X.items():
    p = f'{ROOT}/data/trails_user/{k}.json'; L = json.load(open(p)); K = [r for r in L if not any(n in (r['name'] or '') for n in names)]
    print(k, len(L), '->', len(K), sorted({r['name'] for r in L} - {r['name'] for r in K}))
    if W: json.dump(K, open(p, 'w'), separators=(',', ':'), ensure_ascii=False)
if W:
    json.dump(u, open(U, 'w'), separators=(',', ':'), ensure_ascii=False); json.dump(d, open(f, 'w'), indent=1, ensure_ascii=False)
print(len(u))
