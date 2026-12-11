"""Records replies downloaded 11 Dec 2026:
 - City of Liberty Lake WA (#26-800): TRAILS & PATHWAYS shapefile (bike lanes, shared-use paths, Centennial Trail; unsigned shared roadways left out).
 - Draper City UT (GRAMA #26-1632): Bike_lanes (bike lanes, shoulder bikeways, parallel paved bikeways, shared roadways) + 9 bike repair stations.
    python3 -I tool/replies_dec11b.py
"""
import sys, json, math, hashlib, collections
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool')
import add_pts, geopandas as gpd
OUT = '/home/claude/mob2/data/trails_user/'; D = '/home/claude/d13/'
def km(ln): return sum(math.hypot((b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1])), (b[1] - a[1]) * 110.54) for a, b in zip(ln, ln[1:]))
def rec(key, nm, lab, ls, src):
    return {'id': 'a/' + hashlib.sha1(f'{key}|{nm}|{lab}'.encode()).hexdigest()[:12], 'name': nm, 'ref': None, 'kind': 'bicycle', 'network': None, 'operator': None,
            'km': round(sum(km(l) for l in ls), 2), 'tags': {'bike_facility': lab}, 'source': src, 'url': None,
            'lines': [[v for c in l for v in (round(c[1], 5), round(c[0], 5))] for l in ls if len(l) > 1]}
def parts(g): return [list(g.coords)] if g.geom_type == 'LineString' else [list(p.coords) for p in g.geoms]
def dump(fn, key, rows, src):
    grp = collections.defaultdict(list)
    for nm, lab, g in rows: grp[(nm, lab)] += parts(g)
    out = [rec(key, n, l, ls, src) for (n, l), ls in sorted(grp.items())]
    json.dump(out, open(OUT + fn, 'w'), separators=(',', ':')); print(fn, len(out), round(sum(x['km'] for x in out), 1))
d = gpd.read_file(D + 'll/TRAILS & PATHWAYS/TRAILS & PATHWAYS.shp').to_crs(4326)
d = d[~d.Trail_Type.str.contains('Unsigned', na=False) & d.geometry.notna()]
L = {'Bicycle Lane': 'Bike lane', 'Shared Use Path': 'Shared-use path', 'Centennial Trail': 'Shared-use path'}
dump('liberty_lake_wa.json', 'libertylake', [(('Centennial Trail' if r.Trail_Type == 'Centennial Trail' else str(r.Segment_Ro or 'Liberty Lake bikeway')), L.get(r.Trail_Type, r.Trail_Type), r.geometry) for _, r in d.iterrows()],
     'City of Liberty Lake WA public records reply #26-800 (Trails & Pathways shapefile), Dec 2026')
gdb = D + 'dr/Grama_Request_Data.gdb'
b = gpd.read_file(gdb, layer='Bike_lanes').to_crs(4326); b = b[b.geometry.notna()]
LB = {'Bike Lane': 'Bike lane', 'Shoulder Bikeway': 'Shoulder bikeway', 'Parallel Bikeway Paved': 'Shared-use path', 'Signed Shared Roadway': 'Signed shared roadway', 'Marked Shared Roadway': 'Marked shared roadway (sharrows)'}
dump('draper_ut.json', 'draper', [(str(r.LABEL or 'Draper bikeway'), LB.get(r.Bike_Category_Description, 'Bikeway'), r.geometry) for _, r in b.iterrows()],
     'Draper City UT GRAMA reply #26-1632 (Bike_lanes), Dec 2026')
pts = []
for _, r in gpd.read_file(gdb, layer='Bike_Repair_Stations').to_crs(4326).iterrows():
    la, lo = round(r.geometry.y, 6), round(r.geometry.x, 6)
    pts.append([add_pts.hid('draper', str(r.Name), la, lo), la, lo, {'amenity': 'bicycle_repair_station', 'name': f'Bike repair station - {r.Name}', 'source': 'Draper City UT GRAMA reply #26-1632, Dec 2026'}])
print('points', len(pts), add_pts.add(pts, 15))
