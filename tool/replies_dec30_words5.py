"""30 Dec 2026: racks, repair stations and motorcycle spaces that offices described in words ("behind the library", "at the pool").
Address -> US Census geocoder; named place -> OpenStreetMap (Nominatim). A road, a town centre or a place in another town is refused.
Nothing is added when the app already has the same kind of place within 80 m.
    python3 tool/replies_dec30_words.py [write]"""
import collections, hashlib, json, math, os, re, sys, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); UA = {'User-Agent': 'MOBIlity-app/1.0'}
B, F, M = 'bicycle_parking', 'bicycle_repair_station', 'motorcycle_parking'
# town, state | kind | query (address, place or lat,lon) | name | spaces | operator
P = [l.split('|') for l in """
New Lenox, IL|B|Chestnut Point Park|Bike rack, Chestnut Point Park|3|New Lenox Community Park District
New Lenox, IL|B|Crystal Springs Park|Bike rack, Crystal Springs Park|8|New Lenox Community Park District
New Lenox, IL|B|Hibernia Park|Bike rack, Hibernia Park|10|New Lenox Community Park District
New Lenox, IL|B|Jacob Lowell Park|Bike rack, Jacob Lowell Park|3|New Lenox Community Park District
New Lenox, IL|B|Leigh Creek Park|Bike rack, Leigh Creek Park|8|New Lenox Community Park District
New Lenox, IL|B|Neufairfield Park|Bike rack, Neufairfield Park|6|New Lenox Community Park District
New Lenox, IL|B|Palmer Park|Bike rack, Palmer Park|7|New Lenox Community Park District
New Lenox, IL|B|Schoolhouse Park|Bike rack, Schoolhouse Park|7|New Lenox Community Park District
New Lenox, IL|B|Sharon's Bay Park|Bike rack, Sharon's Bay Park|15|New Lenox Community Park District
New Lenox, IL|B|Sky Harbor Park|Bike rack, Sky Harbor Park|8|New Lenox Community Park District
New Lenox, IL|B|Taylor Glen Park|Bike rack, Taylor Glen Park|7|New Lenox Community Park District
New Lenox, IL|B|Walker Country Estates Park|Bike rack, Walker Country Estates Park|24|New Lenox Community Park District
New Lenox, IL|B|Wildflower Park|Bike rack, Wildflower Park|4|New Lenox Community Park District
New Lenox, IL|B|701 W Haven Ave|Bike rack, 701 Fitness|8|New Lenox Community Park District
New Lenox, IL|F|701 W Haven Ave|Bike repair station, 701 Fitness||New Lenox Community Park District
New Lenox, IL|F|Sharon's Bay Park|Bike repair station, Sharon's Bay Park||New Lenox Community Park District
New Lenox, IL|S|Royal Meadows Park|New Lenox skate park (Country View / Royal Meadows)||New Lenox Community Park District
Chesterfield, MI|B|Brandenburg Park|Bike rack, Brandenburg Park||Chesterfield Township
Chesterfield, MI|F|Brandenburg Park|Bike repair station, Brandenburg Park bike path||Chesterfield Township
Chesterfield, MI|B|47275 Sugarbush Rd|Bike rack, Chesterfield Township Municipal Center||Chesterfield Township
Chesterfield, MI|B|47275 Sugarbush Road|Bike rack, Chesterfield Township Municipal Center||Chesterfield Township
Avoca, PA|B|West Avoca Park|Bike rack, West Avoca Park|10|Borough of Avoca
Godley, IL|B|Godley Park|Bike rack, Godley Park|8|Godley Park District
Rochester, IL|B|1 Community Dr|Bike rack, Rochester Village Hall and Library||Village of Rochester
Rochester, IL|B|Rochester Community Park|Bike rack, Rochester Community Park||Village of Rochester
Rochester, IL|F|Lost Bridge Trail Rochester trailhead|Bike repair stand with air, Lost Bridge Trail comfort station||Village of Rochester
""".strip().split('\n')]
P = [p for p in P if p[3] != 'x']
hv = lambda a, b, c, d: math.hypot((a - c) * 110540, (b - d) * 111320 * math.cos(math.radians(a)))
def get(u):
    for t in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40))
        except Exception: time.sleep(3 * (t + 1))
    return None
