"""Records replies read the evening of 10 Dec 2026 (files in /home/claude/d11):
 - City of Alameda CA NextRequest #26-730: bike_rack.shp (823 racks, capacity) + bike_corral.shp (4 corrals). Private racks kept (publicly usable).
 - Washoe County NV (re-sent as single zip): BikeRacks.shp, 38 racks in county parks.
 - City of Mesquite NV: BicyclePaths.shp, EXISTING bike lanes / routes / sharrows / paths only (proposed left out).
 - City of Port Hueneme CA: KMZ with Class I/III bikeways, repair stations, bike racks (ramps left out).
 - Text: Wabasha MN racks (Heritage Park, library, athletic field & pool), Creede CO rack 408 La Garita Ave, Waterford CT racks (6 sites),
   Los Alamitos CA racks (4 parks), Clinton IL racks on Mr. Lincoln's Square, Chanhassen MN (City Hall / Chan Elementary ball field #3, 10 stalls).
    python3 -I tool/replies_dec10m.py
"""
import sys, json, math, hashlib, re, collections, xml.etree.ElementTree as ET
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool'); sys.path.insert(0, '/home/claude/geomap/tool')
import add_pts, geopandas as gpd, gref
OUT = '/home/claude/mob2/data/trails_user/'; D = '/home/claude/d11/'
def km(ln): return sum(math.hypot((b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1])), (b[1] - a[1]) * 110.54) for a, b in zip(ln, ln[1:]))
def rec(key, nm, lab, ls, src):
    return {'id': 'a/' + hashlib.sha1(f'{key}|{nm}|{lab}'.encode()).hexdigest()[:12], 'name': nm, 'ref': None, 'kind': 'bicycle', 'network': None, 'operator': None,
            'km': round(sum(km(l) for l in ls), 2), 'tags': {'bike_facility': lab}, 'source': src, 'url': None,
            'lines': [[v for c in l for v in (round(c[1], 5), round(c[0], 5))] for l in ls if len(l) > 1]}
pts = []
SA = 'City of Alameda CA public records reply #26-730 (bike rack / corral shapefiles), Dec 2026'
a = gpd.read_file(D + 'ala/bike_rack.shp').to_crs(4326)
for _, r in a.iterrows():
    if r.geometry is None: continue
    t = {'amenity': 'bicycle_parking', 'source': SA}
    nm = r.get('locationna') or r.get('nearadd')
    if isinstance(nm, str) and nm.strip(): t['name'] = nm.strip()[:80]
    try:
        c = int(r['bikecapaci'] or 0)
        if 0 < c < 100: t['capacity'] = str(c)
    except Exception: pass
    if isinstance(r.get('rackowner'), str) and r['rackowner'].startswith('Private'): t['access'] = 'customers'
    pts.append([add_pts.hid('alameda_rack', str(r.get('facilityid')), round(r.geometry.y, 6), round(r.geometry.x, 6)), round(r.geometry.y, 6), round(r.geometry.x, 6), t])
for _, r in gpd.read_file(D + 'ala/bike_corral.shp').to_crs(4326).iterrows():
    t = {'amenity': 'bicycle_parking', 'bicycle_parking': 'corral', 'name': 'Bike corral - ' + str(r.get('locationna') or ''), 'source': SA}
    try:
        c = int(r['bikecapaci'] or 0)
        if 0 < c < 100: t['capacity'] = str(c)
    except Exception: pass
    pts.append([add_pts.hid('alameda_corral', str(r.get('locationna')), round(r.geometry.y, 6), round(r.geometry.x, 6)), round(r.geometry.y, 6), round(r.geometry.x, 6), t])
SW = 'Washoe County NV Community Services public records reply #26-3732 (BikeRacks shapefile), Dec 2026'
for _, r in gpd.read_file(D + 'wash/BikeRacks.shp').iterrows():
    try: la, lo = float(r['Lat']), float(r['Long'])
    except Exception: continue
    if not (38 < la < 42 and -121 < lo < -118):
        g = gpd.GeoSeries([r.geometry], crs=gpd.read_file(D + 'wash/BikeRacks.shp').crs).to_crs(4326).iloc[0]; la, lo = g.y, g.x
    pts.append([add_pts.hid('washoe_rack', str(r['Name']), round(la, 5), round(lo, 5)), round(la, 6), round(lo, 6), {'amenity': 'bicycle_parking', 'name': f"Bike rack - {str(r['Name']).title()}", 'source': SW}])
