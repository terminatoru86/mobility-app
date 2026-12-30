"""30 Dec 2026: second pass of the places described in words: exact coordinates or addresses found one by one.   python3 -I ... [write]"""
import json, os, sys, hashlib, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = ROOT + '/data/user_official.json'; u = json.load(open(P))
B, F = 'bicycle_parking', 'bicycle_repair_station'; hv = lambda a, b, c, d: math.hypot((a - c) * 110540, (b - d) * 111320 * math.cos(math.radians(a)))
A = 'Position from the address or the park, not surveyed'; G = 'Coordinates sent by the office'
L = [(B, 41.884965, -88.022655, 'Bike rack, Lilacia Park office', 'Lombard Park District', 3, A), (B, 42.2326, -88.3445, 'Bike rack, Main Beach', 'Crystal Lake Park District', '', A), (B, 38.55021, -89.96063, 'Bike rack, Clinton Hills Park', 'Village of Swansea', '', A), (B, 42.42115, -87.88562, 'Bike racks, Waukegan SportsPark', 'Waukegan Park District', '', A), (B, 41.88934, -88.00792, 'Bike racks, Lombard Common', 'Lombard Park District', 14, A),
 (F, 43.16537, -85.56617, 'Bike repair station and air pump, Trestle Park', 'Algoma Township', '', A), (B, 42.79602, -86.16182, 'Bike rack, Community Park', 'Park Township', '', A), (B, 38.72778, -89.89245, 'Bike racks, Tri-Township Park', 'Tri-Township Park District', '', A), (F, 38.72778, -89.89245, 'Bike repair station, Tri-Township Park', 'Tri-Township Park District', '', A),
 (B, 45.05419, -87.75192, 'Bike rack, Peshtigo City Hall', 'City of Peshtigo', '', A), (B, 42.04985, -71.87964, 'Bike rack, Webster public library', 'Town of Webster', '', A), (B, 30.458334, -94.387404, 'Bike rack, Big Thicket Visitor Center', 'National Park Service', '', G),
 (B, 41.294492, -72.575116, 'Bike rack, 8 Campus Drive', 'Town of Madison', '', A), (B, 41.272336, -72.611662, 'Bike rack, Surf Club', 'Town of Madison', '', A), (F, 41.272336, -72.611662, 'Bike repair station, Surf Club', 'Town of Madison', '', A), (B, 41.270932, -72.608025, 'Bike rack, 97 West Wharf Road', 'Town of Madison', '', A),
 (B, 41.270823, -72.590603, 'Bike rack, 122 Middle Beach Road', 'Town of Madison', '', A), (B, 41.279744, -72.594203, 'Bike rack, 801 Boston Post Road', 'Town of Madison', '', A), (B, 42.125779, -71.643511, 'Bike rack, Northbridge Skate Park', 'Town of Northbridge', '', G)]
u = [r for r in u if not (r[3].get('operator') == 'Town of Northbridge' and 'Dec 2026' in r[3].get('source', ''))]; n = 0
for k, a, o, nm, op, sp, note in L:
    q = [r for r in u if r[3].get('amenity') == k and hv(a, o, r[1], r[2]) < 30]
    if q: print('already there', nm, q[0][3].get('name')); continue
    t = {'amenity': k}
    if k == B: t['bicycle_parking'] = 'stands'
    t.update(name=nm, operator=op)
    if sp: t['capacity'] = str(sp)
    t.update(access='yes', source=op + ' records reply, Dec 2026', note=note); u.append(['usr/' + hashlib.sha1(f'{a:.6f},{o:.6f},{k}'.encode()).hexdigest()[:10], a, o, t]); n += 1
print('added', n)
if 'write' in sys.argv: json.dump(u, open(P, 'w'), separators=(',', ':'), ensure_ascii=False)
