"""30 Dec 2026: bike racks, repair stations and motorcycle parking that offices described in words or in lists (replies of 24-30 December).
Street addresses go through the US Census geocoder, named places through OpenStreetMap (Nominatim, 1 request a second).
    python3 -I tool/replies_dec30_places.py [write]"""
import collections, hashlib, json, math, os, sys, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = 'write' in sys.argv
B, F, M = 'bicycle_parking', 'bicycle_repair_station', 'motorcycle_parking'
L = [  # kind, what to look up, name, operator, spaces ('' = not told)
 (B, '9 E North St, Lititz, PA', None, None, None)] and []
def add(town, op, rows): L.extend((k, q if q.endswith(town) else q + ', ' + town, n, op, s) for k, q, n, s in rows)
add('Frankfort, IL', 'Village of Frankfort', [(B, 'Breidert Green', 'Bike corrals, Breidert Green', ''), (F, 'Breidert Green', 'Bike repair station, Breidert Green', '')])
add('Lititz, PA', 'Borough of Lititz', [(B, 'Spruce Street Park', 'Bike rack, Spruce Street Park', 10)])
add('Bear Lake, MI', 'Pleasanton Township', [(B, '14171 Lakeside Ave', 'Bike rack, May Buell Park', 6)])
add('Belleview, FL', 'City of Belleview', [(B, 'Lake Lillian', 'Bike rack, Lake Lillian Park', 5)])
add('Waukegan, IL', 'Waukegan Park District', [(B, q, 'Bike rack' + ('s' if n > 1 else '') + ', ' + q, '') for q, n in (('Arbor Park', 2), ('Bevier Park', 1), ('Graham Park', 1), ('Waukegan SportsPark', 6), ('Ben Diamond Park', 1), ('Victory Park', 1), ('Bedrosian Park', 1), ('Rose Park', 3), ('Hinkston Park', 2))])
add('Vernon Hills, IL', 'Vernon Township', [(B, 'William E. Peterson Park', 'Bike rack, William E. Peterson Park', 7)])
add('Buffalo Grove, IL', 'Vernon Township', [(B, 'Prairie View Station', 'Bike racks, Prairie View Metra station', 13)])
add('Geneseo, IL', 'Geneseo Park District', [(B, '541 E North St', 'Bike rack, Geneseo Community Center (seasonal)', ''), (B, '501 E North St', 'Bike racks, Edwards Aquatic Center (seasonal)', ''), (B, '407 E North St', 'Bike rack, Athletic Field (seasonal)', '')])
add('Scappoose, OR', 'City of Scappoose', [(B, '33568 E Columbia Ave', 'Bike rack, Scappoose City Hall', '')])
add('Danielson, CT', 'Town of Killingly', [(M, '3 Mechanic St', 'Motorcycle parking, Mechanic Street lot', 4)])
add('Lombard, IL', 'Lombard Park District', [(B, 'Paradise Bay Water Park', 'Bike racks, Paradise Bay Water Park', 35), (B, 'Madison Meadow Park', 'Bike racks, Madison Meadow', 12), (B, 'Lombard Common', 'Bike racks, Lombard Common', 14)])
add('Lombard, IL', 'York Center Park District', [(B, '1609 S Luther Ave', 'Bike racks, York Center Park District', '')])
add('Holland, MI', 'Park Township', [(B, '52 152nd Ave', 'Bike rack, Park Township office', ''), (B, 'Stu Visser Trails', 'Bike rack, Stu Visser Trails', ''), (B, 'Ransom Park', 'Bike rack, Ransom Park', '')])
add('Hickory Hills, IL', 'Hickory Hills Park District', [(B, 'Krueger Park', 'Bike rack, Krueger Park', 2), (B, 'Kasey Meadow Park', 'Bike rack, Kasey Meadow', 4)])
add('Novato, CA', 'Bel Marin Keys Community Services District', [(B, '4 Montego Key', 'Bike rack, Bel Marin Keys Community Services District', '')])
add('Yoakum, TX', 'City of Yoakum', [(B, '810 Front St', 'Bike rack, Welhausen Library', '')])
add('Hayward, WI', 'Sawyer County', [(B, 'Sawyer County Courthouse', 'Bike rack, Sawyer County Courthouse', '')])
add('Hartville, OH', 'Village of Hartville', [(B, '127 S Prospect Ave', 'Bike rack, 127 S Prospect', '')])
add('Westville, IL', 'Village of Westville', [(B, 'Zamberletti Park', 'Bike racks, Zamberletti Park', '')])
add('Severance, CO', 'Town of Severance', [(B, 'Community Park', 'Bike racks, Community Park', ''), (F, 'Community Park', 'Bike repair station, Community Park', '')])
add('Shelburne, VT', 'Town of Shelburne', [(F, '5420 Shelburne Rd', 'Bike repair station, Shelburne town offices', '')])
add('Ventura, CA', 'National Park Service', [(B, '1901 Spinnaker Dr', 'Bike rack, Channel Islands National Park Visitor Center', '')])
add('Sumner, IL', 'Red Hill C.U.S.D. 10', [(B, '110 W Locust St', 'Bike rack, Sumner Attendance Center', 10)])
add('Malta, NY 12020', 'Town of Malta', [(B, '2538 Route 9', 'Bike rack, Malta Court House', ''), (B, '2540 Route 9', 'Bike rack, Malta Town Hall', '')])
add('Mount Ayr, IA', 'Ringgold County', [(B, 'Ringgold County Courthouse', 'Bike rack, Ringgold County Courthouse', '')])
add('Hyde Park, VT', 'Town of Hyde Park', [(B, 'Lanpher Memorial Library', 'Bike rack, Lanpher Memorial Library', '')])
add('Webster, MA', 'Town of Webster', [(B, 'Gladys E. Kelly Public Library', 'Bike rack, Gladys E. Kelly Public Library', '')])
add('Swansea, IL', 'Village of Swansea', [(B, 'Clinton Hill Conservation Park', 'Bike rack, Clinton Hills Park', ''), (B, 'Schranz Park', 'Bike rack, Schranz Park', ''), (B, 'Melvin Price Memorial Park', 'Bike racks, Mel Price Park', ''), (F, 'Melvin Price Memorial Park', 'Bike repair station, Mel Price Park', '')])
0 and add('Whitinsville, MA', 'Town of Northbridge', [(B, '777 Church St', 'Bike rack, Northbridge Skate Park', '')])
add('Jacinto City, TX', 'City of Jacinto City', [(B, 'Jacinto City Library', 'Bike rack, Jacinto City Library', '')])
add('Lancaster, MA', 'Town of Lancaster', [(B, 'Luther Burbank Middle School', 'Bike rack, Burbank and Rowlandson schools', '')])
add('Arcadia, MI', 'Arcadia Township', [(B, '16966 1st St', 'Bike rack, Grebe Park', ''), (F, '16966 1st St', 'Bike repair station, Grebe Park', '')])
add('Golconda, IL', 'Pope County', [(B, 'Pope County Courthouse', 'Bike rack, Pope County Courthouse', 4)])
add('Sleepy Hollow, IL', 'Village of Sleepy Hollow', [(B, 'Sabatino Park', 'Bike rack, Sabatino Park', '')])
add('Rockford, MI', 'Algoma Township', [(F, 'Trestle Park', 'Bike repair station and air pump, Trestle Park', '')])
add('Syracuse, KS', 'Hamilton County', [(B, 'Hamilton County Library', 'Bike rack, Hamilton County Library', '')])
add('Millersville, PA', 'Borough of Millersville', [(B, 'Freedom Memorial Park', 'Bike racks, Freedom Memorial Park', '')])
add('Howard City, MI', 'Hauenstein Reynolds Township Library', [(B, 'Reynolds Township Library', 'Bike rack, Reynolds Township Library', 6)])
add('Carlyle, IL', 'City of Carlyle', [(B, 'General Dean Suspension Bridge', 'Bike rack, General Dean Suspension Bridge', '')])
add('Victor, NY', 'Town of Victor', [(F, '7405 Dryer Rd', 'Bike air pump, Dryer Road Park', '')])
add('Groton, VT', 'Town of Groton', [(F, 'Groton Free Public Library', 'Bike repair station, Groton library', '')])
add('Centerville, MN', 'City of Centerville', [(F, 'Laurie LaMotte Memorial Park', 'Bike repair station, Laurie LaMotte Memorial Park', '')])
add('Manheim, PA', 'Penn Township', [(B, '97 N Penryn Rd', 'Bike rack, Penn Township office', '')])
add('Walla Walla, WA', 'National Park Service', [(B, 'Whitman Mission National Historic Site', 'Bike rack, Whitman Mission parking area', '')])
add('Seneca Falls, NY', 'National Park Service', [(B, '136 Fall St', 'Bike racks, Women\'s Rights National Historical Park Visitor Center', ''), (B, '32 Washington St', 'Bike rack, Elizabeth Cady Stanton House', '')])
add('Reynoldsville, PA', 'Borough of Reynoldsville', [(B, '539 Dietz Aly', 'Bike rack, Reynoldsville municipal pool', '')])
add('Mill Valley, CA', 'Strawberry Recreation District', [(B, '118 E Strawberry Dr', 'Bike rack, Strawberry Recreation Center', 3)])
add('Harrison, MI', 'Hamilton Township', [(B, '3042 N Rodgers Ave', 'Bike rack, Hamilton Township Park', '')])
add('North Ogden, UT', 'City of North Ogden', [(B, a, 'Bike rack' + ('s' if n > 1 else '') + ', ' + p, '') for a, p, n in (('2050 N 575 E', 'Orton Park', 1), ('2950 N 900 E', 'McGriff Park', 1), ('875 E 3300 N', 'Mountain View Park', 2), ('220 E Elberta Dr', 'Lomond View Park', 2), ('332 E Pleasant View Dr', 'Waterworks Park', 2), ('2480 N 200 E', 'North Shore Aquatic Center', 1))])
add('Crystal Lake, IL', 'Crystal Lake Park District', [(B, a, 'Bike rack, ' + p, '') for a, p in (('1 E Crystal Lake Ave', 'Park District office'), ('550 Blackthorn Ln', 'Asbury Park'), ('875 Canterbury Dr', 'Canterbury School Park'), ('701 Juniper Ln', 'Feinberg Park'), ('690 Alexandra Blvd', 'Fetzner Park'), ('925 Sarasota Ln', 'Four Colonies Park'), ('1800 Thomasville Ln', 'Ken Bird Park'), ('407 Buckingham Ln', 'Knaack Park'), ('556 Coventry Ln', 'Ladd Park'), ('1270 Westport Ridge', 'Sam Johns Park'), ('1261 Amberwood Dr', 'Sterling Meadows Park'), ('431 N Walkup Rd', 'Veterans Acres Rotary building'), ('180 Midlane Dr', 'Woodland Estates Park'), ('1420 Willow Tree Dr', 'Woodscreek Park'), ('4201 Wyndwood Dr', 'Wyndwood Park'), ('1251 W Terra Cotta Ave', 'Lippold Park Grand Oaks'), ('Lippold Park', 'Lippold Park softball fields'))] + [(F, '1420 Willow Tree Dr', 'Bike repair station, Woodscreek Park', '')])
add('Lakewood, IL', 'Crystal Lake Park District', [(B, '6904 Haligus Rd', 'Bike rack, Lakewood Meadows', '')])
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
