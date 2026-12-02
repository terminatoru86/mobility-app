"""Records replies read on the evening of 2 Dec 2026.
 - Winston-Salem NC: bike racks layer, park bike racks + repair kits, bicycle facilities (links in the city's response PDF)
 - Paso Robles CA: Bikeways layer (dataset linked in the city's response)
 - Text answers: Amador City CA, Cunningham KS, Perry MI, Gardner KS, Des Plaines IL, Los Alamos County NM
    python3 -I tool/evening_dec02.py
"""
import sys, json, math, hashlib, collections, urllib.request, urllib.parse
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool')
import add_pts
from user_text_dec02_geo import geo
REPO = '/home/claude/mob2'


def q(url, where='1=1'):
    out, off = [], 0
    while True:
        p = urllib.parse.urlencode({'where': where, 'outFields': '*', 'outSR': 4326, 'f': 'geojson', 'resultOffset': off, 'resultRecordCount': 1000})
        f = json.load(urllib.request.urlopen(urllib.request.Request(url + '/query?' + p, headers={'User-Agent': 'curl/8.5.0'}), timeout=60))['features']
        out += f; off += len(f)
        if len(f) < 1000: return out


def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))


def lines(g):
    if not g: return []
    return [g['coordinates']] if g['type'] == 'LineString' else (g['coordinates'] if g['type'] == 'MultiLineString' else [])


def build(slug, operator, src, items):
    grp = collections.defaultdict(list)
    for name, label, kind, g in items: grp[(name, label, kind)] += [l for l in lines(g) if len(l) > 1]
    out = []
    for (name, label, kind), ls in sorted(grp.items()):
        if not ls: continue
        nm = f'{name} ({label.lower()})' if name else f'{operator} {label.lower()}'
        out.append({'id': 'a/' + hashlib.sha1(f'{slug}|{name}|{label}'.encode()).hexdigest()[:12], 'name': nm, 'ref': None, 'kind': kind, 'network': None,
                    'operator': operator, 'km': round(sum(km(l) for l in ls), 1), 'tags': {'bike_facility': label},
                    'source': f'{operator} ({src}, Dec 2026)', 'url': None,
                    'lines': [[v for c in l for v in (round(c[1], 5), round(c[0], 5))] for l in ls]})
    json.dump(out, open(f'{REPO}/data/trails_user/{slug}.json', 'w'), separators=(',', ':'))
    print(slug, len(out), 'routes', round(sum(r['km'] for r in out)), 'km')


def pt(key, lat, lon, tags): return ['usr/' + hashlib.sha1(key.encode()).hexdigest()[:10], round(lat, 6), round(lon, 6), tags]


# Winston-Salem
SRC = 'City of Winston-Salem records response (PRR 26-1225, Dec 2026)'
pts = []
for f in q('https://arcgis2.cityofws.org/arcgissmwa02/rest/services/OICv2/Additional_Downloads/MapServer/5'):
    c = f['geometry']['coordinates']; p = f['properties']
    pts.append(pt(f"ws-rack|{p.get('OBJECTID')}", c[1], c[0], {'amenity': 'bicycle_parking', 'source': SRC}))
print('WS racks', len(pts), add_pts.add(pts, maxd=12))
P = 'https://services.arcgis.com/XAnuVx6VEMybNvyd/arcgis/rest/services/Public_Interactive_Maps/FeatureServer/1'
pts = []
for f in q(P, 'AssetType IN (1,2)'):
    c = f['geometry']['coordinates']; p = f['properties']
    a = 'bicycle_parking' if p['AssetType'] == 1 else 'bicycle_repair_station'
    pts.append(pt(f"ws-park|{p['OBJECTID']}", c[1], c[0], {'amenity': a, 'name': p.get('ParkName'), 'addr:full': p.get('StreetAddress'), 'source': SRC}))
print('WS park racks/repair', len(pts), add_pts.add(pts, maxd=12))
items = []
for f in q('https://services.arcgis.com/XAnuVx6VEMybNvyd/arcgis/rest/services/BicycleFacilities_view/FeatureServer/1'):
    p = f['properties']; t = (p.get('StreetTreatment') or '').strip()
    if 'Incomplete' in t: continue
    lab = {'Shared Use Path': 'Shared use path', 'Bike Lane': t if t in ('Buffered Bike Lane', 'Climbing Bike Lane') else 'Bike lane',
           'Shared Lane - Sharrow': 'Shared lane (sharrow)', 'Shared Lane - Sign': 'Signed shared route'}.get(p.get('PathType'))
    if lab: items.append(((p.get('RouteName') or p.get('StreetPath') or '').strip(), lab, 'bicycle', f['geometry']))
build('winston_salem_nc', 'City of Winston-Salem', 'bicycle facilities layer from records response', items)

# Paso Robles
items = []
for f in q('https://maps.prcity.com/server/rest/services/PRCityOpenData/MapServer/46', "PROP_EXIST='E'"):
    p = f['properties']; c = p.get('CLASS')
    lab = {1: 'Class I bike path', 2: 'Class II bike lane', 3: 'Class III bike route', 4: 'Class IV separated bikeway'}.get(c)
    if lab: items.append(((p.get('LOCATION') or '').strip(), lab, 'bicycle', f['geometry']))
