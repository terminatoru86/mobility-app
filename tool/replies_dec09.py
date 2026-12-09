"""Data from public-records replies read 4-9 Dec 2026 (Yahoo 'mobility' folder + NextRequest releases).
    python3 -I tool/replies_dec09.py
Points: bike racks / repair stations / bike share / scooter corrals from city GIS + text replies.
Lines: bike lanes, routes and shared-use paths only (existing; no proposed, no walking-only trails).
"""
import json, math, hashlib, collections, re, sys, os, warnings
import geopandas as gpd, pandas as pd
warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool')
import add_pts
import user_text_dec02_geo as G0
import urllib.request, urllib.parse, time


def geo(q):
    if G0.GC.get(q): return G0.GC[q]
    r = None
    try:
        u = 'https://geocoding.geo.census.gov/geocoder/locations/onelineaddress?' + urllib.parse.urlencode({'address': q, 'benchmark': 'Public_AR_Current', 'format': 'json'})
        m = json.load(urllib.request.urlopen(u, timeout=20))['result']['addressMatches']
        if m: r = [m[0]['coordinates']['y'], m[0]['coordinates']['x'], m[0]['matchedAddress']]
    except Exception as e: print('census err', q, e)
    if not r:
        try:
            u = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': q, 'format': 'json', 'limit': 1, 'countrycodes': 'us'})
            f = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'MOBIlity-data/1.0'}), timeout=20))
            if f: r = [float(f[0]['lat']), float(f[0]['lon']), f[0].get('display_name', '')[:80]]
            time.sleep(1.1)
        except Exception as e: print('nominatim err', q, e)
    G0.GC[q] = r; json.dump(G0.GC, open(G0.GCF, 'w'), indent=0)
    return r

H = '/home/claude/'; X, Y, Z = H + 'gis_x/', H + 'gis_y/', H + 'gis_z/'
DL = '/mnt/user-data/uploads/Downloads/'
OUT = H + 'mob2/data/trails_user/'
pts, stats = [], collections.Counter()


def rd(p, layer=None, crs=None):
    g = gpd.read_file(p, layer=layer) if layer else gpd.read_file(p)
    if crs: g = g.set_crs(crs, allow_override=True)
    g = g[g.geometry.notna()]
    return g.to_crs(4326)


def s(v):
    if v is None or (isinstance(v, float) and math.isnan(v)): return None
    v = str(v).strip()
    return v or None


def P(city, key, g, amenity, src, name=None, extra=None):
    """add point layer rows"""
    n0 = len(pts)
    for i, r in g.reset_index(drop=True).iterrows():
        geom = r.geometry
        if geom.geom_type != 'Point': geom = geom.representative_point()
        t = {'amenity': amenity(r) if callable(amenity) else amenity, 'source': src}
        nm = name(r) if callable(name) else None
        if nm: t['name'] = nm
        if extra: t.update({k: v for k, v in extra(r).items() if v})
        pts.append([add_pts.hid(key, i, round(geom.y, 5), round(geom.x, 5)), round(geom.y, 6), round(geom.x, 6), t])
    stats['pts ' + city] += len(pts) - n0


def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))


def L(fname, city, operator, g, label, src, name=None):
    """write a trails_user file; label(r) -> facility type, name(r) -> segment name"""
    grp = collections.defaultdict(list)
    for _, r in g.iterrows():
        geom = r.geometry
        if geom is None or geom.is_empty: continue
        parts = [geom] if geom.geom_type == 'LineString' else list(getattr(geom, 'geoms', []))
        ls = [[list(c)[:2] for c in p.coords] for p in parts if p.geom_type == 'LineString' and len(p.coords) > 1]
        if not ls: continue
        nm = (name(r) if name else None) or ''
        grp[(nm.strip().title() if nm.isupper() else nm.strip(), label(r) if callable(label) else label)] += ls
    res = []
    for (nm, lab), ls in sorted(grp.items()):
        res.append({'id': 'a/' + hashlib.sha1(f'{fname}|{nm}|{lab}'.encode()).hexdigest()[:12],
                    'name': f'{nm} ({lab.lower()})' if nm else f'{city} {lab.lower()}', 'ref': None, 'kind': 'bicycle', 'network': None,
                    'operator': operator, 'km': round(sum(km(l) for l in ls), 2), 'tags': {'bike_facility': lab}, 'source': src, 'url': None,
                    'lines': [[v for c in l for v in (round(c[1], 5), round(c[0], 5))] for l in ls]})
    json.dump(res, open(OUT + fname + '.json', 'w'), separators=(',', ':'))
    stats['km ' + city] += round(sum(r['km'] for r in res), 1)
    return res


