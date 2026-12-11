"""Records replies downloaded 11 Dec 2026 (afternoon):
 - City of Chico CA (NextRequest #26-2377): PublicBikeFacilities (bike lanes/paths/routes), BidwellParkTrails
   (Bidwell Park trails), BikeandMotorcycleParking (BIKE / MOTORCYCLE parking polygons -> centroids; REMOVED skipped).
 - City of Columbia City IN: Bicycle Rack (Web Mercator) + Columbia City Trail (Indiana East ftUS, .shp only).
 - City of Calabasas CA (NextRequest #26-629): BIKEMAP shapefile, TYPE=Existing only (Future skipped).
 - City of Reedsburg WI: Bike_Routes shapefile + rack list (geocoded by place name) + repair station 240 Railroad St.
 - City of Frostburg MD (NextRequest #26-92): rack list (geocoded), 1st Street lot rack has charging.
 - City of West Chicago IL (NextRequest #26-1247): 2 bike repair stations (map).
 - Susanville CA (#26-217) rack at City Hall; Waycross GA (#26-155) rack at Bailey St Park; Mentor-on-the-Lake OH racks at 3 parks.
    python3 -I tool/replies_dec11c.py
"""
import sys, json, math, hashlib, collections
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool'); sys.path.insert(0, '/home/claude/geomap/tool')
import add_pts, gref, geopandas as gpd, pyogrio
pyogrio.set_gdal_config_options({'SHAPE_RESTORE_SHX': 'YES'})
from shapely.geometry import shape
D = '/home/claude/d14/'; OUT = '/home/claude/mob2/data/trails_user/'
def km(ln): return sum(math.hypot((b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1])), (b[1] - a[1]) * 110.54) for a, b in zip(ln, ln[1:]))
def parts(g): return [list(g.coords)] if g.geom_type == 'LineString' else [list(p.coords) for p in g.geoms]
def dump(fn, key, rows, src, kind='bicycle'):
    grp = collections.defaultdict(list)
    for nm, lab, g in rows:
        if g is not None and not g.is_empty: grp[(nm, lab)] += parts(g)
    out = []
    for (n, l), ls in sorted(grp.items()):
        ls = [[c[:2] for c in x] for x in ls]
        out.append({'id': 'a/' + hashlib.sha1(f'{key}|{n}|{l}'.encode()).hexdigest()[:12], 'name': n, 'ref': None, 'kind': kind, 'network': None, 'operator': None,
                    'km': round(sum(km(x) for x in ls), 2), 'tags': {'bike_facility': l}, 'source': src, 'url': None,
                    'lines': [[v for c in x for v in (round(c[1], 5), round(c[0], 5))] for x in ls if len(x) > 1]})
    json.dump(out, open(OUT + fn, 'w'), separators=(',', ':')); print(fn, len(out), round(sum(x['km'] for x in out), 1))
pts, bad = [], []
def P(key, name, la, lo, tags):
    pts.append([add_pts.hid(key, name, round(la, 6), round(lo, 6)), round(la, 6), round(lo, 6), tags])
def geo(q, city, c0, key, tags, maxkm=6):
    g = gref.geocode(f'{q}, {city}')
    if not g or g[2] < 85 or math.hypot((g[0] - c0[1]) * 84, (g[1] - c0[0]) * 111) > maxkm: bad.append((city, q, g)); return
    P(key, q, g[1], g[0], dict(tags, name=tags.get('name', '') or q))
# --- Chico
S = 'City of Chico CA public records reply #26-2377, Dec 2026'
f = gpd.read_file(D + 'chico_bike_2377/PublicBikeFacilities.shp').to_crs(4326)
lab = lambda t, c: ('Shared-use path' if 'Path' in t else 'Bike route (signed)' if 'Route' in t else 'Buffered bike lane' if 'Buffered' in t else 'Bike lane') + f' ({c})'
dump('chico_ca.json', 'chico', [('Bikeway 99' if 'Bikeway 99' in str(r.facil_type) else 'Chico bikeway', lab(str(r.facil_type), r['class']), r.geometry) for _, r in f.iterrows()], S)
b = gpd.read_file(D + 'chico_bike_2377/BidwellParkTrails.shp').to_crs(4326)
dump('chico_bidwell_park_ca.json', 'bidwell', [(str(r.TRAIL_NAME), 'Bidwell Park trail' + (f' ({r.DIFFICULTY})' if r.DIFFICULTY else '') if r.STATUS == 'Designated' else 'Shared-use path', r.geometry) for _, r in b.iterrows()],
     S + ' (Bidwell Park trails; check City of Chico trail-use rules)', kind='mtb')
pk = gpd.read_file(D + 'chico_bike_2377/BikeandMotorcycleParking.shp').to_crs(3310)
for _, r in pk[pk.type_1.isin(['BIKE', 'MOTORCYCLE'])].iterrows():
    c = gpd.GeoSeries([r.geometry.centroid], crs=3310).to_crs(4326)[0]
    am = 'bicycle_parking' if r.type_1 == 'BIKE' else 'motorcycle_parking'
    P('chico', str(r.globalid), c.y, c.x, {'amenity': am, 'name': 'Bike parking' if am == 'bicycle_parking' else 'Motorcycle parking', 'source': S})