# Port Hueneme KMZ
SP = 'City of Port Hueneme CA public records reply PRR 26-321 (KMZ map), Dec 2026'
ns = {'k': 'http://www.opengis.net/kml/2.2'}
root = ET.parse(D + 'ph/doc.kml').getroot(); lines = []
for pm in root.iter('{http://www.opengis.net/kml/2.2}Placemark'):
    nm = (pm.findtext('k:name', default='', namespaces=ns) or '').strip()
    for p in pm.iter('{http://www.opengis.net/kml/2.2}Point'):
        lo, la = map(float, p.findtext('k:coordinates', namespaces=ns).strip().split(',')[:2])
        if re.search(r'repair|reapir', nm, re.I): t = {'amenity': 'bicycle_repair_station', 'name': 'Bicycle repair station'}
        elif re.search(r'rack', nm, re.I): t = {'amenity': 'bicycle_parking', 'name': 'Bike rack'}
        else: continue
        t['source'] = SP; pts.append([add_pts.hid('port_hueneme', nm, round(la, 5), round(lo, 5)), round(la, 6), round(lo, 6), t])
    for ls in pm.iter('{http://www.opengis.net/kml/2.2}LineString'):
        c = [tuple(map(float, x.split(',')[:2])) for x in ls.findtext('k:coordinates', namespaces=ns).split()]
        lab = 'Shared-use path (Class I)' if 'Class I' in nm and 'III' not in nm else ('Bike route (Class III)' if 'III' in nm and 'Class I ' not in nm else 'Path / bike route (Class I & III)')
        lines.append(rec('port_hueneme_ca', nm.replace('&amp;', '&'), lab, [c], SP))
json.dump(lines, open(OUT + 'port_hueneme_ca.json', 'w'), separators=(',', ':')); print('Port Hueneme lines', len(lines), round(sum(x['km'] for x in lines), 1))
# Mesquite NV
SM = 'City of Mesquite NV public information reply (BicyclePaths shapefile, existing facilities), Dec 2026'
m = gpd.read_file(D + 'mes/BicyclePaths_Mesquite/BicyclePaths.shp').to_crs(4326)
grp = collections.defaultdict(list); LAB = {'LANE': 'Bike lane', 'ROUTE': 'Bike route', 'SHARROW': 'Shared lane (sharrow)', 'PATH': 'Shared-use path'}
for _, r in m.iterrows():
    if r['BK_STATUS'] != 'EXISTING' or r['BIKE'] not in LAB or r.geometry is None: continue
    gs = [r.geometry] if r.geometry.geom_type == 'LineString' else list(r.geometry.geoms)
    grp[(str(r['STNAME'] or '').title(), LAB[r['BIKE']])] += [list(g.coords) for g in gs]
ml = [rec('mesquite_nv', f'{n} ({l.lower()})' if n else f'Mesquite {l.lower()}', l, ls, SM) for (n, l), ls in sorted(grp.items())]
json.dump(ml, open(OUT + 'mesquite_nv.json', 'w'), separators=(',', ':')); print('Mesquite', len(ml), round(sum(x['km'] for x in ml), 1))
# text
T = [('Heritage Park, Main St W & Walnut Ave, Wabasha, MN', 'Bike rack - Heritage Park (under Hwy 60 bridge)', 'City of Wabasha MN'),
     ('206 2nd St W, Wabasha, MN 55981', 'Bike rack - Wabasha Public Library', 'City of Wabasha MN'),
     ('900 Hiawatha Dr E, Wabasha, MN 55981', 'Bike rack - Athletic Field & Swimming Pool', 'City of Wabasha MN'),
     ('408 La Garita Ave, Creede, CO 81130', 'Bike rack', 'City of Creede CO'),
     ('739 Vauxhall Street Ext, Waterford, CT 06385', 'Bike rack - Leary Park', 'Town of Waterford CT'),
     ('305 Great Neck Rd, Waterford, CT 06385', 'Bike rack - Waterford Beach Park', 'Town of Waterford CT'),
     ('15 Rope Ferry Rd, Waterford, CT 06385', 'Bike rack - Town Hall basketball courts', 'Town of Waterford CT'),
     ('174 Boston Post Rd, Waterford, CT 06385', 'Bike rack - Civic Triangle Playground', 'Town of Waterford CT'),
     ('24 Rope Ferry Rd, Waterford, CT 06385', 'Bike rack - Waterford Community Center', 'Town of Waterford CT'),
     ('55 New Shore Rd, Waterford, CT 06385', 'Bike rack - Pleasure Beach parking lot', 'Town of Waterford CT'),
     ('Los Alamitos Community Center, Los Alamitos, CA', 'Bike rack - Community Center', 'City of Los Alamitos CA'),
     ('Little Cottonwood Park, Los Alamitos, CA', 'Bike rack - Little Cottonwood Park', 'City of Los Alamitos CA'),
     ('Orville R. Lewis Park, Los Alamitos, CA', 'Bike rack - Orville R. Lewis Park', 'City of Los Alamitos CA'),
     ('Stearns Park, Los Alamitos, CA', 'Bike rack - Stearns Park', 'City of Los Alamitos CA'),
     ("Mr. Lincoln's Square, Clinton, IL", "Bike racks - Mr. Lincoln's Square", 'City of Clinton IL'),
     ('7700 Market Blvd, Chanhassen, MN 55317', 'Bike racks - City Hall / Chan Elementary ball field #3', 'City of Chanhassen MN')]
bad = []
for q, nm, src in T:
    g = gref.geocode(q)
    if not g or g[2] < 88: bad.append((q, g)); continue
    t = {'amenity': 'bicycle_parking', 'name': nm, 'source': f'{src} (public records reply, Dec 2026)'}
    if 'Chanhassen' in src: t['capacity'] = '10'
    pts.append([add_pts.hid('dec10m', q), round(g[1], 6), round(g[0], 6), t])
print('bad', bad)
print('points', len(pts), add_pts.add(pts, 10))