RR = lambda c, n: f'{c} (public records reply {n}, Dec 2026)'

# ---------------- POINTS ----------------
g = rd(X + 'City_of_Tehachapi__Bike_Racks/Bike Racks/Bike_Racks.shp')
P('Tehachapi CA', 'tehachapi', g, 'bicycle_parking', RR('City of Tehachapi CA', '#26-412'), lambda r: s(r['Location']), lambda r: {'capacity_note': s(r['Size'])})

g = rd(X + 'City_of_Davis_CA__26-648_GIS_Data/Bike_Rack_Lockers.shp')
P('Davis CA', 'davis', g, lambda r: 'bicycle_parking', RR('City of Davis CA', '#26-648'), None,
  lambda r: {'bicycle_parking': 'lockers' if 'locker' in str(r['rack_type']).lower() else s(r['rack_type']), 'capacity': s(int(r['rack_space'])) if s(r['rack_space']) and float(r['rack_space']) > 0 else None})

g = rd(X + 'City_of_Bloomington_IN__Bike_Repair_Stations_5515279944166280802/Bike_Repair_Stations.shp')
P('Bloomington IN', 'bloom_rep', g, 'bicycle_repair_station', RR('City of Bloomington IN', '#26-891'), lambda r: s(r['Name']))

g = rd(X + 'City_of_Birmingham_MI__Default.gdb/Default.gdb', 'Bike_Repair_Stations')
P('Birmingham MI', 'bham_rep', g, 'bicycle_repair_station', RR('City of Birmingham MI', '#26-1029'))

d = pd.read_excel(H + 'dl_nr/City_of_Janesville_WI/Bike Rack Locations.xlsx').dropna(subset=['Latitude', 'Longitude'])
g = gpd.GeoDataFrame(d, geometry=gpd.points_from_xy(d.Longitude, d.Latitude), crs=4326)
P('Janesville WI', 'janesville', g, 'bicycle_parking', RR('City of Janesville WI', '#26-1771'), lambda r: s(r['Location']), lambda r: {'capacity': s(r['Num. of Bikes'])})

for lay, am in [('Bike_Racks', 'bicycle_parking'), ('Bike_Storage', 'bicycle_parking')]:
    g = rd(Y + 'CovinaBikeData.gdb/CovinaBikeData.gdb', lay)
    P('Covina CA', 'covina' + lay, g, am, RR('City of Covina CA', 'PRR 26-686'),
      lambda r: s(r.get('Location')) if lay == 'Bike_Storage' else s(r.get('Street')), (lambda r: {'bicycle_parking': 'building', 'covered': 'yes'}) if lay == 'Bike_Storage' else None)

for f in ['BikeRacks1.shp', 'BikeRacks2.shp', 'BikeStorage.shp']:
    g = rd(Y + 'GIS_layers/GIS layers/' + f)
    if 'Status' in g: g = g[g['Status'].fillna('Installed').str.contains('Install|Exist', case=False)]
    P('Bangor ME', 'bangor' + f, g, 'bicycle_parking', RR('City of Bangor ME', ''))

g = rd(Y + 'Bike_Racks/Bike Racks.shp')
P('Centennial CO', 'centennial', g, 'bicycle_parking', RR('City of Centennial CO', ''), lambda r: s(r['LOCATION']).title() if s(r['LOCATION']) else None)

