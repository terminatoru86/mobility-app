"""FOIA inbox 2 Dec 2026: rack / repair / motorcycle points into data/user_official.json.
    python3 -I tool/user_files_dec02.py <download dir>
"""
import sys, os, json, re, time, hashlib, collections, csv, urllib.request, urllib.parse, warnings
warnings.filterwarnings('ignore')
import geopandas as gpd, openpyxl
D = sys.argv[1]; REPO = '/home/claude/mob2'
sys.path.insert(0, '/home/claude'); import add_pts


def hid(*a): return 'usr/' + hashlib.sha1('|'.join(map(str, a)).encode()).hexdigest()[:10]


def P(key, lat, lon, amen, src, **tags):
    t = {'amenity': amen, **{k: v for k, v in tags.items() if v not in (None, '', 'nan')},
         'source': f'City data: {src} (public records reply, Dec 2026)'}
    return [hid(key, round(lat, 6), round(lon, 6), amen), round(lat, 6), round(lon, 6), t]


GCF = '/home/claude/mail2/geocache.json'
GC = json.load(open(GCF)) if os.path.exists(GCF) else {}


def geo(q):
    if q not in GC:
        u = 'https://photon.komoot.io/api/?' + urllib.parse.urlencode({'q': q, 'limit': 1})
        try:
            f = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'MOBIlity-data/1.0'}), timeout=20))['features']
        except Exception as e:
            print('geocoder error', q, e); return None
        GC[q] = [f[0]['geometry']['coordinates'][1], f[0]['geometry']['coordinates'][0], (f[0]['properties'].get('name') or '') + ' ' + (f[0]['properties'].get('city') or '')] if f else None
        time.sleep(1.0); json.dump(GC, open(GCF, 'w'), indent=0)
    return GC[q]


def rd(p, layer=None):
    g = gpd.read_file(os.path.join(D, p), layer=layer) if layer else gpd.read_file(os.path.join(D, p))
    return g.to_crs(4326)


pts = []
CH = 'x_Bicycle, Scooter and Motorcycle Parking Data - Nov 2026/Bicycle, Scooter and Motorcycle Parking Data - Nov 2026/'
# Chandler AZ (shapefile has no .prj: Arizona Central State Plane, feet)
g = gpd.read_file(os.path.join(D, CH + 'Bike Parking Downtown Chandler - shapefile/Bike Parking.shp')).set_crs(2223, allow_override=True).to_crs(4326)
for i, r in g.iterrows():
    pts.append(P('chandler', r.geometry.y, r.geometry.x, 'bicycle_parking', 'Chandler AZ', capacity=str(int(r.NumofBikes)) if r.NumofBikes else None,
                 bicycle_parking={'Loop': 'wave', 'Rack': 'stands', 'Lid': 'lockers'}.get(r.Type), operator='City of Chandler'))
for row in list(openpyxl.load_workbook(os.path.join(D, CH + 'Bike Repair Stations.xlsx'), data_only=True).worksheets[0].iter_rows(values_only=True))[1:]:
    if row[1]:
        pts.append(P('chandler-rep', row[1], row[2], 'bicycle_repair_station', 'Chandler AZ', name=f'Bike repair station - {row[0]}', operator='City of Chandler'))
last = ''
for row in list(openpyxl.load_workbook(os.path.join(D, CH + 'Additional Bike Lids Locations.xlsx'), data_only=True).worksheets[0].iter_rows(values_only=True))[1:]:
    vals = [c for c in row if c is not None]
    if len(vals) == 3: last, la, lo = vals
    elif len(vals) == 2: la, lo = vals
    else: continue
    pts.append(P('chandler-lid', la, lo, 'bicycle_parking', 'Chandler AZ', bicycle_parking='lockers', name=f'Bike lid at bus stop - {last}', operator='City of Chandler'))
