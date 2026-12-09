"""Audit 9 Dec, part 2: Portland ME bicycle parking package (698 racks) (Niles IL shared-use paths are polygons, skipped).
    python3 -I tool/replies_dec09d.py"""
import sys, json, glob, runpy, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool')
import add_pts, geopandas as gpd
pts = []
p = glob.glob('/home/claude/gis_w/portland/x0/**/*.gdb', recursive=True)[0]
d = gpd.read_file(p).to_crs(4326)
for i, r in d.reset_index(drop=True).iterrows():
    t = {'amenity': 'bicycle_parking', 'source': 'City of Portland ME (public records reply, Dec 2026)'}
    if isinstance(r['Name'], str) and r['Name'].strip(): t['bicycle_parking'] = r['Name'].strip()
    pts.append([add_pts.hid('portland_me_racks', i, round(r.geometry.y, 5), round(r.geometry.x, 5)), round(r.geometry.y, 6), round(r.geometry.x, 6), t])
a, dup = add_pts.add(pts, 12); print('Portland ME racks', len(pts), 'added', a, 'dup', dup)