g = rd(Y + 'Bike_Racks_Sunrise/Bike_Racks_GPS_Database.shp', crs=2236)
P('Sunrise FL', 'sunrise', g[g.BikeRack == 'Yes'], 'bicycle_parking', RR('City of Sunrise FL', '#270189'), lambda r: s(r['LeisureFac']), lambda r: {'addr': f"{s(r['Addr'])}, Sunrise, FL" if s(r['Addr']) else None})
P('Sunrise FL', 'sunrise_rep', g[g.Repair_St == 'Yes'], 'bicycle_repair_station', RR('City of Sunrise FL', '#270189'), lambda r: s(r['LeisureFac']))

g = pd.concat([rd(DL + 'ATP Bicycle Rack City Wide program.kml', l) for l in ('2023', '2025')])
P('Phoenix AZ', 'phx_atp', g, 'bicycle_parking', 'City of Phoenix Street Transportation, ATP bicycle rack program 2023-2026 (reply to records request, Dec 2026)', lambda r: s(r.get('Name')))

import zipfile, tempfile
tdir = tempfile.mkdtemp(); zipfile.ZipFile(DL + 'Bike Station.kmz').extractall(tdir)
g = rd([os.path.join(tdir, f) for f in os.listdir(tdir) if f.endswith('.kml')][0])
P('Buena Vista CO', 'buenavista', g, lambda r: 'bicycle_repair_station' if 'repair' in str(r.get('Name')).lower() else 'bicycle_parking', RR('Town of Buena Vista CO', ''), lambda r: s(r.get('Name')))

d = pd.read_excel(DL + 'Scooter Corral Locations.xlsx').dropna(subset=['Lattitude', 'Longitude'])
g = gpd.GeoDataFrame(d, geometry=gpd.points_from_xy(d.Longitude, d.Lattitude), crs=4326)
P('Corpus Christi TX', 'cctx_corral', g, 'small_electric_vehicle_parking', RR('City of Corpus Christi TX', '#26-2897'), lambda r: f"Scooter corral #{int(r.iloc[0])}" if s(r.iloc[0]) else 'Scooter corral')

g = rd(Z + 'alamedacountyca__Bike_Parking_Locations/doc.kml')
P('Alameda County CA', 'alamedaco', g, 'bicycle_parking', RR('Alameda County CA', ''), lambda r: s(r.get('Name')))

g = rd(Z + 'cityofelginil__ElginBikeData/ElginBikeRacks.shp')
P('Elgin IL', 'elgin', g, 'bicycle_parking', RR('City of Elgin IL', ''), None, lambda r: {'capacity': s(r.get('capacity'))})

g = rd(Z + 'rockfordil__FOIA_26-6303/FOIA 26-6303/Bike_Racks.shp', crs=3436)
P('Rockford IL', 'rockford', g[g.Status == 'Existing'], 'bicycle_parking', RR('City of Rockford IL', 'FOIA 26-6303'), lambda r: s(r['Location']))

g = rd(Z + 'monroewa__MonroeParksBikeRacks/MonroeParksBikeRacks.shp', crs=2285)
P('Monroe WA', 'monroewa', g[g.FixtureSta.fillna('Installed') == 'Installed'], 'bicycle_parking', RR('City of Monroe WA', ''))

g = rd(Z + 'city_of_ferndale_mi__Bike_Racks_22/Bike_Racks_09142016.shp')
P('Ferndale MI', 'ferndale', g, 'bicycle_parking', RR('City of Ferndale MI', ''))
g = rd(Z + 'city_of_ferndale_mi__bike_repair_stations_22/bike_repair_stations.shp')
P('Ferndale MI', 'ferndale_rep', g, 'bicycle_repair_station', RR('City of Ferndale MI', ''), lambda r: s(r['location']))
g = rd(Z + 'city_of_ferndale_mi__mgo_bikes_share_stations_22/mgo_bikes_share_stations.shp')
P('Ferndale MI', 'ferndale_mogo', g, 'bicycle_rental', RR('City of Ferndale MI', ''), lambda r: f"MoGo station - {s(r['location'])}")

g = rd(H + 'dl_nr2/townofwindsorca/WindsorCA_Bicycle_Racks.shp')
P('Windsor CA', 'windsorca', g, 'bicycle_parking', RR('Town of Windsor CA', ''), lambda r: s(r['ParkName']), lambda r: {'capacity': s(int(r['NumBikes'])) if s(r['NumBikes']) else None})

