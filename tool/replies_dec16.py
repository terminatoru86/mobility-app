"""Records replies read/downloaded 11-16 Dec 2026 (mail dump + NextRequest document links + attachments).
Lines -> data/trails_user/*.json, points -> data/user_official.json (dedup vs OSM tiles + earlier user points).
Only existing facilities; proposed/planned/future and walking-only trails, hiking, sidewalks are skipped.
    python3 -I tool/replies_dec16.py
"""
import sys, json, math, hashlib, collections, re, traceback
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool'); sys.path.insert(0, '/home/claude/geomap/tool')
import add_pts, gref, geopandas as gpd, pyogrio, pandas as pd
pyogrio.set_gdal_config_options({'SHAPE_RESTORE_SHX': 'YES'})
D = '/home/claude/d16/'; OUT = '/home/claude/mob2/data/trails_user/'
def km(ln): return sum(math.hypot((b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1])), (b[1] - a[1]) * 110.54) for a, b in zip(ln, ln[1:]))
def parts(g):
    if g.geom_type == 'LineString': return [list(g.coords)]
    if g.geom_type == 'MultiLineString': return [list(p.coords) for p in g.geoms]
    if g.geom_type == 'GeometryCollection': return [c for p in g.geoms for c in parts(p)]
    return []
STAT = []
def dump(fn, key, rows, src, kind='bicycle'):
    grp = collections.defaultdict(list)
    for nm, lab, g in rows:
        if g is not None and not g.is_empty: grp[(str(nm), lab)] += parts(g)
    out = []
    for (n, l), ls in sorted(grp.items()):
        ls = [[c[:2] for c in x] for x in ls]
        out.append({'id': 'a/' + hashlib.sha1(f'{key}|{n}|{l}'.encode()).hexdigest()[:12], 'name': n, 'ref': None, 'kind': kind, 'network': None, 'operator': None,
                    'km': round(sum(km(x) for x in ls), 2), 'tags': {'bike_facility': l}, 'source': src, 'url': None,
                    'lines': [[v for c in x for v in (round(c[1], 5), round(c[0], 5))] for x in ls if len(x) > 1]})
    json.dump(out, open(OUT + fn, 'w'), separators=(',', ':')); STAT.append((fn, len(out), round(sum(x['km'] for x in out), 1))); print(STAT[-1])
pts, bad = [], []
def P(key, name, la, lo, tags):
    if not (17 < la < 72 and -180 < lo < -60): bad.append((key, name, la, lo)); return
    pts.append([add_pts.hid(key, name, round(la, 6), round(lo, 6)), round(la, 6), round(lo, 6), tags])
CEN = {}
def geo(q, city, key, tags, maxkm=8):
    if city not in CEN:
        c = gref.geocode(city); CEN[city] = (c[1], c[0]) if c else None
    c0 = CEN[city]; g = gref.geocode(f'{q}, {city}')
    if not c0 or not g or g[2] < 85 or math.hypot((g[0] - c0[1]) * 84, (g[1] - c0[0]) * 111) > maxkm: bad.append((city, q, g)); return
    P(key, q, g[1], g[0], dict(tags, name=tags.get('name') or q))
def rack(src, n=None, **k): return dict({'amenity': 'bicycle_parking', 'name': n or 'Bike rack', 'source': src}, **k)
def rep(src, n=None, **k): return dict({'amenity': 'bicycle_repair_station', 'name': n or 'Bike repair station', 'source': src}, **k)
def ptsof(df, key, tagf, namef=lambda r, i: str(i)):
    df = df.to_crs(4326)
    for i, (_, r) in enumerate(df.iterrows()):
        g = r.geometry
        if g is None or g.is_empty: continue
        if g.geom_type != 'Point': g = g.centroid if g.geom_type != 'MultiPoint' else g.geoms[0]
        P(key, namef(r, i), g.y, g.x, tagf(r))
def run(f):
    try: f()
    except Exception: print('FAILED', f.__name__); traceback.print_exc()

