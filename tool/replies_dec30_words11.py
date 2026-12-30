"""30 Dec 2026: racks, repair stations and motorcycle spaces that offices described in words ("behind the library", "at the pool").
Address -> US Census geocoder; named place -> OpenStreetMap (Nominatim). A road, a town centre or a place in another town is refused.
Nothing is added when the app already has the same kind of place within 80 m.
    python3 tool/replies_dec30_words.py [write]"""
import collections, hashlib, json, math, os, re, sys, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); UA = {'User-Agent': 'MOBIlity-app/1.0'}
B, F, M = 'bicycle_parking', 'bicycle_repair_station', 'motorcycle_parking'
# town, state | kind | query (address, place or lat,lon) | name | spaces | operator
P = [l.split('|') for l in """
Bellwood, PA|B|844 N Tuckahoe St|Bike rack, Antis Township building / Logan Valley Trail|8|Antis Township
Granite City, IL|B|2900 Benton St|Bike racks, Wilson Park|12|Granite City Park District
Granite City, IL|B|3105 Parkview Dr|Bike rack, Worthen Park splash pad|5|Granite City Park District
Ellington, CT|B|Ellington Town Hall|Bike rack, Ellington Town Hall||Town of Ellington
Lykens, PA|F|535 Market St|Bike repair station, former train station||Borough of Lykens
Pittsville, WI|B|Pittsville Community Library|Bike rack, Pittsville Community Library||City of Pittsville
Ambridge, PA|B|P.J. Caul Park|Bike rack, P.J. Caul Park||Borough of Ambridge
Ambridge, PA|F|P.J. Caul Park|Bike repair station, P.J. Caul Park||Borough of Ambridge
Ambridge, PA|B|Walter Panek Park|Bike rack, Walter Panek Park||Borough of Ambridge
Ambridge, PA|B|600 11th St|Bike rack, Ambridge Borough Building||Borough of Ambridge
Fletcher, VT|B|Fletcher Elementary School|Bike rack, Fletcher Elementary School||Town of Fletcher
Marietta, PA|B|190 Rock Point Rd|Bike rack, East Donegal Township building||East Donegal Township
Marietta, PA|F|Riverfront Park|Bike repair station, Riverfront Park||East Donegal Township
Kenilworth, IL|B|410 Kenilworth Ave|Bike rack, Kenilworth Park District|7|Kenilworth Park District
Berkeley, IL|B|Berkeley Park|Bike rack, Berkeley Park|6|Village of Berkeley
Berkeley, IL|F|Berkeley Park|Bike repair station, Berkeley Park||Village of Berkeley
Berkeley, IL|B|1756 Taft Ave|Bike rack, 1756 Taft Avenue|6|Village of Berkeley
Uxbridge, MA|B|Pout Pond Beach|Bike rack, Pout Pond Beach||Town of Uxbridge
Uxbridge, MA|B|Uxbridge Free Public Library|Bike rack, Uxbridge library||Town of Uxbridge
Uxbridge, MA|B|Uxbridge High School|Bike rack, Uxbridge High School||Town of Uxbridge
Uxbridge, MA|B|Taft Early Learning Center|Bike rack, Taft School||Town of Uxbridge
Detroit Lakes, MN|B|Dunton Locks County Park|Bike rack, Dunton Locks County Park||Becker County
Weston, MA|B|11 Town House Rd|Bike rack, Weston Town Hall||Town of Weston
Weston, MA|B|Weston Community Center|Bike rack, Weston Community Center||Town of Weston
Weston, MA|B|Weston Memorial Pool|Bike rack, Weston Memorial Pool||Town of Weston
Weston, MA|B|Burchard Park|Bike rack, Burchard Park||Town of Weston
Weston, MA|B|Cherry Brook Field|Bike rack, Cherry Brook Field||Town of Weston
Weston, MA|B|Weston Town Green|Bike rack, Weston Town Green||Town of Weston
Highland Park, TX|B|Highland Park Town Hall|Bike racks, Highland Park Town Hall||Town of Highland Park
Highland Park, TX|B|Fairfax Park|Bike rack, Fairfax Park||Town of Highland Park
Lincolnville, ME|B|493 Hope Rd|Bike rack, Lincolnville Town Office||Town of Lincolnville
Lincolnville, ME|B|523 Hope Rd|Bike rack, Lincolnville Central School||Town of Lincolnville
Biscayne Park, FL|B|Ed Burke Recreation Center|Bike rack, Ed Burke Park||Village of Biscayne Park
Bismarck, ND|F|Sertoma Park|Bike repair station, Sertoma Park||Bismarck Parks and Recreation District
New Lisbon, WI|B|Heritage Park|Bike rack, Heritage Park playground||City of New Lisbon
Blair, WI|B|122 S Urberg Ave|Bike rack, Blair City Hall|10|City of Blair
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