# text replies -> geocode
T = [
    *[(f'{a}, Chadron, NE 69337', 'bicycle_parking', None, 'City of Chadron NE') for a in ['901 Cedar St', '732 Ann St', '450 Norfolk Ave', '551 E 6th St', '125 Main St', '540 E 10th St', '248 W 2nd St']],
    ('1000 Main St, Chadron, NE 69337', 'bicycle_parking', 'Chadron State College', 'City of Chadron NE'),
    ('8 Lowell St, Carlisle, MA 01741', 'bicycle_parking', 'Ferns Country Store', 'Town of Carlisle MA'),
    ('83 School St, Carlisle, MA 01741', 'bicycle_parking', 'Carlisle Public School', 'Town of Carlisle MA'),
    ('22 Bedford Rd, Carlisle, MA 01741', 'bicycle_parking', 'Gleason Public Library', 'Town of Carlisle MA'),
    ('66 Westford St, Carlisle, MA 01741', 'bicycle_parking', 'Carlisle Town Hall', 'Town of Carlisle MA'),
    *[(f'{p}, Cortland, IL', 'bicycle_parking', p, 'Town of Cortland IL') for p in ['Suppleland Park', 'McPhillips Park', 'Hetchler Park', 'Cortland Community Park', 'Dragon Tail Pond']],
    ('880 S Saginaw St, Lapeer, MI', 'bicycle_parking', 'Lapeer Community Center', 'City of Lapeer MI'),
    ('Lapeer City Hall, Nepessing St, Lapeer, MI', 'bicycle_parking', 'Lapeer City Hall', 'City of Lapeer MI'),
    ('Marguerite deAngeli Library, Lapeer, MI', 'bicycle_parking', 'Marguerite deAngeli Library', 'City of Lapeer MI'),
    ('Oakdale Park, Lapeer, MI', 'bicycle_repair_station', 'Oakdale Trailhead Pavilion', 'City of Lapeer MI'),
    ('Oakdale Park, Lapeer, MI', 'bicycle_parking', 'Oakdale Trailhead Pavilion', 'City of Lapeer MI'),
    ('105 Champagne Ave SW, Red Lake Falls, MN', 'bicycle_parking', 'Red Lake Falls Public Library', 'City of Red Lake Falls MN'),
    ('Diamondville Park, Diamondville, WY', 'bicycle_parking', 'Diamondville Park', 'Town of Diamondville WY'),
    ('324 Front St, Lynden, WA', 'bicycle_repair_station', 'Lynden bike repair station', 'City of Lynden WA'),
    ('Town Green, North St, Bristol, VT', 'bicycle_parking', 'Bristol Town Green', 'Town of Bristol VT'),
    ('Bank of Middlebury, East St, Bristol, VT', 'bicycle_parking', 'Bank of Middlebury', 'Town of Bristol VT'),
    *[(f'{p}, Brooksville, FL', 'bicycle_parking', p, 'City of Brooksville FL') for p in ['Russell Street Park', 'Hernando Park', 'Jerome Brown Community Center', 'Tom Varn Park', 'Brooksville City Hall']],
    *[(f'{p}, Montgomery, OH', 'bicycle_parking', p, 'City of Montgomery OH') for p in ['Weller Park', 'Montgomery Park', 'Pioneer Park', 'Dulle Park', 'Montgomery City Hall']],
    ('312 SE 3rd St, Carrabelle, FL', 'bicycle_parking', None, 'City of Carrabelle FL'),
    ('700 Marine St, Carrabelle, FL', 'bicycle_parking', None, 'City of Carrabelle FL'),
]
gf = pd.read_excel(H + 'dl_nr/City_of_Berea/Bike Project Inventory for Insurance.xlsx', header=None).iloc[3:]
for _, r in gf.iterrows():
    if not s(r.iloc[1]): continue
    a = re.sub(r'^Next to ', '', str(r.iloc[1]))
    T.append((f'{a}, Berea, OH 44017', 'bicycle_parking', r.iloc[0], 'City of Berea OH'))
    if 'Fix-It' in str(r.iloc[2]): T.append((f'{a}, Berea, OH 44017', 'bicycle_repair_station', r.iloc[0], 'City of Berea OH'))
