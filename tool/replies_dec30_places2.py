"""30 Dec 2026: Coconut Creek FL, list of racks and repair stations by park (records release PRR-2026-1467); places offices named in words: Kirkland WA libraries, San Miguel County CO, Potterville MI (rack coming in spring 2027).  python3 -I tool/replies_dec30_places2.py [write]"""
import collections, hashlib, json, math, os, sys, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = 'write' in sys.argv
B, F, M = 'bicycle_parking', 'bicycle_repair_station', 'motorcycle_parking'
L = [  # kind, what to look up, name, operator, spaces ('' = not told)
 (B, '9 E North St, Lititz, PA', None, None, None)] and []
def add(town, op, rows): L.extend((k, q if q.endswith(town) else q + ', ' + town, n, op, s) for k, q, n, s in rows)
add('Coconut Creek, FL', 'City of Coconut Creek', [(B, '4870 NW 6th St', 'Bike rack, Coco Point Park', ''), (B, '1100 Lyons Rd', 'Bike racks, Coconut Creek Community Center', ''), (F, '1100 Lyons Rd', 'Bike repair station, Coconut Creek Community Center', ''), (B, '900 NW 43rd Ave', 'Bike rack, Donaldson Park / Rowe Activity Center', ''), (B, '4715 NW 30th St', 'Bike racks, George S. Gerber Memorial Park', ''), (B, '5555 Regency Lakes Blvd', 'Bike rack, Lakeside Park', ''), (B, '4966 NW 10th St', 'Bike rack, Lakewood Park', ''), (B, '4455 Sol Press Blvd', 'Bike rack, Coconut Creek Recreation Complex', ''), (F, '4455 Sol Press Blvd', 'Bike repair station, Coconut Creek Recreation Complex', ''), (B, '5005 NW 39th Ave', 'Bike racks, Sabal Pines Park', ''), (F, '5005 NW 39th Ave', 'Bike repair station, Sabal Pines Park', ''), (B, '346 Sunshine Dr', 'Bike rack, Sunshine Drive Park', ''), (B, '700 Lyons Rd', 'Bike racks, Windmill Park', ''), (F, '700 Lyons Rd', 'Bike repair station, Windmill Park', ''), (B, '4800 W Copans Rd', 'Bike racks, Coconut Creek Government Center', '')])
add('Kirkland, WA', 'City of Kirkland', [(F, '308 Kirkland Ave', 'Bike repair station, Kirkland Library main entrance', ''), (F, '12315 NE 143rd St', 'Bike repair station, Kingsgate Library main entrance', '')])
add('Placerville, CO', 'San Miguel County', [(B, 'Down Valley Park', 'Bike rack, Down Valley Park', '')])
add('Potterville, MI', 'City of Potterville', [(B, 'Lake Alliance Park', 'Bike rack, Lake Alliance Park (opening soon, spring 2027)', '')])
UA = {'User-Agent': 'MOBIlity-app/1.0 (public map data import)'}
def get(u):
    for t in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40))
        except Exception: time.sleep(2)
def census(q):
    r = get('https://geocoding.geo.census.gov/geocoder/locations/onelineaddress?' + urllib.parse.urlencode(dict(address=q, benchmark=4, format='json')))
    m = ((r or {}).get('result') or {}).get('addressMatches') or []
    if not m: return None
    a, b = q.upper().split(',')[0].split(), m[0]['matchedAddress'].split(',')[0].split(); D = {'N', 'S', 'E', 'W'}
    if [x for x in a if x in D] != [x for x in b if x in D] or a[0] != b[0]: return None   # another side of town
    return m[0]['coordinates']['y'], m[0]['coordinates']['x'], m[0]['matchedAddress']
def nom(q):
    time.sleep(1.1); r = get('https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode(dict(q=q, format='json', limit=1, countrycodes='us')))
    if not r or r[0]['class'] in ('highway', 'place') and r[0]['type'] != 'house' or 'fire_station' in r[0]['type']: return None   # the middle of a road is not a place
    return float(r[0]['lat']), float(r[0]['lon']), r[0]['class'] + '/' + r[0]['type'] + ' ' + r[0]['display_name']
hv = lambda a, b, c, d: math.hypot((a - c) * 110540, (b - d) * 111320 * math.cos(math.radians(a)))
P = ROOT + '/data/user_official.json'; u = json.load(open(P)); old = [(r[1], r[2], r[3].get('amenity')) for r in u] + [(r[1], r[2], r[3].get('amenity')) for r in json.load(open(ROOT + '/data/city_pts.json'))]
n = d = 0; miss = []
for k, q, name, op, sp in L:
    ad = q[0].isdigit(); g = (census(q) or nom(q)) if ad else nom(q)
    if not g: miss.append((q, name)); continue
    near = [o for o in old if o[2] == k and abs(o[0] - g[0]) < .002 and hv(g[0], g[1], o[0], o[1]) <= (30 if ad else 80)]
    print('dup ' if near else 'new ', k[:14], name, '|', round(g[0], 5), round(g[1], 5), '|', g[2][:95])
    if near: d += 1; continue
    t = {'amenity': k}
    if k == B: t['bicycle_parking'] = 'stands'
    t['name'] = name; t['operator'] = op
    if sp: t['capacity'] = str(sp)
    t.update(access='yes', source=op + ' records reply, Dec 2026', note='Position from the address or the park, not surveyed')
    u.append(['usr/' + hashlib.sha1(f'{g[0]:.6f},{g[1]:.6f},{k}'.encode()).hexdigest()[:10], round(g[0], 6), round(g[1], 6), t]); old.append((g[0], g[1], k)); n += 1
print('ADDED', n, 'already there', d, 'NOT FOUND', miss)
if W: json.dump(u, open(P, 'w'), separators=(',', ':'), ensure_ascii=False)
