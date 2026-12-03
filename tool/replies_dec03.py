"""Data from records replies read on 3 Dec 2026.
    python3 -I tool/replies_dec03.py
Cape Cod (Chatham reply #26-376): Cape Cod public bike rack inventory (503, all 15 towns) + Cape Cod Commission bikeways.
St. Cloud FL (PR-2026-1171): 15 bike racks (shapefile).  Lubbock TX: bike paths KMZ (2023).
Text points: Silver Cliff CO, Pleasant Valley MO, Salisbury CT, Arundel ME, Wales MA, Biscayne Park FL, Littleton NC,
Pratt KS, Leslie MI, Comstock Twp MI, Dannemora NY (Lyon Mountain).
"""
import json, math, hashlib, collections, urllib.request, urllib.parse, zipfile, io, re, sys, os, tempfile
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool')
import add_pts
from user_text_dec02_geo import geo

UA = {'User-Agent': 'curl/8.5.0'}
def q(url): return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90))
def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))
def hid(*a): return add_pts.hid(*a)
DL = '/mnt/user-data/uploads/Downloads/'
pts = []

# 1. Cape Cod bike racks
U = 'https://services1.arcgis.com/Cx6nu3bxRHgwsm05/arcgis/rest/services/Bike_Rack_Inventory_public/FeatureServer/0/query?'
fs = q(U + urllib.parse.urlencode({'where': '1=1', 'outFields': '*', 'outSR': 4326, 'f': 'geojson'}))['features']
for f in fs:
    p, g = f['properties'], f['geometry']
    if not g: continue
    lo, la = g['coordinates'][:2]
    t = {'amenity': 'bicycle_parking', 'source': f"Cape Cod public bike rack inventory 2025 (Town of Chatham records reply #26-376)"}
    if p.get('Location'): t['name'] = p['Location']
    if p.get('NumberSpaces'): t['capacity'] = str(p['NumberSpaces'])
    if p.get('RackType'): t['bicycle_parking'] = p['RackType']
    if p.get('Address'): t['addr'] = f"{p['Address']}, {p['Town']}, MA"
    pts.append([hid('capecod_rack', p['GlobalID']), round(la, 6), round(lo, 6), t])
cc_racks = len(pts)

# 2. St. Cloud FL racks (shapefile zip)
import shapefile  # pyshp
z = zipfile.ZipFile(DL + 'StCloud_BikeRacks.shp.zip'); d = tempfile.mkdtemp()
z.extractall(d)
shp = [os.path.join(r, f) for r, _, fl in os.walk(d) for f in fl if f.endswith('.shp')][0]
prj = open(shp[:-4] + '.prj').read() if os.path.exists(shp[:-4] + '.prj') else ''
sf = shapefile.Reader(shp)
tr = None
if 'GEOGCS' not in prj[:8]:
    from pyproj import Transformer, CRS
    tr = Transformer.from_crs(CRS.from_wkt(prj), 4326, always_xy=True)
for i, s in enumerate(sf.shapeRecords()):
    x, y = s.shape.points[0]
    if tr: x, y = tr.transform(x, y)
    rec = s.record.as_dict()
    nm = next((str(v) for k, v in rec.items() if re.search(r'name|loc|desc|site', k, re.I) and v), None)
    t = {'amenity': 'bicycle_parking', 'source': 'City of St. Cloud FL (records reply PR-2026-1171)'}
    if nm: t['name'] = nm
    pts.append([hid('stcloud_rack', i, round(y, 5), round(x, 5)), round(y, 6), round(x, 6), t])
stc = len(pts) - cc_racks

# 3. text points from replies
T = [('Town Hall, 612 E Main St, Silver Cliff, CO 81252', 'bicycle_parking', 'Silver Cliff Town Hall', 'Town of Silver Cliff CO'),
     ('1011 Butler St, Silver Cliff, CO 81252', 'bicycle_parking', 'Silver Cliff Town Park', 'Town of Silver Cliff CO'),
     ('6500 Royal St, Pleasant Valley, MO 64068', 'bicycle_parking', 'Hanson Park', 'City of Pleasant Valley MO'),
     ('42 Ethan Allen Street, Lakeville, CT 06039', 'bicycle_parking', None, 'Town of Salisbury CT'),
     ('257 Limerick Road, Arundel, ME', 'bicycle_parking', 'Arundel Municipal Building', 'Town of Arundel ME'),
     ('41 Main St, Wales, MA 01081', 'bicycle_parking', 'Wales Elementary School', 'Town of Wales MA'),
     ('Ed Burke Park, Biscayne Park, FL', 'bicycle_parking', 'Ed Burke Park', 'Village of Biscayne Park FL'),
     ('Ed Burke Park, Biscayne Park, FL', 'bicycle_repair_station', 'Ed Burke Park', 'Village of Biscayne Park FL'),
     ('Post Office, Littleton, NC 27850', 'bicycle_parking', 'Littleton Post Office', 'Town of Littleton NC'),
     ('Pratt City Hall, 619 S Main St, Pratt, KS', 'bicycle_parking', 'Pratt City Hall', 'City of Pratt KS'),
     ('Pratt Municipal Swimming Pool, Pratt, KS', 'bicycle_parking', 'Pratt municipal pool', 'City of Pratt KS'),
     ('Leslie Library, 201 Pennsylvania St, Leslie, MI', 'bicycle_parking', 'Leslie Library', 'City of Leslie MI'),
     ('Fleetwood Park, Comstock Township, MI', 'bicycle_parking', 'Fleetwood Park', 'Charter Township of Comstock MI'),
     ('Merrill Park, Comstock, MI', 'bicycle_parking', 'Merrill Park', 'Charter Township of Comstock MI'),
     ('Lyon Mountain, Dannemora, NY', 'bicycle_parking', 'Lyon Mountain park', 'Town of Dannemora NY')]
