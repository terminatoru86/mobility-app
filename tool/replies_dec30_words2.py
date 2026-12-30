"""30 Dec 2026: racks, repair stations and motorcycle spaces that offices described in words ("behind the library", "at the pool").
Address -> US Census geocoder; named place -> OpenStreetMap (Nominatim). A road, a town centre or a place in another town is refused.
Nothing is added when the app already has the same kind of place within 80 m.
    python3 tool/replies_dec30_words.py [write]"""
import collections, hashlib, json, math, os, re, sys, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); UA = {'User-Agent': 'MOBIlity-app/1.0'}
B, F, M = 'bicycle_parking', 'bicycle_repair_station', 'motorcycle_parking'
# town, state | kind | query (address, place or lat,lon) | name | spaces | operator
P = [l.split('|') for l in """
Oak Forest, IL|B|15601 S Central Ave|Bike rack, Central Park|10|Oak Forest Park District
Oak Forest, IL|B|4412 Henry St|Bike rack, Don Gorman Recreation Center|6|Oak Forest Park District
Yoakum, TX|B|810 Front St|Bike rack, Carl and Mary Welhausen Library||City of Yoakum
Hartville, OH|B|127 S Prospect Ave|Bike rack, 127 S Prospect||Village of Hartville
Windsor Heights, IA|F|6900 School St|Bike repair station, Colby Park||City of Windsor Heights
Rochelle Park, NJ|B|151 W Passaic St|Bike rack, Rochelle Park Municipal Building||Township of Rochelle Park
Rochelle Park, NJ|B|Carlock Field|Bike rack, Carlock Field||Township of Rochelle Park
Tallmadge, OH|B|183 Maca Dr|Bike rack, Maca Park||City of Tallmadge
Tallmadge, OH|B|46 N Munroe Rd|Bike rack, Tallmadge Recreation Center||City of Tallmadge
Melrose, MN|B|225 1st St NE|Bike rack, Melrose City Center||City of Melrose
Melrose, MN|B|105 E Main St|Bike shelter, Lake Wobegon Trail (near Coborn's)||City of Melrose
Rockland, ME|F|Tillson Avenue|Bike repair station, Tillson Avenue restrooms||City of Rockland
Libertyville, IL|F|Adler Park|Bike repair station, Adler Park bike path||Village of Libertyville
Libertyville, IL|F|Libertyville Station|Bike repair station, downtown Metra station||Village of Libertyville
Mount Pleasant, MI|F|331 N Main St|Bike repair station, Island Park||City of Mt. Pleasant
Mount Pleasant, MI|F|101 N Main St|Bike repair station, Town Center||City of Mt. Pleasant
Modesto, CA|B|11th Street & J Street|Bike corral, 11th and J Street||City of Modesto
Red Bank, NJ|F|90 Monmouth St|Bike repair station, 90 Monmouth St||Borough of Red Bank
Lake City, IA|B|Lake City Public Library|Bike rack, Lake City library||City of Lake City
Lake City, IA|B|Maple Grove Park|Bike rack, Maple Grove Park and Campground||City of Lake City
Mount Ayr, IA|B|109 W Madison St|Bike rack, Ringgold County Courthouse||Ringgold County
Deer Lodge, MT|B|409 Missouri Ave|Bike rack, Powell County Courthouse||Powell County
Ventura, CA|B|1901 Spinnaker Dr|Bike rack, Channel Islands National Park Visitor Center||National Park Service
Seneca Falls, NY|B|136 Fall St|Bike racks, Women's Rights National Historical Park visitor center||National Park Service
Carrier Mills, IL|B|Carrier Mills-Stonefort Public Library|Bike rack, Carrier Mills library||Carrier Mills
Mosier, OR|B|Chamberlin Park|Bike rack, Chamberlin Park||City of Mosier
Fairlee, VT|B|Fairlee Railroad Station|Bike rack, Fairlee train station||Town of Fairlee
Worthington, MA|B|2 Packard Park|Bike rack, Packard Park||Town of Worthington
Millersville, PA|B|Freedom Memorial Park|Bike racks, Freedom Memorial Park||Millersville Borough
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
