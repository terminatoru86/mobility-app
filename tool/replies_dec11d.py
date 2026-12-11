"""Records replies 11 Dec 2026 with rack locations given as place names (geocoded, Esri):
 - Town of Uxbridge MA DPW: racks at Uxbridge High School, Pout Pond Beach, Whitin School, Taft School, Library, Hecla basketball courts, Town Park.
 - City of Sheffield IA: racks at Timeless Treasures, Sheffield Public Library, Sheffield swimming pool.
 - Village of Brockport NY: racks in Corbett Park and Monica Andrews Park; bike repair station at the Welcome Center on Water Street.
    python3 -I tool/replies_dec11d.py
"""
import sys, math
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/geomap/tool')
import add_pts, gref
pts, bad = [], []
def geo(q, city, c0, key, tags, maxkm=5):
    g = gref.geocode(f'{q}, {city}')
    if not g or g[2] < 85 or math.hypot((g[0] - c0[1]) * 84, (g[1] - c0[0]) * 111) > maxkm: bad.append((city, q, g)); return
    la, lo = round(g[1], 6), round(g[0], 6); pts.append([add_pts.hid(key, q, la, lo), la, lo, tags])
S = 'Town of Uxbridge MA DPW public records reply, Dec 2026'
for n in ['Uxbridge High School', 'Pout Pond Beach', 'Whitin School', 'Taft Early Learning Center', 'Thayer Memorial Library', 'Hecla Street basketball courts', 'Uxbridge Town Park']:
    geo(n, 'Uxbridge, MA', (42.077, -71.63), 'uxbridge', {'amenity': 'bicycle_parking', 'name': f'Bike rack - {n}', 'source': S}, 7)
S = 'City of Sheffield IA public records reply, Dec 2026'
for n in ['Timeless Treasures', 'Sheffield Public Library', 'Sheffield Swimming Pool']:
    geo(n, 'Sheffield, IA 50475', (42.893, -93.215), 'sheffield', {'amenity': 'bicycle_parking', 'name': f'Bike rack - {n}', 'source': S})
S = 'Village of Brockport NY FOIL response, Dec 2026'
for n in ['Corbett Park', 'Monica Andrews Park']:
    geo(n, 'Brockport, NY', (43.214, -77.94), 'brockport', {'amenity': 'bicycle_parking', 'name': f'Bike rack - {n}', 'source': S})
geo('Brockport Welcome Center, 11 Water St', 'Brockport, NY', (43.214, -77.94), 'brockport', {'amenity': 'bicycle_repair_station', 'name': 'Bike repair station - Welcome Center (Water St)', 'source': S})
print('bad', bad); print('points', len(pts), add_pts.add(pts, 12))