# --- Columbia City IN
S = 'City of Columbia City IN records reply (GIS shapefiles), Dec 2026'
r = gpd.read_file(D + 'archive (3)/Bicycle Rack.shp').set_crs(3857, allow_override=True).to_crs(4326)
for i, g in enumerate(r.geometry): P('columbiacity', str(i), g.y, g.x, {'amenity': 'bicycle_parking', 'name': 'Bike rack', 'source': S})
t = gpd.read_file(D + 'archive (3)/Columbia City Trail.shp').set_crs(2965, allow_override=True).to_crs(4326)
dump('columbia_city_in.json', 'columbiacity', [('Columbia City Trail', 'Shared-use path', g) for g in t.geometry], S)
# --- Calabasas
c = gpd.read_file(D + 'calabasas_26-629/bikemap/BIKEMAP.shp').to_crs(4326)
dump('calabasas_ca.json', 'calabasas', [('Calabasas bikeway', 'Bikeway (existing)', g) for g in c[c.TYPE == 'Existing'].geometry], 'City of Calabasas CA public records reply #26-629 (BIKEMAP), Dec 2026')
# --- Reedsburg WI
S = 'City of Reedsburg WI public records reply, Dec 2026'
rb = gpd.read_file(D + 'archive (1)/Bike_Routes.shp').to_crs(4326)
dump('reedsburg_wi.json', 'reedsburg', [(str(x.Route).split(' - ')[0], 'Bike route (signed)', x.geometry) for _, x in rb.iterrows()], S)
RC = (43.532, -90.003)
for n in ['Viking Village', 'IGA', 'Shopko', 'Webb Middle School', 'Reedsburg Area High School', 'South School', 'Pineview Elementary School', 'Reedsburg Municipal Pool',
          'E Main St & Walnut St', 'E Main St & Webb Ave', 'Westside Elementary School', "Lands' End", 'Reedsburg Area Medical Center', 'Reedsburg Public Library', 'Madison Area Technical College']:
    geo(n, 'Reedsburg, WI', RC, 'reedsburg', {'amenity': 'bicycle_parking', 'name': f'Bike rack - {n}', 'source': S})
geo('240 Railroad St', 'Reedsburg, WI 53959', RC, 'reedsburg', {'amenity': 'bicycle_repair_station', 'name': 'Bike repair station & pump', 'source': S})
# --- Frostburg MD
S = 'City of Frostburg MD public records reply #26-92, Dec 2026'
FC = (39.658, -78.928)
for n, cap in [("She's So Pretty", None), ('Frostburg Public Library', None), ('Palace Theatre', None), ('Verizon', None), ("LG's Wholesome Harvest", None),
               ('City Place Parking Lot', 'multi'), ('Mechanic Street Parking Lot', 'multi'), ('Frostburg Depot', 'multi'), ('Great Allegheny Passage Frostburg Trailhead', 'multi'),
               ('1st Street Parking Lot', 'charge')]:
    tg = {'amenity': 'bicycle_parking', 'name': f'Bike rack - {n}', 'source': S}
    if cap == 'charge': tg['charging'] = 'yes'; tg['name'] += ' (with charging)'
    geo(n + ', Main St' if n == 'Verizon' else n, 'Frostburg, MD', FC, 'frostburg', tg, 4)
for n, lo, la in [('City Place Parking Lot', -78.929318, 39.657251), ('Mechanic Street Parking Lot', -78.921547, 39.653796)]:
    P('frostburg', n, la, lo, {'amenity': 'bicycle_parking', 'name': f'Bike rack - {n}', 'source': S})  # Esri geocode, checked by hand
# --- West Chicago IL
S = 'City of West Chicago IL public records reply #26-1247 (repair station location map), Dec 2026'
geo('West Chicago Metra Station', 'West Chicago, IL', (41.884, -88.204), 'westchicago', {'amenity': 'bicycle_repair_station', 'name': 'Bike repair station - Main St near Metra', 'source': S})
geo('Reed-Keppler Park', 'West Chicago, IL', (41.884, -88.204), 'westchicago', {'amenity': 'bicycle_repair_station', 'name': 'Bike repair station - Reed-Keppler Park (Geneva Spur)', 'source': S})
# --- single racks
geo('66 N Lassen St', 'Susanville, CA 96130', (40.416, -120.653), 'susanville', {'amenity': 'bicycle_parking', 'name': 'Bike rack - City Hall', 'source': 'City of Susanville CA public records reply #26-217, Dec 2026'})
geo('1304 Bailey St', 'Waycross, GA', (31.213, -82.354), 'waycross', {'amenity': 'bicycle_parking', 'name': 'Bike rack - Bailey St Park', 'source': 'City of Waycross GA public records reply #26-155, Dec 2026'})
for n in ['McMinn Park', 'Mentor-on-the-Lake City Hall', 'Overlook Beach Park']:
    geo(n, 'Mentor-on-the-Lake, OH', (41.705, -81.36), 'mentorlake', {'amenity': 'bicycle_parking', 'name': f'Bike rack - {n}', 'source': 'City of Mentor-on-the-Lake OH records reply, Dec 2026'}, 4)
print('bad', bad)
print('points', len(pts), add_pts.add(pts, 12))
