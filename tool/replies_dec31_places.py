"""31 Dec 2026: racks and repair stations named in the replies of 31 December.  python3 -I tool/replies_dec31_places.py [write]"""
import collections, hashlib, json, math, os, sys, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = 'write' in sys.argv
B, F, M = 'bicycle_parking', 'bicycle_repair_station', 'motorcycle_parking'
L = [  # kind, what to look up, name, operator, spaces ('' = not told)
 (B, '9 E North St, Lititz, PA', None, None, None)] and []
def add(town, op, rows): L.extend((k, q if q.endswith(town) else q + ', ' + town, n, op, s) for k, q, n, s in rows)
add('Medford, MN', 'City of Medford', [(B, '205 2nd Ave NW', 'Bike rack, Medford Swimming Pool', '')])
add('Le Roy, IL', 'Le Roy Community Park District', [(B, '304 E Washington St', 'Bike rack, Le Roy Community Park District', '')])
add('Webster, MA', 'Town of Webster', [(B, 'Memorial Beach', 'Bike rack, Memorial Beach', ''), (B, '85 Slater St', 'Bike rack, Slater Street Park', '')])
add('Fort Recovery, OH', 'Village of Fort Recovery', [(B, 'Community Park', 'Bike rack, Community Park', ''), (B, 'Fort Site Park', 'Bike rack, Fort Site Park', '')])
add('Jackson, MN', 'City of Jackson', [(B, '311 3rd St', 'Bike rack, Jackson County Library', ''), (B, 'Getty Park', 'Bike rack, Getty Park', '')])
add('Carol Stream, IL', 'Village of Carol Stream', [(B, '500 N Gary Ave', 'Bike rack, Carol Stream Village Hall', '')])
add('Milltown, NJ', 'Borough of Milltown', [(B, 'Milltown Public Library', 'Bike rack, Milltown Public Library', ''), (B, 'Milltown Pool', 'Bike rack, Milltown Borough Pool', '')])
add('Estes Park, CO', 'Estes Valley Recreation and Park District', [(B, '660 Community Dr', 'Bike racks, Estes Valley Community Center', ''), (F, 'Stanley Park', 'Bike repair station, Stanley Park bike park', '')])
add('Adel, IA', 'City of Adel', [(F, 'Rotary Plaza', 'Bike repair station, Rotary Plaza, Raccoon River Valley Trail', ''), (F, '218 Nile Kinnick Dr S', 'Bike repair station, Rotary Plaza, Raccoon River Valley Trail', '')])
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
