"""Records replies, 11 Dec 2026:
 - City of Eustis FL (NextRequest #26-1206): BikeRacksDec2026 shapefile, 16 racks (park names).
 - City of Rio Vista CA (NextRequest #26-158): rack addresses with number of spaces, geocoded (Esri).
 Fishers IN Paths and Rancho Cucamonga Bicycle Plan go through tool/trails_official.py (FIXED).
    python3 -I tool/replies_dec11.py
"""
import sys, glob
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool'); sys.path.insert(0, '/home/claude/geomap/tool')
import add_pts, gref, geopandas as gpd
pts, bad = [], []
d = gpd.read_file(glob.glob('/home/claude/d13/eus/*.shp')[0]).to_crs(4326)
for _, r in d.iterrows():
    if str(r.get('status') or '').lower().startswith('remov'): continue
    la, lo = round(r.geometry.y, 6), round(r.geometry.x, 6)
    tg = {'amenity': 'bicycle_parking', 'name': f"Bike rack - {r['name_of_pa']}" if r.get('name_of_pa') else 'Bike rack',
          'source': 'City of Eustis FL public records reply #26-1206 (BikeRacksDec2026), Dec 2026'}
    pts.append([add_pts.hid('eustis', str(r['globalid']), la, lo), la, lo, tg])
SR = 'City of Rio Vista CA public records reply #26-158, Dec 2026'
for a, n in [('37 N Front St', 2), ('10 N 2nd St', 2), ('20 N 2nd St', 2), ('44 S 2nd St', 2), ('150 Main St', 4), ('200 Main St', 2), ('201 Main St', 2), ('299 Main St', 2), ('300 Main St', 2)]:
    g = gref.geocode(f'{a}, Rio Vista, CA 94571')
    if not g or g[2] < 90: bad.append((a, g)); continue
    lo, la = round(g[0], 6), round(g[1], 6)
    pts.append([add_pts.hid('riovista', a, la, lo), la, lo, {'amenity': 'bicycle_parking', 'capacity': str(n), 'name': f'Bike rack ({a})', 'source': SR}])
print('bad', bad); print('points', len(pts), add_pts.add(pts, 10))