def college_park():
    S = 'City of College Park MD records reply (GIS), Dec 2026'; p = D + 'archive (7)/'
    n = gpd.read_file(p + 'ExistingBicycleNetwork_x/ExistingBicycleNetwork.shp').to_crs(4326)
    lab = {'Trail': 'Shared-use path / trail', 'Shared Roadway': 'Shared roadway (sharrows)', 'Bike Lane': 'Bike lane', 'Buffered Bike Lane': 'Buffered bike lane',
           'Raised Cycle Track': 'Raised cycle track', 'Cycle Track': 'Cycle track (protected)', 'Bicycle Boulevard': 'Bicycle boulevard'}
    dump('college_park_md.json', 'collegepark', [(r.NAME if isinstance(r.NAME, str) and r.NAME else 'College Park bikeway', lab.get(r.CLASSIFICA, 'Bikeway'), r.geometry) for _, r in n.iterrows()], S)
    r = gpd.read_file(p + 'CityofCollegePark_PublicBicycleRacksCorrals_x/CityofCollegePark_PublicBicycleRacksCorrals.shp')
    ptsof(r, 'collegepark', lambda x: rack(S, f"Bike rack - {x.LOCATION}" if isinstance(x.LOCATION, str) else None))
    u = gpd.read_file(p + 'UniversityofMaryland_PublicBicycleRacksCorrals_x/UniversityofMaryland_PublicBicycleRacksCorrals.shp')
    ptsof(u, 'umd', lambda x: rack(S + ' (University of Maryland racks)', 'Bike rack - UMD' + (f' {x.rackname}' if isinstance(x.rackname, str) else ''), **({'covered': 'yes'} if str(x.covered).lower() in ('yes', 'y', '1') else {})))
def covina():
    S = 'City of Covina CA records reply (GeoJSON), Dec 2026'; p = D + 'archive (8)/Covina Bike Data_x/Covina Bike Data/'
    l = gpd.read_file(p + 'Bike_Lanes.geojson')
    dump('covina_ca.json', 'covina', [(str(r.Street), 'Bike lane (Class II)' if str(r.Class) == '2' else 'Bike route (Class III)', r.geometry) for _, r in l.iterrows()], S)
    ptsof(gpd.read_file(p + 'Bike_Racks.geojson'), 'covina', lambda x: rack(S, f'Bike rack - {x.Location}' if isinstance(x.Location, str) else None))
    ptsof(gpd.read_file(p + 'Bike_Storage.geojson'), 'covina', lambda x: rack(S, 'Secure bike storage' + (f' - {x.Location}' if isinstance(x.Location, str) else ''), bicycle_parking='lockers'), lambda r, i: 'storage' + str(i))
def pike_lake():
    t = gpd.read_file(D + 'archive (9)/WisconsinDNR_KMSF_PikeLake_BikeTrail_WTM_x/WisconsinDNR_KMSF_PikeLake_BikeTrail_WTM.shp').to_crs(4326)
    dump('pike_lake_kmsf_wi.json', 'pikelake', [(r.PRIMARY_NM or 'Pike Lake bike trail', 'Bike trail (state forest)', r.geometry) for _, r in t.iterrows()],
         'City of Hartford WI records reply (WI DNR Kettle Moraine SF - Pike Lake bike trail), Dec 2026', kind='mtb')
def avon():
    S = 'Town of Avon CO records reply (GIS), Dec 2026'; p = D + 'archive (11)/'
    a = gpd.read_file(p + 'AsphaltTrails_x/AsphaltTrails.shp').to_crs(4326); b = gpd.read_file(p + 'BikePaths_x/BikePaths.shp').to_crs(4326)
    dump('avon_co.json', 'avon', [('Avon paved trail', 'Shared-use path', g) for g in a.geometry] + [('Avon bike lane', 'Bike lane', g) for g in b.geometry], S)
def greenville_il():
    g = gpd.read_file(D + 'GREENVILLE BIKE FACILITIES.gdb/GREENVILLE BIKE FACILITIES.gdb').to_crs(4326)
    lab = {'Shared Lane Markings': 'Shared lane markings', 'Bike Lane': 'Bike lane', 'Other Types of Bicycle Facility': 'Bikeway'}
    dump('greenville_il.json', 'greenvilleil', [(r.NAME or r.STREET or 'Greenville bikeway', lab.get(r.FACILITY_TYPE, 'Bikeway'), r.geometry) for _, r in g.iterrows()], 'City of Greenville IL records reply (GIS), Dec 2026')