C = '/tmp/words_cache.json'; cache = json.load(open(C)) if os.path.exists(C) else {}
def find(town, q):
    if q[0] == '@': a, o = map(float, q[1:].split(',')); return a, o, 'coordinates from the office'
    k = town + '|' + q
    if k in cache: return cache[k]
    r = None
    if q[0].isdigit():
        j = get('https://geocoding.geo.census.gov/geocoder/locations/onelineaddress?' + urllib.parse.urlencode(dict(address=q + ', ' + town, benchmark=4, format='json')))
        for m in ((j or {}).get('result') or {}).get('addressMatches', [])[:1]:
            z = m['matchedAddress']
            if z.split()[0] == q.split()[0] and not ({'N', 'S', 'E', 'W'} & set(z.split(',')[0].split()) ^ {'N', 'S', 'E', 'W'} & set(q.split())): r = (m['coordinates']['y'], m['coordinates']['x'], z)
    if not r:
        time.sleep(1.1); j = get('https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode(dict(q=q + ', ' + town, format='json', limit=3, addressdetails=1, countrycodes='us')))
        for m in j or []:
            if m['class'] in ('highway', 'boundary', 'place') and m['type'] not in ('house',): continue
            if (m.get('address') or {}).get('ISO3166-2-lvl4', 'US-' + town[-2:]) != 'US-' + town[-2:]: continue   # same name in another state
            r = (float(m['lat']), float(m['lon']), m['class'] + '/' + m['type'] + ' ' + m['display_name'][:110]); break
    cache[k] = r; json.dump(cache, open(C, 'w')); return r
u = json.load(open(ROOT + '/data/user_official.json')); g = collections.defaultdict(list)
for f in (u, json.load(open(ROOT + '/data/city_pts.json')), json.load(open(ROOT + '/data/public_maps.json'))):
    for r in f: g[(int(r[1] * 100), int(r[2] * 100))].append(r)
n = 0; bad = []; ride = []
for town, k, q, name, cap, op in P:
    z = find(town, q)
    if not z: bad.append((town, q)); continue
    a, o, w = z; am = {'B': B, 'F': F, 'M': M}.get(k)
    if k == 'S': ride.append((name, town, a, o, op, w)); print('ride', name, round(a, 5), round(o, 5), w); continue
    near = [x for i in (-1, 0, 1) for j in (-1, 0, 1) for x in g.get((int(a * 100) + i, int(o * 100) + j), ()) if x[3].get('amenity') == am and hv(a, o, x[1], x[2]) < 80]
    W = {x for x in re.findall(r'[a-z]{4,}', name.lower())} - {'bike', 'rack', 'racks', 'park', 'repair', 'station', 'public', 'library', 'city', 'town', 'hall', 'school', 'center', 'elementary', 'high', 'community', 'memorial'}
    if not near and W: near = [x for i in (-1, 0, 1) for j in (-1, 0, 1) for x in g.get((int(a * 100) + i, int(o * 100) + j), ()) if x[3].get('amenity') == am and hv(a, o, x[1], x[2]) < 900 and W & set(re.findall(r'[a-z]{4,}', (x[3].get('name') or '').lower()))]
    if near: print('HAVE', name, town, '|', near[0][3].get('name'), near[0][3].get('source', '')[:40]); continue
    t = {'amenity': am, 'name': name, 'operator': op, 'access': 'yes', 'source': f'{op} records reply, Dec 2026', 'note': 'Coordinates sent by the office' if q[0] == '@' else 'Position from the address or the place name, not surveyed'}
    if am == B: t['bicycle_parking'] = 'stands'
    if cap: t['capacity'] = cap
    r = ['usr/' + hashlib.sha1(f'{a:.6f},{o:.6f},{am}'.encode()).hexdigest()[:10], round(a, 6), round(o, 6), t]
    u.append(r); g[(int(a * 100), int(o * 100))].append(r); n += 1; print('new ', name, '|', town, '|', round(a, 5), round(o, 5), '|', w[:100])
print('ADDED', n, 'NOT FOUND', len(bad), bad)
if 'write' in sys.argv: json.dump(u, open(ROOT + '/data/user_official.json', 'w'), separators=(',', ':'), ensure_ascii=False)