for r in csv.DictReader(open(os.path.join(D, CH + 'Shared Mobility Downtown Corrals - Coordinates.csv'), encoding='utf-8-sig')):
    pts.append(P('chandler-corral', float(r['Lat']), float(r['Long']), 'small_electric_vehicle_parking', 'Chandler AZ', name=f"Scooter corral - {r['Name']}", operator='City of Chandler'))
# Moline IL
for p, amen in [('x_BikePathFOIA/BikePathFOIA/Bike_Racks_Downtown_And_Parks.shp', 'bicycle_parking'), ('x_BikePathFOIA/BikePathFOIA/Bike_Fix_It_Station.shp', 'bicycle_repair_station')]:
    for i, r in rd(p).iterrows():
        pts.append(P('moline', r.geometry.y, r.geometry.x, amen, 'Moline IL', operator='City of Moline'))
# Birmingham MI
for i, r in rd('x_Default.gdb/Default.gdb', 'Bike_Racks_Merged').iterrows():
    nm = (r.Business_N or '').strip()
    pts.append(P('bham', r.geometry.y, r.geometry.x, 'bicycle_parking', 'Birmingham MI', name=nm if nm and nm not in ('South', 'Multiple businesses') else None, operator='City of Birmingham'))
for i, r in rd('x_Default.gdb/Default.gdb', 'Bike_Repair_Stations').iterrows():
    pts.append(P('bham-rep', r.geometry.y, r.geometry.x, 'bicycle_repair_station', 'Birmingham MI', operator='City of Birmingham'))
# Grimes IA
for i, r in rd('x_Grimes_GIS_FOIA11302026/BikeRack_Grimes.shp').iterrows():
    pts.append(P('grimes', r.geometry.y, r.geometry.x, 'bicycle_parking', 'Grimes IA', name=f'{r.Park_Name} bike rack', operator='City of Grimes'))
# South Jordan UT
for i, r in rd('x_SJC_Data_1Dec2026/SJC_BikeRacks.shp').iterrows():
    pts.append(P('sjc', r.geometry.y, r.geometry.x, 'bicycle_parking', 'South Jordan UT', name=f'{r.Location} bike rack' if r.Location else None, operator='South Jordan City'))
for i, r in rd('x_SJC_Data_1Dec2026/SJC_BikeRacks_Other.shp').iterrows():
    pts.append(P('sjc2', r.geometry.y, r.geometry.x, 'bicycle_parking', 'South Jordan UT', name=r.Descriptio, **{'addr:full': f'{r.Address}, South Jordan, UT'}))
# Portland ME designated motorcycle / moped on-street parking (segment midpoints)
for i, r in rd('x_Public_Records_Request_11_24_2026/Public Records Request/Portland_GIS_Motorcycle_Moped_Designated_Onstreet_Parking_11_24_2026.shp').iterrows():
    m = r.geometry.interpolate(0.5, normalized=True)
    pts.append(P('pwm-moto', m.y, m.x, 'motorcycle_parking', 'Portland ME', name=f'Motorcycle / moped parking - {str(r.LABEL_NAME).title()}', operator='City of Portland'))
# Bainbridge Island WA
for row in list(openpyxl.load_workbook(os.path.join(D, 'Bike Rack Locations.xlsx'), data_only=True).worksheets[0].iter_rows(values_only=True))[1:]:
    if row[1]:
        la, lo = map(float, str(row[1]).split(','))
        pts.append(P('bainbridge', la, lo, 'bicycle_parking', 'Bainbridge Island WA', operator='City of Bainbridge Island'))
# Erie CO: location names -> one pin per site with the total capacity
cap = collections.defaultdict(int); cnt = collections.Counter()
for row in list(openpyxl.load_workbook(os.path.join(D, 'Bike Racks.xlsx'), data_only=True).worksheets[0].iter_rows(values_only=True))[1:]:
    if row[3]:
        cnt[row[3]] += 1; cap[row[3]] += int(row[1] or 0)