def grundy():
    g = gpd.read_file(D + 'Grundy_Trails/Grundy_Trails.shp').to_crs(4326)
    dump('grundy_county_ia.json', 'grundy', [(r.Name or 'Grundy County trail', 'Trail', r.geometry) for _, r in g.iterrows()], 'Grundy County IA records reply (trails shapefile), Dec 2026')
def norwalk():
    g = gpd.read_file(D + 'Norwalk_Future_Land_Use_Trails/Norwalk_Future_Land_Use_Trails.shp').to_crs(4326)
    dump('norwalk_ia.json', 'norwalk', [('Norwalk trail', 'Shared-use path / trail', r.geometry) for _, r in g[g.STATUS == 'Existing'].iterrows()], 'City of Norwalk IA records reply (trails, Existing only), Dec 2026')
def brookings():
    S = 'City of Brookings SD records reply (Parks shapefiles), Dec 2026'; p = D + 'ParksShapefiles/ParksShapefiles/'
    t = gpd.read_file(p + 'CurrentTrails.shp').set_crs(4457, allow_override=True).to_crs(4326); t = t[t.Type != 'Walking Trail']
    lab = lambda x: {'Bike Lane': 'Bike lane', 'Sharrow': 'Shared lane markings', 'Mixed Use Pathway': 'Shared-use path', 'Bike Trails': 'Bike trail'}.get(x, 'Mountain bike trail')
    kind = lambda x: 'mtb' if x in ('Indian Hills Trail', 'Prairie Hills Trails', 'Single Track') else 'bicycle'
    rows = [(r.Type if r.Type in ('Indian Hills Trail', 'Prairie Hills Trails') else 'Brookings bikeway', lab(r.Type), r.geometry) for _, r in t.iterrows()]
    dump('brookings_sd.json', 'brookings', [x for x, (_, r) in zip(rows, t.iterrows()) if kind(r.Type) == 'bicycle'], S)
    dump('brookings_sd_mtb.json', 'brookingsmtb', [x for x, (_, r) in zip(rows, t.iterrows()) if kind(r.Type) == 'mtb'], S, kind='mtb')
    ptsof(gpd.read_file(p + 'BikeFixItStations.shp').set_crs(4457, allow_override=True), 'brookings', lambda x: rep(S, 'Bike fix-it station'), lambda r, i: 'fix' + str(i))
    ptsof(gpd.read_file(p + 'MotorcycleParking.shp').set_crs(4457, allow_override=True), 'brookings',
          lambda x: {'amenity': 'motorcycle_parking', 'name': 'Motorcycle parking', 'source': S, **({'note': str(x.Restrictio)} if isinstance(x.Restrictio, str) and x.Restrictio.strip() else {})}, lambda r, i: 'moto' + str(i))
def webster_groves():
    S = 'City of Webster Groves MO records reply (parks amenities), Dec 2026'
    w = pd.read_csv(D + 'Parks_WFL1_for_bikes/Parks_WFL1_for_bikes.csv'); w = w[w.Type.isin(['Bike Rack', 'Bike Fix-It Station'])].drop_duplicates(['Type', 'x', 'y'])
    for _, r in w.iterrows():
        P('webstergroves', f'{r.Type}{r.x}{r.y}', r.y, r.x, rep(S, 'Bike fix-it station') if 'Fix' in r.Type else rack(S, f'Bike rack - {r.Park} Park' if isinstance(r.Park, str) else None))
def groveland():
    g = gpd.read_file(D + 'grov22.geojson')
    g = g[(g.STATUS == 'Open') & ((g.MOUNTAIN_BIKING == 'Yes') | (g.BIKE_TRAIL == 'Yes') | (g.MULTIUSE_TRAIL == 'Yes') | (g.RAIL_TRAIL == 'Yes'))]
    dump('groveland_ma.json', 'groveland', [(r.LOCAL_TRAIL_NAME or r.PathName or 'Groveland trail', 'Mountain bike trail' if r.MOUNTAIN_BIKING == 'Yes' else 'Shared-use path', r.geometry) for _, r in g.iterrows()],
         'Town of Groveland MA records reply (MVPC regional trails layer), Dec 2026', kind='mtb')
