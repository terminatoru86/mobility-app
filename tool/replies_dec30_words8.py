"""30 Dec 2026: racks, repair stations and motorcycle spaces that offices described in words ("behind the library", "at the pool").
Address -> US Census geocoder; named place -> OpenStreetMap (Nominatim). A road, a town centre or a place in another town is refused.
Nothing is added when the app already has the same kind of place within 80 m.
    python3 tool/replies_dec30_words.py [write]"""
import collections, hashlib, json, math, os, re, sys, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); UA = {'User-Agent': 'MOBIlity-app/1.0'}
B, F, M = 'bicycle_parking', 'bicycle_repair_station', 'motorcycle_parking'
# town, state | kind | query (address, place or lat,lon) | name | spaces | operator
P = [l.split('|') for l in """
Hyde Park, VT|B|Lanpher Memorial Library|Bike rack, Lanpher Memorial Library||Town of Hyde Park
Mokena, IL|B|10847 W LaPorte Rd|Bike rack, The Oaks||Mokena Community Park District
Mokena, IL|B|9310 W Birch Rd|Bike rack, Hecht Park||Mokena Community Park District
Mokena, IL|B|Whisper Creek Park|Bike rack, Whisper Creek Park||Mokena Community Park District
Mokena, IL|B|21431 Coneflower Dr|Bike rack, Prairie Ridge Park||Mokena Community Park District
Mokena, IL|B|10824 W LaPorte Rd|Bike rack, Yunker Farm||Mokena Community Park District
Pekin, IL|B|DragonLand Water Park|Bike rack, DragonLand||Pekin Park District
Pekin, IL|B|Veterans Memorial Arena|Bike rack, Veterans Memorial Arena||Pekin Park District
Pekin, IL|B|Mineral Springs Park|Bike racks, Mineral Springs Park||Pekin Park District
Holbrook, AZ|S|Holbrook Skate Park|Holbrook skate park||City of Holbrook
Thomaston, GA|B|335 Parkway Dr|Bike rack, Weaver Park|8|City of Thomaston
Frankfort, IL|B|Main Park|Bike rack, Main Park||Frankfort Park District
Frankfort, IL|B|Commissioner Park|Bike rack, Commissioners Park||Frankfort Park District
Frankfort, IL|B|22831 Wolf Rd|Bike rack, Jackson Creek Park||Frankfort Park District
Frankfort, IL|B|Indian Boundary Park|Bike rack, Indian Boundary Park||Frankfort Park District
Peoria, IL|F|6518 N Sheridan Rd|Bike repair and pump station, Bicycle Safety Town||Peoria Park District
Peoria, IL|F|5805 N Knoxville Ave|Bike repair and pump station, Donovan Park||Peoria Park District
Princeton, IL|B|837 Park Ave W|Bike racks, 837 Park Ave West|30|Princeton Park District
Princeton, IL|B|424 S Anderson St|Bike racks, 424 S Anderson St|20|Princeton Park District
Princeton, IL|B|502 Zearing Park Dr|Bike racks, Zearing Park|20|Princeton Park District
Justice, IL|B|7747 Oak Grove Ave|Bike rack, Justice Park|8|Justice Park District
Irvington, NY|B|Irvington Public Library|Bike rack, South Astor Street by the library||Village of Irvington
Irvington, NY|B|Irvington Station|Bike racks, Irvington train station||Village of Irvington
Blue Lake, CA|B|312 S Railroad Ave|Bike rack, Prasch Hall||City of Blue Lake
Blue Lake, CA|B|111 Greenwood Ave|Bike rack, Blue Lake City Hall||City of Blue Lake
Dayton, WA|B|613 S 1st St|Bike racks, City Park||City of Dayton
Dayton, WA|B|214 E Main St|Bike rack, Dayton Chamber of Commerce||City of Dayton
Falls Village, CT|B|D.M. Hunt Library|Bike rack, D.M. Hunt Library||Town of Canaan
Graceville, MN|B|415 Studdart Ave|Bike rack, Graceville Community Building||City of Graceville
Bristol, VT|B|Bristol Town Green|Bike rack, Town Green||Town of Bristol
Verona, NY|B|6600 Germany Rd|Bike rack, Erie Canalway Trail at Germany Road||Town of Verona
Zillah, WA|B|113 First Ave|Bike rack, 113 First Ave||City of Zillah
Harrison, MI|B|3042 N Rodgers Ave|Bike rack, Hamilton Township Park||Hamilton Township
Swansea, IL|B|Clinton Hills Conservation Park|Bike rack, Clinton Hills Park||Village of Swansea
Swansea, IL|B|Schranz Park|Bike rack, Schranz Park||Village of Swansea
Swansea, IL|B|Mel Price Park|Bike racks, Melvin Price Park||Village of Swansea
Swansea, IL|F|Mel Price Park|Bike repair station and pump, Melvin Price Park||Village of Swansea
Lancaster, MA|B|701 Main St|Bike rack, Lancaster Town Hall||Town of Lancaster
Waukegan, IL|B|Arbor Park|Bike racks, Arbor Park||Waukegan Park District
Waukegan, IL|B|Bevier Park|Bike rack, Bevier Park||Waukegan Park District
Waukegan, IL|B|Ben Diamond Park|Bike rack, Ben Diamond Park||Waukegan Park District
Waukegan, IL|B|Victory Park|Bike rack, Victory Park||Waukegan Park District
Waukegan, IL|B|Bedrosian Park|Bike rack, Bedrosian Park||Waukegan Park District
Waukegan, IL|B|Hinkston Park|Bike racks, Hinkston Park||Waukegan Park District
Waukegan, IL|B|Waukegan SportsPark|Bike racks, SportsPark||Waukegan Park District
Waukegan, IL|B|Rose Park|Bike racks, Rose Park||Waukegan Park District
Lombard, IL|B|Lombard Common|Bike racks, Lombard Common||Lombard Park District
Lombard, IL|B|Lilacia Park|Bike rack, Lilacia Park||Lombard Park District
Lombard, IL|B|Madison Meadow Park|Bike racks, Madison Meadow||Lombard Park District
Indian River Shores, FL|B|Beachcomber Lane beach access|Bike rack, Beachcomber Lane beach access|4|Town of Indian River Shores
Peshtigo, WI|B|331 French St|Bike rack, Peshtigo City Hall||City of Peshtigo
Medford, MN|B|Medford Municipal Pool|Bike rack, Medford swimming pool||City of Medford
Minburn, IA|F|Minburn Depot|Bike repair station, Raccoon River Valley Trail||City of Minburn
Cheshire, MA|B|Farnams Causeway|Bike rack, Farnams Causeway, Ashuwillticook Rail Trail||Town of Cheshire
Roeland Park, KS|S|Granada Park|Granada Park skate park||City of Roeland Park
Waukegan, IL|S|Bowen Park|Bowen Park skate park||Waukegan Park District
Waukegan, IL|S|Callahan Park|Callahan Park BMX track||Waukegan Park District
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