for loc in cnt:
    g1 = geo(f'{loc}, Erie, Colorado')
    if not g1 or abs(g1[0] - 40.04) > 0.15 or abs(g1[1] + 105.05) > 0.2:
        print('Erie no geocode:', loc); continue
    pts.append(P('erie', g1[0], g1[1], 'bicycle_parking', 'Erie CO', name=f'{loc} bike rack' + ('s' if cnt[loc] > 1 else ''), capacity=str(cap[loc]) if cap[loc] else None, operator='Town of Erie'))
# Maitland FL: bike racks by site, coordinates from the building sheet of the same workbook
wb = openpyxl.load_workbook(os.path.join(D, 'WR Asset_Data_Collection_CityofMaitland_11.20.26 - Bike Racks.xlsx'), data_only=True, read_only=True)


def dms(s):
    m = re.findall(r'[\d.]+', str(s))
    return (float(m[0]) + float(m[1]) / 60 + float(m[2]) / 3600) * (-1 if 'W' in str(s) else 1) if len(m) >= 3 else None


bl = {}
for row in list(wb['Bldg Info Sheet'].iter_rows(values_only=True))[1:]:
    if row[1] and row[6]:
        bl[str(row[1]).strip().lower()] = (dms(row[6]), dms(row[7]))
mc = collections.Counter()
for row in list(wb['Client Form_View'].iter_rows(values_only=True))[1:]:
    if row and any(str(c).strip() == 'Bike Rack' for c in row if c):
        mc[str(row[3]).strip()] += 1
for b, n in mc.items():
    c = bl.get(b.lower()) or next((v for k, v in bl.items() if k.startswith(b.lower()[:14])), None)
    if not c or not c[0]:
        g1 = geo(f'{b}, Maitland, Florida'); c = (g1[0], g1[1]) if g1 else None
    if not c:
        print('Maitland no coords:', b); continue
    pts.append(P('maitland', c[0], c[1], 'bicycle_parking', 'Maitland FL', name=f'{b} bike rack' + ('s' if n > 1 else ''), operator='City of Maitland'))
# single places named in the replies
for key, q, amen, src, nm, extra in [
        ('alameda', 'Seaplane Lagoon Ferry Terminal, Alameda, CA', 'motorcycle_parking', 'Alameda CA', 'Seaplane Lagoon Ferry Terminal motorcycle parking', {'capacity': '7'}),
        ('alameda', 'Alameda City Hall, Alameda, CA', 'motorcycle_parking', 'Alameda CA', 'Civic Center lot motorcycle parking', {'capacity': '3'}),
        ('ela', '3801 Surryse Road, Lake Zurich, IL', 'bicycle_parking', 'Ela Township IL', 'Ela Township bike racks', {}),
        ('hsb', 'Martin Park, Horseshoe Bay, TX', 'bicycle_parking', 'Horseshoe Bay TX', 'Martin Park bike rack', {}),
        ('barre', 'School Street, Barre, Massachusetts', 'bicycle_parking', 'Barre MA', 'Playground bike rack (School Street South)', {}),
        ('pelham', 'Pelham Library, Pelham, Massachusetts', 'bicycle_parking', 'Pelham MA', 'Pelham Library bike rack', {})]:
    g1 = geo(q)
    if not g1:
        print('no geocode', q); continue
    pts.append(P(key, g1[0], g1[1], amen, src, name=nm, **extra))
# drop older copies from the same sources, then dedupe against the map
SRC = {p[3]['source'] for p in pts}
uo = json.load(open(REPO + '/data/user_official.json')); uo = [r for r in uo if r[3].get('source') not in SRC]
json.dump(uo, open(REPO + '/data/user_official.json', 'w'), separators=(',', ':'))
per = collections.Counter((p[3]['source'].split(':')[1].split('(')[0].strip(), p[3]['amenity']) for p in pts)
k, dup = add_pts.add(pts, maxd=12)
print('points', len(pts), 'added', k, 'already on map', dup)
for (c, a), n in sorted(per.items()): print(f'  {c:22} {a:32} {n}')