def acton():
    t = gpd.read_file(D + 'nr_actonma/Acton_Trails_20261211-1_x/Acton_Trails_20261211.shp').to_crs(4326)
    t = t[t.highway == 'cycleway']
    dump('acton_ma.json', 'acton', [(r.Name if isinstance(r.Name, str) and r.Name else 'Acton bike path', 'Shared-use path / rail trail', r.geometry) for _, r in t.iterrows()], 'Town of Acton MA records reply (trails GIS, cycleways only), Dec 2026')
def arroyo_grande():
    k = gpd.read_file(D + 'nr_arroyogrande/Bike_Routes_x/doc.kml')
    lab = {'1': 'Bike path (Class I)', '2': 'Bike lane (Class II)', '3': 'Bike route (Class III)', 'BLVD': 'Bicycle boulevard'}
    dump('arroyo_grande_ca.json', 'arroyogrande', [('Arroyo Grande bikeway', lab.get(str(r.Name), 'Bikeway'), r.geometry) for _, r in k.iterrows()], 'City of Arroyo Grande CA records reply (KML bike routes), Dec 2026')
def park_city():
    S = 'Park City UT records reply (GIS), Dec 2026'; p = D + 'nr_city-of-park-city-ut/'
    b = gpd.read_file(p + 'Park_City_Bikeways.shp').to_crs(4326)
    lab = {'PP': 'Paved shared-use path', '3A': 'Shared roadway (signed route)', '2B': 'Bike lane', '3B': 'Shared roadway'}
    dump('park_city_ut.json', 'parkcity', [('Park City bikeway', lab.get(r.bike_l, 'Bikeway'), r.geometry) for _, r in b.iterrows()], S)
    ptsof(gpd.read_file(p + 'Park_City_Bike_Parking.shp'), 'parkcity', lambda x: rack(S, f'Bike parking - {x.establishm}' if isinstance(x.establishm, str) else None, **({'capacity': str(int(x.parking_sp))} if pd.notna(x.parking_sp) and str(x.parking_sp).replace('.', '').isdigit() else {})))
def escondido():
    S = 'City of Escondido CA records reply (GIS), Dec 2026'; p = D + 'nr_cityofescondidoca/'
    b = gpd.read_file(p + 'BikePaths_x/BikePaths.shp').to_crs(4326); b = b[b.BIKECLASS.str.startswith(('Existing', 'Unpaved'))]
    lab = lambda c: 'Bike path (Class I)' if 'Class I M' in c else 'Bike lane (Class II)' if 'II' in c and 'III' not in c else 'Bike route (Class III)' if 'III' in c else 'Cycle track (Class IV)' if 'IV' in c else 'Unpaved multi-use trail'
    dump('escondido_ca.json', 'escondido', [('Escondido bikeway', lab(r.BIKECLASS), r.geometry) for _, r in b.iterrows()], S)
    ptsof(gpd.read_file(p + 'BikeRacks_x/BikeRacks.shp'), 'escondido', lambda x: rack(S, f'Bike rack - {x.ASSET_NAME}' if isinstance(x.ASSET_NAME, str) else None))
def lake_stevens():
    b = gpd.read_file(D + 'nr_cityoflakestevenswa/bicycle_Infrastructure_x/bicycle_Infrastructure.shp').to_crs(4326); b = b[b.Constructe == 1]
    dump('lake_stevens_wa.json', 'lakestevens', [(r.Road if isinstance(r.Road, str) and r.Road else 'Lake Stevens bikeway', 'Bike facility (existing)', r.geometry) for _, r in b.iterrows()], 'City of Lake Stevens WA records reply (bicycle infrastructure, constructed), Dec 2026')