build('paso_robles_ca', 'City of Paso Robles', 'bikeways dataset linked in records response', items)

# text answers
T = [
    ('Amador City', 'CA', 'bicycle_parking', ['14203 Main Street, Amador City, CA', '14531 School Street, Amador City, CA', 'Highway 49, Amador City, CA'], 'City of Amador City records reply'),
    ('Cunningham', 'KS', 'bicycle_parking', ['N Lincoln St, Cunningham, Kansas'], 'City of Cunningham records reply (Lions Park)'),
    ('Perry', 'MI', 'bicycle_parking', ['City Hall, Perry, Michigan'], 'City of Perry records reply (2 racks at City Hall)'),
    ('Gardner', 'KS', 'bicycle_parking', ['Gardner Aquatic Center, Gardner, Kansas'], 'City of Gardner records reply (rack at the pool)'),
    ('Des Plaines', 'IL', 'bicycle_repair_station', ['1501 Miner Street, Des Plaines, IL', '455 Northwest Highway, Des Plaines, IL'], 'City of Des Plaines FOIA response'),
    ('Los Alamos', 'NM', 'bicycle_repair_station', ['Bayo Canyon Trailhead, Los Alamos, NM', 'Mesa Public Library, Los Alamos, NM', 'White Rock Library, White Rock, NM'], 'Los Alamos County IPRA response'),
]
pts = []
for city, st, a, addrs, src in T:
    cc = geo(f'{city}, {st}')
    for ad in addrs:
        g = geo(ad)
        if not g or not cc or abs(g[0] - cc[0]) > 0.15 or abs(g[1] - cc[1]) > 0.15:
            print('  no geocode', ad, g); continue
        tags = {'amenity': a, 'addr:full': ad, 'source': src + ', Dec 2026'}
        if 'Perry' in city: tags['capacity_racks'] = 2
        pts.append(pt(f'txt|{ad}|{a}', g[0], g[1], tags))
print('text points', len(pts), add_pts.add(pts, maxd=15))

# Pima County AZ: The Loop (interactive map linked in the county's records reply)
L = 'https://services2.arcgis.com/UTBp78iglGpbqp1B/arcgis/rest/services/Test___The_Loop_Web_Map_WFL1/FeatureServer/'
SRC = 'Pima County The Loop map (records reply R009846, Dec 2026)'
pts = []
for lid, a in ((8, 'bicycle_parking'), (9, 'bicycle_repair_station')):
    for f in q(L + str(lid)):
        g = f.get('geometry')
        if not g or g['type'] != 'Point': continue
        c = g['coordinates']; pts.append(pt(f'pima-loop|{lid}|{c[0]:.6f}|{c[1]:.6f}', c[1], c[0], {'amenity': a, 'source': SRC}))
print('Pima Loop racks/repair', len(pts), add_pts.add(pts, maxd=12))
items = [('The Loop', 'Shared use path', 'bicycle', f['geometry']) for f in q(L + '16')]
build('pima_the_loop_az', 'Pima County', 'The Loop map linked in records reply', items)

# files the user downloaded (2 Dec evening)
pts = [pt('newberry-lynchs-woods', 34.273661, -81.585776, {'amenity': 'bicycle_repair_station', 'name': "Lynch's Woods Park bicycle repair station", 'source': 'Newberry County SC records reply (KML), Dec 2026'})]
T2 = [
    ('Goodfield', 'IL', 'bicycle_parking', ['Village Park, Goodfield, Illinois'], 'Village of Goodfield FOIA response (rack for ~16 bikes)', {'capacity': 16}),
    ('Harpers Ferry', 'WV', 'bicycle_parking', ['1010 Washington Street, Harpers Ferry, WV', 'Potomac Street, Harpers Ferry, WV', 'Shenandoah Street, Harpers Ferry, WV'], 'Harpers Ferry FOIA response #2026-13', {}),
    ('Harpers Ferry', 'WV', 'motorcycle_parking', ['Potomac Street, Harpers Ferry, WV'], 'Harpers Ferry FOIA response #2026-13 (7 marked motorcycle spaces)', {'capacity': 7}),
    ('Los Alamos', 'NM', 'bicycle_parking', ['Rover Boulevard & State Road 4, White Rock, NM', 'Range Road & Aspen Drive, Los Alamos, NM', 'Central Avenue & 15th Street, Los Alamos, NM'], 'Los Alamos County transit bus stop inventory (IPRA response)', {}),
]
for city, st, a, addrs, src, extra in T2:
    cc = geo(f'{city}, {st}')
    for ad in addrs:
        g = geo(ad)
        if not g or not cc or abs(g[0] - cc[0]) > 0.15 or abs(g[1] - cc[1]) > 0.15:
            print('  no geocode', ad, g); continue
        pts.append(pt(f'txt2|{ad}|{a}', g[0], g[1], {'amenity': a, 'addr:full': ad, 'source': src + ', Dec 2026', **extra}))
print('downloaded-file points', len(pts), add_pts.add(pts, maxd=15))