GF = [('Beacon Street', 'Beacon Field', 16), ('14 Court Square', 'City Hall', 4), ('50 Miles Street', 'Energy Park', 12), ('22 Petty Plain Road', 'Green River Park', 8),
      ("1 Nash's Mill Road", 'Green River Swim Area', 20), ('42 Grove Street', 'Hillside Park', 14), ('70 Mountain Road', 'Rocky Mountain Park', 4), ('71 Chapman Street', 'Skate Park', 4),
      ('125 Federal Street', 'Federal Street School', 48), ('70 Shelburne Road', 'Newton School', 20), ('195 Federal Street', 'Greenfield Middle School', 40), ('21 Barr Avenue', 'Greenfield High School', 40),
      ('412 Main Street', 'Greenfield Public Library', 28), ('30 Olive Street', 'Olive Street Parking Garage', 8), ('Main Street', 'Downtown Main Street', 32), ('Shattuck Park, Federal Street', 'Shattuck Park', 40)]
for a, nm, cap in GF: T.append((f'{a}, Greenfield, MA 01301', 'bicycle_parking', nm, 'City of Greenfield MA', cap))
T.append(('Main Street, Greenfield, MA 01301', 'bicycle_repair_station', 'Downtown Main Street', 'City of Greenfield MA'))

miss = []
for row in T:
    addr, am, nm, src = row[:4]
    gg = geo(addr)
    if not gg: miss.append(addr); continue
    t = {'amenity': am, 'source': f'{src} (public records reply, Dec 2026)'}
    if nm: t['name'] = nm
    if len(row) > 4: t['capacity'] = str(row[4])
    pts.append([add_pts.hid('dec09', addr, am, nm), round(gg[0], 6), round(gg[1], 6), t])
    stats['pts text ' + src] += 1

a, dup = add_pts.add(pts, 12)
print('POINTS total', len(pts), '-> added', a, 'dup', dup, '| geocode missing', miss)

# ---------------- LINES (bike facilities only) ----------------
cls = lambda c: {'I': 'Bike path', 'II': 'Bike lane', 'IIB': 'Buffered bike lane', 'III': 'Bike route', 'IV': 'Separated bikeway'}.get(str(c).strip(), 'Bike route')
L('powell_oh', 'Powell', 'City of Powell OH', rd(X + 'City_of_Powell_OH__Shared-Use_Paths_Existing/PowellAllSUPs_Subdivisions_2025_0116.shp'), 'Shared-use path', RR('City of Powell OH', '#26-1504'), lambda r: s(r['PATH_NAME']))
g = rd(X + 'City_of_Davis_CA__26-648_GIS_Data/Bike_Lanes.shp')
L('davis_ca_lanes', 'Davis', 'City of Davis CA', g, lambda r: cls(r['BIKE_CLASS']), RR('City of Davis CA', '#26-648'), lambda r: s(r['FULLSTREET']))
g = rd(X + 'City_of_Davis_CA__26-648_GIS_Data/Bike_Paths.shp'); g = g[g.Complete == 1]
L('davis_ca_paths', 'Davis', 'City of Davis CA', g, 'Bike path', RR('City of Davis CA', '#26-648'), lambda r: s(r.get('Street_Sec')) and None)
L('college_place_wa', 'College Place', 'City of College Place WA', rd(X + 'City_of_College_Place__CP_BikeRoutes_20261202.gdb/CP_BikeRoutes_20261202.gdb', 'Bike_Routes'), 'Bike route', RR('City of College Place WA', '#26-437'), lambda r: s(r['Street']))
g = rd(X + 'Warren_County_NY__FOILDec42026/FOILDec42026/WarrenCountyBikeway.shp')
L('warren_co_ny_bikeway', 'Warren County', 'Warren County NY', g, lambda r: 'Bike path' if 'separated' in str(r['TYPE']).lower() else 'Bike route', RR('Warren County NY', '#26-867'), lambda r: s(r['TRAIL']))
g = rd(X + 'Warren_County_NY__FOILDec42026/FOILDec42026/WarrenCountyMtnBikeTrails.shp')
L('warren_co_ny_mtb', 'Warren County', 'Warren County NY', g, 'Mountain bike trail', RR('Warren County NY', '#26-867'), lambda r: s(r['Trail_Name']))
g = rd(X + 'City_of_Santa_Ana__Bike_Route_2022/Bike_Route_2022.shp'); g = g[g.ROUTE_STAT == 'Existing']
L('santa_ana_ca', 'Santa Ana', 'City of Santa Ana CA', g, lambda r: cls(r['CLASS']), RR('City of Santa Ana CA', '#26-3425'), lambda r: s(r['STREET']))
L('henry_co_ga', 'Henry County', 'Henry County GA', pd.concat([rd(H + 'dl_nr/Henry_County/PanolaTrail.shp').assign(n='Panola Trail'), rd(H + 'dl_nr/Henry_County/ReevesCreekTrail.shp').assign(n='Reeves Creek Trail')]),
  'Multi-use trail', RR('Henry County GA', '#26-16154'), lambda r: r['n'])