def melrose():
    S = 'City of Melrose MA records reply (bike lanes GIS + rack list), Dec 2026'
    b = gpd.read_file(D + 'nr_cityofmelrosema/BikeLane_x/BikeLane.shp').to_crs(4326)
    dump('melrose_ma.json', 'melrose', [('Melrose bikeway', 'Shared lane markings' if r.Name == 'S' else 'Bike lane', r.geometry) for _, r in b.iterrows() if r.Name in ('S', 'L')], S)
    for n in ['Lincoln School', 'Melrose Public Library', 'Melrose Common', 'Melrose Veterans Memorial Middle School', 'Roosevelt Elementary School', 'Horace Mann Elementary School',
              'Winthrop Elementary School', 'Wyoming Hill Station', 'Melrose Highlands Station', 'Melrose City Hall', 'Hoover Elementary School', 'Beebe School', 'Bowden Park', 'Melrose YMCA', 'Franklin Field']:
        geo(n, 'Melrose, MA', 'melrose', rack(S, f'Bike rack - {n}'), 4)
def newport():
    S = 'City of Newport RI records reply (GIS), Dec 2026'; p = D + 'nr_cityofnewport/Archive_x/'
    r = gpd.read_file(p + 'CON_Bike_Routes/CityOfNewport_Bike_Routes.shp').to_crs(4326)
    s = gpd.read_file(p + 'CON_Bike_Sharrow_Line/CityOfNewport_Bike_Sharrow_Line.shp').to_crs(4326)
    dump('newport_ri.json', 'newportri', [(x.NAME if isinstance(x.NAME, str) else 'Newport bike route', 'Bike route (signed)', x.geometry) for _, x in r.iterrows()] + [('Newport sharrows', 'Shared lane markings', g) for g in s.geometry], S)
    ptsof(gpd.read_file(p + 'CON_Bike_Racks/CityOfNewport_Bike_Racks.shp'), 'newportri', lambda x: rack(S, f'Bike rack - {x.Park}' if isinstance(x.Park, str) and x.Park else None, **({'capacity': str(int(x.No_Bikes))} if pd.notna(x.No_Bikes) and str(x.No_Bikes).replace('.0', '').isdigit() and int(x.No_Bikes) > 0 else {})), lambda r, i: 'con' + str(i))
    ptsof(gpd.read_file(p + 'BikeNewport_Bike_Racks/BikeNewport_Bike_Racks.shp'), 'newportri', lambda x: rack(S, 'Bike rack' + (f' - {x.Name}' if isinstance(x.Name, str) and x.Name else '')), lambda r, i: 'bn' + str(i))
    ptsof(gpd.read_file(p + 'BikeNewport_Fix_It_Air_Pump/BikeNewport_Fix_It_Stations_Air_Pumps.shp'), 'newportri', lambda x: rep(S, 'Bike fix-it station & air pump', compressed_air='yes'), lambda r, i: 'fix' + str(i))
def san_rafael():
    S = 'City of San Rafael CA records reply (existing bike facilities + CBPP bike parking), Dec 2026'; p = D + 'nr_cityofsanrafael/'
    b = gpd.read_file(p + 'Existing bike facilities.shp').to_crs(4326)
    lab = {'I': 'Bike path (Class I)', 'II': 'Bike lane (Class II)', 'III': 'Bike route (Class III)', 'IV': 'Separated bikeway (Class IV)'}
    dump('san_rafael_ca.json', 'sanrafael', [(r.STREET_NAM if isinstance(r.STREET_NAM, str) and r.STREET_NAM else 'San Rafael bikeway', lab.get(r.CLASS, 'Bikeway'), r.geometry) for _, r in b.iterrows()], S)
    k = open(p + 'CBPP Update Bike Parking Data.kml', encoding='utf-8', errors='replace').read()
    for fold in re.split(r'<Folder>', k)[1:]:
        fn = re.search(r'<name>(.*?)</name>', fold, re.S).group(1).strip()
        if 'Bikeshare' in fn: continue
        for pm in re.findall(r'<Placemark>(.*?)</Placemark>', fold, re.S):
            nm = re.sub(r'<!\[CDATA\[|\]\]>', '', re.search(r'<name>(.*?)</name>', pm, re.S).group(1)).strip()
            c = re.search(r'<coordinates>\s*([-\d.]+),([-\d.]+)', pm)
            if not c: continue
            t = rack(S, f'Bike {"lockers" if "Locker" in fn else "rack"} - {nm}', **({'bicycle_parking': 'lockers'} if 'Locker' in fn else {}), **({'access': 'customers'} if 'Private' in fn else {}))
            P('sanrafael', fn + nm, float(c.group(2)), float(c.group(1)), t)