miss = []
for addr, am, nm, src in T:
    g = geo(addr)
    if not g: miss.append(addr); continue
    t = {'amenity': am, 'source': f'{src} (records reply, Dec 2026)'}
    if nm: t['name'] = nm
    pts.append([hid('dec03', addr, am), round(g[0], 6), round(g[1], 6), t])
a, dup = add_pts.add(pts, 15)
print('points: capecod', cc_racks, 'stcloud', stc, 'text', len(T) - len(miss), '-> added', a, 'dup', dup, 'missing', miss)

# 4. Cape Cod Commission bikeways (existing paths/lanes)
B = 'https://gis-services.capecodcommission.org/arcgis/rest/services/Reference/Infrastructure/MapServer/24/query?'
bw = q(B + urllib.parse.urlencode({'where': "CATEGORY IN ('Existing Bike Path','Existing Bike Lane')", 'outFields': 'TrailName,CATEGORY', 'outSR': 4326, 'f': 'geojson'}))['features']
grp = collections.defaultdict(list)
for f in bw:
    p, g = f['properties'], f['geometry']
    if not g: continue
    ls = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
    lab = 'Bike lane' if 'Lane' in p['CATEGORY'] else 'Bike path'
    grp[((p.get('TrailName') or '').strip(), lab)] += [l for l in ls if len(l) > 1]
res = []
for (name, lab), ls in sorted(grp.items()):
    res.append({'id': 'a/' + hashlib.sha1(f'capecod|{name}|{lab}'.encode()).hexdigest()[:12], 'name': f'{name} ({lab.lower()})' if name else f'Cape Cod {lab.lower()}s',
                'ref': None, 'kind': 'bicycle', 'network': None, 'operator': 'Cape Cod Commission', 'km': round(sum(km(l) for l in ls), 1), 'tags': {'bike_facility': lab},
                'source': 'Cape Cod Commission bikeways (Town of Chatham records reply #26-376)', 'url': None,
                'lines': [[v for c in l for v in (round(c[1], 5), round(c[0], 5))] for l in ls]})
json.dump(res, open('/home/claude/mob2/data/trails_user/cape_cod.json', 'w'), separators=(',', ':'))
print('cape cod bikeways', len(res), round(sum(r['km'] for r in res)), 'km')

# 5. Lubbock TX bike paths (KMZ)
kz = zipfile.ZipFile(DL + 'Bike Paths_LayerToKML.kmz'); kml = kz.read([n for n in kz.namelist() if n.endswith('.kml')][0]).decode('utf8', 'ignore')
grp = collections.defaultdict(list)
for pm in re.findall(r'<Placemark.*?</Placemark>', kml, re.S):
    nm = re.search(r'<name>(.*?)</name>', pm, re.S); nm = (nm.group(1).strip() if nm else '')
    typ = re.search(r'<td>(?:FACILITY|TYPE|Type|BikeType)</td>\s*<td>(.*?)</td>', pm)
    for c in re.findall(r'<coordinates>(.*?)</coordinates>', pm, re.S):
        l = [[float(x) for x in v.split(',')[:2]] for v in c.split()]
        if len(l) > 1: grp[(re.sub(r'<.*?>', '', nm), typ.group(1) if typ else 'Bike path')] .append(l)
res = []
for (name, lab), ls in sorted(grp.items()):
    res.append({'id': 'a/' + hashlib.sha1(f'lubbock|{name}|{lab}'.encode()).hexdigest()[:12], 'name': name or 'Lubbock bike path', 'ref': None, 'kind': 'bicycle', 'network': None,
                'operator': 'City of Lubbock', 'km': round(sum(km(l) for l in ls), 1), 'tags': {'bike_facility': lab},
                'source': 'City of Lubbock GIS bike paths (records reply, Dec 2026; data from 2023)', 'url': None,
                'lines': [[v for c in l for v in (round(c[1], 5), round(c[0], 5))] for l in ls]})
json.dump(res, open('/home/claude/mob2/data/trails_user/lubbock_tx.json', 'w'), separators=(',', ':'))
print('lubbock', len(res), round(sum(r['km'] for r in res)), 'km')