g = pd.concat([rd(Y + 'Asphalt_Path/Asphalt_Path.shp'), rd(Y + 'Multi_Use_Path/Multi Use Path.shp', crs=2256)])
L('columbia_falls_mt', 'Columbia Falls', 'City of Columbia Falls MT', g, 'Shared-use path', RR('City of Columbia Falls MT', ''), lambda r: s(r.get('LOCATION')) and None)
g = rd(Y + 'AH_ClintonRiverTrail_SHP/AuburnHillsSidewalksAndTrails.shp')
L('auburn_hills_mi', 'Auburn Hills', 'City of Auburn Hills MI', g, 'Shared-use path', RR('City of Auburn Hills MI', 'FOIA'), lambda r: 'Clinton River Trail')
L('lexington_ma', 'Lexington', 'Town of Lexington MA', rd(Y + 'BikeAccommodation/BikeAccommodation.shp', crs=2249), 'Bike accommodation', RR('Town of Lexington MA', 'Engineering'), lambda r: s(r['Street_Nam']))
L('webster_ny', 'Webster', 'Town of Webster NY', rd(Y + 'BikeTrails/BikeTrails/WebsterBikeTrails.shp'), 'Bike trail', RR('Town of Webster NY', ''), lambda r: s(r['Name']))
g = rd(Y + 'CovinaBikeData.gdb/CovinaBikeData.gdb', 'Bike_Lanes')
L('covina_ca', 'Covina', 'City of Covina CA', g, lambda r: cls({'1': 'I', '2': 'II', '3': 'III', '4': 'IV'}.get(str(r['Class']).strip(), 'III')), RR('City of Covina CA', 'PRR 26-686'), lambda r: s(r['Streetname']))
g = rd(Y + '26RTK-026_Iulian_Albis/26RTK-026 Iulian Albis/HATSATP_RBB_Exiting_InDeveloment.shp'); g = g[g.Designatio == 'Existing']
L('harrisburg_hats_pa', 'Harrisburg area', 'Dauphin County / HATS MPO', g, 'Bike route', RR('Dauphin County PA', 'RTK 26RTK-026'), lambda r: s(r['Name']))
g = rd(Z + 'cityoflakestevenswa__bicycle_Infrastructure/bicycle_Infrastructure.shp'); g = g[g.Constructe == 1]
L('lake_stevens_wa', 'Lake Stevens', 'City of Lake Stevens WA', g, lambda r: {1.0: 'Bike path', 2.0: 'Bike lane', 2.1: 'Buffered bike lane', 3.0: 'Bike route'}.get(r['Class'], 'Bike facility'), RR('City of Lake Stevens WA', ''), lambda r: s(r['Road']))
L('troy_mi', 'Troy', 'City of Troy MI', rd(Z + 'cityoftroymi__TroyBikePaths/TroyBikePaths/TroyBikePaths.shp', crs=2253), lambda r: 'Signed bike route' if s(r['MARKING']) == 'SIGNED' else 'Bike path', RR('City of Troy MI', ''), lambda r: s(r['NAME']))
g = rd(Z + 'cityofwestlafayettein__Trails_SegID/Trails_SegID.shp', crs=2966); g = g[(g.STATUS == 'Open') & g.SURFACE.fillna('').str.contains('asphalt')]
L('west_lafayette_in', 'West Lafayette', 'City of West Lafayette IN', g, 'Paved trail', RR('City of West Lafayette IN', ''), lambda r: s(r['SEGNAME']))
fl = []
for f, lab, nf in [('bike_route_22/bike_route.shp', 'Bike route', 'road_name'), ('bike_lane_05_22/bike_lane.shp', 'Bike lane', 'road_name'),
                   ('protected_bike_lanes_22/protected_bike_lanes.shp', 'Protected bike lane', 'road_name'), ('multiuse_path_2022/multiuse_path.shp', 'Shared-use path', 'park_name'),
                   ('woodward_corridor_route_22/woodward_corridor_route.shp', 'Bike route', 'road_name')]:
    fl.append(rd(Z + 'city_of_ferndale_mi__' + f).assign(_lab=lab, _n=lambda d, nf=nf: d[nf]))