def taylorsville():
    S = 'City of Taylorsville UT records reply (bike repair & racks), Dec 2026'
    ptsof(gpd.read_file(D + 'nr_cityoftaylorsvilleut/BikeRepairAndRacks_x/BikeRepairAndRacks.shp'), 'taylorsville', lambda x: rep(S) if 'Repair' in str(x.BikeFeatur) else rack(S))
def watsonville():
    S = 'City of Watsonville CA records reply (bike facilities gdb), Dec 2026'
    g = D + 'nr_cityofwatsonvilleca/WatsonvilleBikeFacilities_x/WatsonvilleBikeFacilities/WatsonvilleBikeFacilities.gdb'
    l = gpd.read_file(g, layer='Bike_Lanes').to_crs(4326); l = l[l.STATUS == 'Completed']
    lab = {'Class I': 'Bike path (Class I)', 'Class II': 'Bike lane (Class II)', 'Class III': 'Bike route (Class III)'}
    dump('watsonville_ca.json', 'watsonville', [('Watsonville bikeway', lab.get(r.CLASS, 'Bikeway'), r.geometry) for _, r in l.iterrows()], S)
    t = gpd.read_file(g, layer='WatsonvilleTrails').to_crs(4326); t = t[(t.MTBCYCLE == 'Yes') | (t.ROADCYCLE == 'Yes')]
    dump('watsonville_trails_ca.json', 'watsonvilletr', [(r.NAME or 'Watsonville Slough trail', f'Trail ({r.SURFTYPE})' if isinstance(r.SURFTYPE, str) else 'Trail', r.geometry) for _, r in t.iterrows()], S + ' (Slough trails, bikes allowed)', kind='mtb')
    ptsof(gpd.read_file(g, layer='BicycleAmenities'), 'watsonville', lambda x: rep(S) if 'Repair' in str(x.AmenityTyp) else rack(S, f'Bike rack - {x.ParkName}' if isinstance(x.ParkName, str) else None))
    ptsof(gpd.read_file(g, layer='BikeRacks'), 'watsonville', lambda x: rack(S), lambda r, i: 'br' + str(i))
def covington():
    b = gpd.read_file(D + 'nr_covingtonwa/Covington_bikelane_26_246_x/Covington_bikelane_26_246/bikelanes.shp').to_crs(4326)
    lab = lambda x: {'Paved Shoulder': 'Paved shoulder', 'Shared Lane Markings': 'Shared lane markings'}.get(x, 'Bike lane')
    dump('covington_wa.json', 'covingtonwa', [('Covington bike lane', lab(r.bikeln_typ), r.geometry) for _, r in b.iterrows()], 'City of Covington WA records reply #26-246 (bike lanes), Dec 2026')
def eloy():
    b = gpd.read_file(D + 'nr_eloyaz/BikeLanes.shp').to_crs(4326)
    dump('eloy_az.json', 'eloy', [(r.Name or 'Eloy bike lane', 'Bike lane', r.geometry) for _, r in b.iterrows()], 'City of Eloy AZ records reply (bike lanes), Dec 2026')
