"""Records replies found in the 9 Dec audit of the 'mobility' folder (data that was received but not yet in the app).
    python3 -I tool/replies_dec09c.py
Points: Saginaw MI racks, Tallahassee FL scooter staging areas, Pepperell MA (racks/repair/pump), Mount Holly NC,
        Powell OH, Eagan MN park racks, Weber County UT repair stand, Hinsdale NH, Nashville MI.
Lines (existing bike facilities only): Fitchburg WI bike routes, Gulf Breeze FL shared-use paths (no 'Future'),
        Lakewood CA bikeways, Nashua River Rail Trail (Pepperell MA).
"""
import sys, json, math, hashlib, collections, re, warnings, time, urllib.request, urllib.parse
import geopandas as gpd, pandas as pd
warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool')
import add_pts
import user_text_dec02_geo as G0

H = '/home/claude/'; W = H + 'gis_w/'; DL = '/mnt/user-data/uploads/Downloads/'
OUT = H + 'mob2/data/trails_user/'
pts, stats, miss = [], collections.Counter(), []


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


def RR(c, n=''): return f'{c} (public records reply{" " + n if n else ""}, Dec 2026)'


def addp(key, lat, lon, tags):
    pts.append([add_pts.hid(key, round(lat, 5), round(lon, 5), tags.get('name')), round(lat, 6), round(lon, 6), tags])


def text(addr, am, nm, src, cap=None, alt=None):
    g = geo(addr) or (geo(alt) if alt else None)
    if not g: miss.append(addr); return
    t = {'amenity': am, 'source': src}
    if nm: t['name'] = nm
    if cap: t['capacity'] = str(cap)
    addp('dec09c', g[0], g[1], t); stats[src.split(' (')[0]] += 1


# Saginaw MI - city bike rack spreadsheet
x = pd.read_excel(W + 'Re__Public_Records_R/CityBikeRacks locations.xlsx', header=None)
for _, r in x.iloc[3:].iterrows():
    a, nm = r.iloc[1], r.iloc[2]
    if not isinstance(a, str) or not a.strip(): continue
    a = re.sub(r'\s*\(.*?\)', '', a).strip()
    text(f'{a}, Saginaw, MI', 'bicycle_parking', nm.strip() if isinstance(nm, str) else None, RR('City of Saginaw MI', 'FOIA'))

# Tallahassee FL - e-scooter staging locations (active ones)
def dms(s):
    m = re.findall(r'(\d+)°\s*(\d+)\'\s*([\d.]+)"?\s*([NSWE])', s)
    if len(m) >= 2:
        v = [(int(a) + int(b) / 60 + float(c) / 3600) * (-1 if h in 'SW' else 1) for a, b, c, h in m[:2]]
        return v[0], v[1]
    m = re.search(r'(\d{2}\.\d{3,})\s*[,/ ]\s*(-\d{2}\.\d{3,})', s)
    if m: return float(m.group(1)), float(m.group(2))
    return None
xs = pd.read_excel(DL + 'Scooter Deployment Loactions Master List-.xlsx', sheet_name=None)
for sh, d in xs.items():
    for _, r in d.iterrows():
        loc = str(r.iloc[0]); use = str(r.get('In Use or  Abandoned:', ''))
        if 'abandon' in use.lower(): continue
        ll = dms(loc)
        if not ll or not (30.2 < ll[0] < 30.7 and -84.6 < ll[1] < -84.0): continue
        nm = re.split(r'\d{2}[°.]', loc)[0].strip(' -,:') or None
        addp('tlh_scooter', ll[0], ll[1], {'amenity': 'small_electric_vehicle_parking', 'source': RR('City of Tallahassee FL', 'PRR 2026-1662'),
                                           'name': (nm[:60] if nm else 'Scooter staging area')})
        stats['City of Tallahassee FL'] += 1

# Pepperell MA - bike infrastructure points
p = gpd.read_file(W + 'pep/pepperell_bike_resources.gdb', layer='bike_infrastructure').to_crs(4326)
AM = {'bike rack': 'bicycle_parking', 'bike repair station': 'bicycle_repair_station', 'air pump': 'compressed_air'}
for _, r in p.iterrows():
    addp('pepperell', r.geometry.y, r.geometry.x, {'amenity': AM.get(str(r['Item']).lower().strip(), 'bicycle_parking'), 'source': RR('Town of Pepperell MA')})
    stats['Town of Pepperell MA'] += 1

# Mount Holly NC - text reply (NextRequest document "Bike Information")
MH = RR('City of Mount Holly NC')
for a, nm in [('104 W Charlotte Ave, Mount Holly, NC 28120', 'Downtown public parking lot'), ('101 S Main St, Mount Holly, NC 28120', 'Downtown artistic bike rack'),
              ('400 Mountain Island Rd, Mount Holly, NC 28120', 'Mountain Island Park'), ('165 Broome St, Mount Holly, NC 28120', 'Tuckaseege Park'),
              ('325 W Glendale Ave, Mount Holly, NC 28120', 'Ransom Hunter Park')]:
    text(a, 'bicycle_parking', nm, MH)
for a, nm in [('104 W Charlotte Ave, Mount Holly, NC 28120', 'Downtown public parking lot'), ('400 Mountain Island Rd, Mount Holly, NC 28120', 'Mountain Island Park'),
              ('165 Broome St, Mount Holly, NC 28120', 'Tuckaseege Park')]:
    text(a, 'bicycle_repair_station', nm, MH)