L('ferndale_mi', 'Ferndale', 'City of Ferndale MI', pd.concat(fl), lambda r: r['_lab'], RR('City of Ferndale MI', ''), lambda r: s(r['_n']))
L('canton_twp_mi', 'Canton', 'Canton Township MI', rd(Z + 'cantontownshipmi__Trails_2026_Canton/Trails_2026_Canton.shp').query("TYPE=='Existing'"), 'Pathway', RR('Canton Township MI', ''), lambda r: s(r['NAME']))
g = rd(Z + 'cityofelginil__ElginBikeData/BikeRoutesElginArea.shp'); g = g[g.STATUS == 'Existing']
L('elgin_il', 'Elgin', 'City of Elgin IL', g, lambda r: {'Path': 'Shared-use path', 'Bike Lane': 'Bike lane'}.get(r['FACTYPE'], 'Bike route'), RR('City of Elgin IL', ''), lambda r: s(r['FACNAME']) or s(r['STNAME']))
g = rd(Z + 'rockfordil__FOIA_26-6303/FOIA 26-6303/Rockford_BikePath.shp', crs=3436)
L('rockford_il', 'Rockford', 'City of Rockford IL', g, lambda r: {'Multi-Use Path': 'Shared-use path', 'CPBL': 'Protected bike lane', 'Bike Lane': 'Bike lane', 'Shared': 'Shared lane'}.get(r['Type'], 'Bike route'),
  RR('City of Rockford IL', 'FOIA 26-6303'), lambda r: s(r['PathName']) if s(r['PathName']) not in (None, 'Unknown') else s(r['StreetName']))
g = rd(H + 'dl_nr2/bartlettil/Bike Path Collection.shp'); g = g[g.TYPE == 'Existing']
L('bartlett_il', 'Bartlett', 'Village of Bartlett IL', g, 'Bike path', RR('Village of Bartlett IL', ''), lambda r: s(r['Along']))
g = rd(H + 'dl_nr2/townofwindsorca/WindsorCA_Existing_Bike_Facilities.shp'); g = g[g.Imp_Stat == 'EXISTING']
L('windsor_ca', 'Windsor', 'Town of Windsor CA', g, lambda r: cls(r['CLASS']), RR('Town of Windsor CA', ''), lambda r: s(r['PATH_LABEL']))
L('imperial_beach_ca', 'Imperial Beach', 'City of Imperial Beach CA', rd(H + 'dl_nr2/cityofimperialbeachca/ib_bikeways.gpkg'), lambda r: s(r['bw_cls_nm']) or 'Bikeway', RR('City of Imperial Beach CA', ''), lambda r: s(r['sec_name']))

for k, v in sorted(stats.items()): print(f'{k:45s} {v}')