def sumter_fl():
    S = 'Sumter County FL records reply (FL DEP Greenways & Trails + The Villages multimodal trails), Dec 2026'
    g = gpd.read_file(D + 'nr_sumtercountyfl/Greenways_and_Trails_x/Greenways_and_Trails.shp').to_crs(4326)
    g = g[g.TYPE.isin(['MULTI-USE', 'BIKING']) & (g.SURFACE == 'PAVED')]
    dump('florida_paved_trails.json', 'flgreenways', [(r.NAME if isinstance(r.NAME, str) and r.NAME else 'Florida paved trail', 'Paved multi-use trail' if r.TYPE == 'MULTI-USE' else 'Paved bike trail', r.geometry) for _, r in g.iterrows()], S)
    m = gpd.read_file(D + 'nr_sumtercountyfl/MultiModalTrails_x/MultiModalTrails.shp').to_crs(4326)
    m = m[m.MultiModel.fillna('').str.upper().str.startswith(('RECREATION', 'RECRATION'))]
    dump('the_villages_fl.json', 'villages', [('The Villages recreational trail', 'Recreational multi-modal trail', r.geometry) for _, r in m.iterrows()], S)
def text_lists():
    L = [('Solvang, CA', 'solvang', 'City of Solvang CA records reply (bike rack locations), Dec 2026',
          [(a, 'rack') for a in ['1511 Mission Dr', '1556 Mission Dr', '1630 Mission Dr', '1745 Mission Dr', '1663 Copenhagen Dr', '430 Alisal Rd', '1644 Oak St', '411 Second St']]),
         ('Missoula, MT', 'missoulaco', 'Missoula County MT records reply (racks at county buildings), Dec 2026',
          [(a, 'rack') for a in ['199 W Pine St', '200 W Broadway St', '223 W Alder St', '301 W Alder St', '311 Woody St', '317 Woody St', '2147 Ernest Ave', '10 Fort Missoula Rd',
                                 '3400 Captain Rawn Way', '140 N Russell St', '120 N Russell St', '6700 Butler Creek Rd', '2340 Mullan Rd', '2415 Mullan Rd', '1010 South Ave W']]),
         ('Middletown, RI', 'middletownri', 'Town of Middletown RI records reply (bike rack list), Dec 2026',
          [('Dunlap-Wheeler Park', 'rack'), ('Albro Woods', 'rack'), ('Demery Park', 'rack'), ('Sachuest Beach', 'rack'), ('Third Beach', 'rack'),
           ('Middletown Public Library', 'repair'), ('Gaudet Middle School', 'repair'), ('Sachuest Beach parking lot', 'moto')]),
         ('Rolesville, NC', 'rolesville', 'Town of Rolesville NC records reply, Dec 2026',
          [('Main Street Park, 200 S Main St', 'rack'), ('Carlton Pointe Greenway, 250 Virginia Water Dr', 'rack'), ('Rolesville Town Hall, 502 Southtown Cir', 'rack')]),
         ('Wake Forest, NC', 'rolesville', 'Town of Rolesville NC records reply, Dec 2026', [('Mill Bridge Nature Park, 425 Nature Park Dr', 'rack')]),
         ('Colchester, CT', 'colchester', 'Town of Colchester CT records reply (bike rack list), Dec 2026',
          [(a, 'rack') for a in ['75 Lebanon Ave', '175 Lebanon Ave', '200 Lebanon Ave', '127 Norwich Ave', '71 Linwood Ave', '14 Main St', '44 Main St']]),
         ('Clinton, IA', 'clintoncoia', 'Clinton County IA records reply, Dec 2026', [('241 7th Ave N', 'rack'), ('1900 N 3rd St', 'rack')]),
         ('Ackley, IA', 'ackley', 'City of Ackley IA records reply, Dec 2026', [('1221 Park Ave', 'rack')]),
         ('Lady Lake, FL', 'ladylake', 'Town of Lady Lake FL records reply, Dec 2026', [('Log Cabin Snooky Park, 120 W Lady Lake Blvd', 'rack'), ('Heritage Park, 312 US-441', 'rack')]),
         ('Cromwell, CT', 'cromwell', 'Town of Cromwell CT records reply (bike rack list), Dec 2026',
          [('Pierson Park, West St', 'rack'), ('317 Main St', 'rack'), ('Watrous Park', 'rack'), ('Belden Public Library, 39 West St', 'rack'), ('Woodside Intermediate School, 30 Woodside Rd', 'rack'),
           ('Cromwell Middle School, 6 Mann Memorial Dr', 'rack'), ('Cromwell High School, 34 Evergreen Rd', 'rack')]),
         ('Jackson, MO', 'jacksonmo', 'City of Jackson MO records reply, Dec 2026', [('Jackson Municipal Pool', 'rack'), ('Jackson Civic Center', 'rack')]),
         ('Hudson, WI', 'hudsonwi', 'City of Hudson WI records reply, Dec 2026',
          [('Lakefront Park Beach House', 'rack'), ('Grandview Park', 'rack'), ('Lakefront Park Beach House', 'repair'), ('18 Buckeye St', 'repair')]),
         ('Hatfield, MA', 'hatfieldma', 'Town of Hatfield MA records reply, Dec 2026',
          [(a, 'rack') for a in ['1 School St', '39 Main St', '34 School St', '33 Main St']]),
         ('Northwood, IA', 'northwoodia', 'City of Northwood IA records reply, Dec 2026', [('861 Central Ave', 'rack'), ('740 Central Ave', 'rack')]),
         ('Cave Spring, GA', 'cavespring', 'City of Cave Spring GA records reply, Dec 2026', [('Broad St & Alabama St', 'rack'), ('4 Rome Rd', 'rack')]),
         ('Colmar Manor, MD', 'colmarmanor', 'Town of Colmar Manor MD records reply, Dec 2026', [('3701 Lawrence St', 'rack')]),
         ('Barre, VT', 'barrevt', 'City of Barre VT records reply, Dec 2026', [('Aldrich Public Library, 6 Washington St', 'rack'), ('168 N Main St', 'rack')]),
         ('Weston, MA', 'westonma', 'Town of Weston MA records reply, Dec 2026',
          [(a, 'rack') for a in ['Weston Town Hall', 'Weston Community Center', 'Weston Memorial Pool', 'Cherry Brook Field', 'Burchard Park', 'Gun Club Lane', 'Weston Town Green']]),
         ('Burbank, CA', 'burbank', 'City of Burbank CA records reply, Dec 2026',
          [('Burbank Airport-North Metrolink Station, 3600 N San Fernando Blvd', 'locker'), ('Downtown Burbank Metrolink Station, 201 N Front St', 'room')]),
         ('Indian Wells, CA', 'indianwells', 'City of Indian Wells CA records reply, Dec 2026', [('Indian Wells City Hall, 44950 Eldorado Dr', 'rack'), ('Fairway Park', 'rack')]),
         ('Becker County, MN', 'beckermn', 'Becker County MN records reply, Dec 2026', [('Dunton Locks County Park', 'rack')]),
         ('Big Flats, NY', 'bigflats', 'Town of Big Flats NY records reply, Dec 2026', [('Big Flats Community Park', 'rack')]),
         ('Laguna Woods, CA', 'lagunawoods', 'City of Laguna Woods CA records reply, Dec 2026', [('Laguna Woods City Hall, 24264 El Toro Rd', 'rack')]),
         ]
    for city, key, S, items in L:
        for q, t in items:
            tg = {'rack': rack(S, f'Bike rack - {q}'), 'repair': rep(S, f'Bike repair station - {q}'), 'locker': rack(S, f'Bike lockers - {q}', bicycle_parking='lockers'),
                  'room': rack(S, f'Bike room - {q}', bicycle_parking='building', covered='yes'), 'moto': {'amenity': 'motorcycle_parking', 'name': f'Motorcycle parking - {q}', 'source': S}}[t]
            geo(q, city, key, tg, 10)
for f in [college_park, covina, pike_lake, avon, greenville_il, grundy, norwalk, brookings, webster_groves, groveland, acton, arroyo_grande, park_city, escondido, lake_stevens,
          melrose, newport, san_rafael, taylorsville, watsonville, covington, eloy, sumter_fl, text_lists]:
    run(f)
print('points', len(pts), 'by type', collections.Counter(p[3]['amenity'] for p in pts))
print('added, dup', add_pts.add(pts, 12))
print('BAD', len(bad)); [print(' ', b) for b in bad]
json.dump({'lines': STAT, 'points': len(pts), 'bad': [str(b) for b in bad]}, open('/home/claude/d16/dec16_stats.json', 'w'))