# Powell OH - bike rack list from Public Service (NextRequest)
PW = RR('City of Powell OH')
for q, nm, cap in [('Adventure Park, Powell, OH', 'Adventure Park (pickleball, basketball, skate park)', 22), ('47 Hall St, Powell, OH 43065', 'Municipal Building', 16),
                   ('Murphy Park, Powell, OH', 'Murphy Park', 8), ('Library Park, Powell, OH', 'Library Park', 8), ('Arbor Ridge Park, Powell, OH', 'Arbor Ridge Park', 8),
                   ('Meadowview Park, Powell, OH', 'Meadowview Park', 8), ('Seldom Seen Park, Powell, OH', 'Seldom Seen Park', 14),
                   ('Olentangy St & Liberty St, Powell, OH', 'Downtown Powell (6 posts)', None)]:
    text(q, 'bicycle_parking', nm, PW, cap)

# Eagan MN - park amenity inventory, row 'Bike Rack'
e = pd.read_excel(H + 'dl_nr2/cityofeaganmn/Amenity Facility Inventory.xlsx', header=None)
hdr = e.iloc[1].tolist(); row = e[e[0].astype(str).str.strip() == 'Bike Rack'].iloc[0].tolist()
for park, n in zip(hdr[1:], row[1:]):
    try: n = int(float(n))
    except Exception: continue
    if n <= 0 or not isinstance(park, str): continue
    nm = park.strip().title().replace(' Pp', ' Park')
    if 'Park' not in nm and 'Trail' not in nm and 'Center' not in nm: nm += ' Park'
    text(f'{nm}, Eagan, MN', 'bicycle_parking', nm, RR('City of Eagan MN'), None)

# Weber County UT - bike tool stand at North Fork Park base camp
text('North Fork Park, Eden, UT', 'bicycle_repair_station', 'North Fork Park base camp', RR('Weber County UT', '#26-2930'))
# Hinsdale NH / Nashville MI text replies (geocode retry)
text('Main Street Market, Hinsdale, NH', 'bicycle_parking', 'Main Street Market', RR('Town of Hinsdale NH'), alt='Main St, Hinsdale, NH 03451')
text('Parady Park, Nashville, MI', 'bicycle_parking', 'Parady Park', RR('Village of Nashville MI'), alt='Reed St, Nashville, MI 49073')

a, dup = add_pts.add(pts, 12)
print('POINTS', len(pts), '-> added', a, 'dup', dup, '| missing', miss)


# ---------------- LINES ----------------
def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))


def L(fname, city, operator, g, label, src, name=None):
    g = g[g.geometry.notna()].to_crs(4326)
    grp = collections.defaultdict(list)
    for _, r in g.iterrows():
        geom = r.geometry
        parts = [geom] if geom.geom_type == 'LineString' else list(getattr(geom, 'geoms', []))
        ls = [[list(c)[:2] for c in q.coords] for q in parts if q.geom_type == 'LineString' and len(q.coords) > 1]
        if not ls: continue
        nm = (name(r) if name else None) or ''
        nm = nm.strip().title() if nm.isupper() else nm.strip()
        grp[(nm, label(r) if callable(label) else label)] += ls
    res = []
    for (nm, lab), ls in sorted(grp.items()):
        res.append({'id': 'a/' + hashlib.sha1(f'{fname}|{nm}|{lab}'.encode()).hexdigest()[:12], 'name': f'{nm} ({lab.lower()})' if nm else f'{city} {lab.lower()}',
                    'ref': None, 'kind': 'bicycle', 'network': None, 'operator': operator, 'km': round(sum(km(l) for l in ls), 2), 'tags': {'bike_facility': lab},
                    'source': src, 'url': None, 'lines': [[v for c in l for v in (round(c[1], 5), round(c[0], 5))] for l in ls]})
    json.dump(res, open(OUT + fname + '.json', 'w'), separators=(',', ':'))
    print(fname, len(res), 'segments', round(sum(r['km'] for r in res), 1), 'km')


s = lambda v: None if v is None or (isinstance(v, float) and math.isnan(v)) else str(v).strip() or None
f = gpd.read_file(W + 'BikeRoutes_zip/BikeRoutes.shp')
L('fitchburg_wi', 'Fitchburg', 'City of Fitchburg WI', f, lambda r: s(r['FacilityTy']) or 'Bike route', RR('City of Fitchburg WI'), lambda r: s(r['FacilityLo']))
gb = gpd.read_file(W + 'SharedUsePath_120820/SharedUsePath_12082026/SharedUsePath.shp')
gb = gb[~gb['Descriptio'].fillna('').str.contains('Future', case=False)]
L('gulf_breeze_fl', 'Gulf Breeze', 'City of Gulf Breeze FL', gb, 'Shared-use path', RR('City of Gulf Breeze FL', 'PRR #26-0345'), lambda r: None)
lw = gpd.read_file(W + 'a8.gdb', layer='Bikeway_Lines')
L('lakewood_ca', 'Lakewood', 'City of Lakewood CA', lw, lambda r: (s(r['BIKEWAY_TYPE']) or 'Bikeway').capitalize(), RR('City of Lakewood CA', 'PRA 26-564'),
  lambda r: ' '.join(v for v in [s(r['FENAME']), s(r['FETYPE'])] if v))
nr = gpd.read_file(W + 'pep/pepperell_bike_resources.gdb', layer='nashua_rail_trail')
L('pepperell_ma', 'Pepperell', 'Town of Pepperell MA', nr, 'Rail trail', RR('Town of Pepperell MA'), lambda r: s(r['Display']))
for k, v in sorted(stats.items()): print(f'{k:40s} {v}')
