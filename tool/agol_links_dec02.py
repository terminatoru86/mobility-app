"""Public ArcGIS layers that cities linked in their 2 Dec 2026 records replies:
 - Wausau Area MPO bike map (Marathon County / Kronenwetter WI): fix-it stations + bikeways + mountain bike trails
 - Metro East Park & Recreation District (Fairview Heights IL): existing trails
    python3 -I tool/agol_links_dec02.py
"""
import sys, json, math, hashlib, collections, urllib.request, urllib.parse
sys.path.insert(0, '/home/claude'); import add_pts
REPO = '/home/claude/mob2'


def q(url):
    out, off = [], 0
    while True:
        p = urllib.parse.urlencode({'where': '1=1', 'outFields': '*', 'outSR': 4326, 'f': 'geojson', 'resultOffset': off, 'resultRecordCount': 1000})
        f = json.load(urllib.request.urlopen(url + '/query?' + p, timeout=60))['features']
        out += f; off += len(f)
        if len(f) < 1000: return out


def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))


def lines(g):
    if not g: return []
    return [g['coordinates']] if g['type'] == 'LineString' else (g['coordinates'] if g['type'] == 'MultiLineString' else [])


def build(slug, operator, src, items):
    grp = collections.defaultdict(list)
    for name, label, kind, surf, g in items: grp[(name, label, kind, surf)] += [l for l in lines(g) if len(l) > 1]
    out = []
    for (name, label, kind, surf), ls in sorted(grp.items()):
        if not ls: continue
        nm = name if name and any(w in name.lower() for w in ('trail', 'path', 'loop', 'park', 'greenway', 'route')) else (f'{name} {label.lower()}' if name else f'{operator} {label.lower()}')
        out.append({'id': 'a/' + hashlib.sha1(f'{slug}|{name}|{label}|{surf}'.encode()).hexdigest()[:12], 'name': nm, 'ref': None, 'kind': kind, 'network': None,
                    'operator': operator, 'km': round(sum(km(l) for l in ls), 1), 'tags': {'bike_facility': label, **({'surface': surf} if surf else {})},
                    'source': f'{operator} ({src}, Dec 2026)', 'url': None,
                    'lines': [[v for c in l for v in (round(c[1], 5), round(c[0], 5))] for l in ls]})
    json.dump(out, open(f'{REPO}/data/trails_user/{slug}.json', 'w'), separators=(',', ':'))
    print(slug, len(out), 'routes', round(sum(r['km'] for r in out)), 'km')


W = 'https://services6.arcgis.com/PNbDaOzMYanwjPQC/arcgis/rest/services/MPO_BIKE_MAP_WFL1/FeatureServer/'
FAC = {'SUP': 'Shared use path', 'BL1': 'Bike lane', 'BL2': 'Bike lane', 'MSR': 'Marked shared roadway', 'PS': 'Paved shoulder', 'SL': 'Signed route', 'MBT': 'Mountain bike trail'}
items = []
for f in q(W + '28'):
    p = f['properties']; fac = FAC.get(p.get('Bike_Facility_1'))
    if fac and p.get('Status') == 'C': items.append(((p.get('Name') or '').strip(), fac, 'bicycle', '', f['geometry']))
for f in q(W + '31'):
    p = f['properties']; items.append(((p.get('Name') or '').strip(), 'Mountain bike trail', 'mtb', '', f['geometry']))
build('wausau_mpo_wi', 'Wausau Area MPO', 'bike map linked by Marathon County / Kronenwetter', items)
pts = []
for f in q(W + '15'):
    p = f['properties']; c = f['geometry']['coordinates']
    pts.append(['usr/' + hashlib.sha1(f"wausau-fix|{p['OBJECTID']}".encode()).hexdigest()[:10], round(c[1], 6), round(c[0], 6),
                {'amenity': 'bicycle_repair_station', 'name': p.get('Name'), 'addr:full': p.get('Location'), 'source': 'Public map: Wausau Area MPO bike map (linked in records reply, Dec 2026)'}])
print('Wausau fix-it stations', len(pts), add_pts.add(pts, maxd=15))
M = 'https://services7.arcgis.com/s8poYNjk231mfH3e/arcgis/rest/services/Trails/FeatureServer/0'
T = {'Bike Trail': ('Shared use path', 'bicycle'), 'Bike Lane': ('Bike lane', 'bicycle'), 'Shared Road': ('Shared roadway', 'bicycle'), 'Walking Trail': ('Walking trail', 'hiking'), 'Nature Trail': ('Nature trail', 'hiking')}
items = []
for f in q(M):
    p = f['properties']
    if p.get('Status') != 'Existing' or p.get('TrailType') not in T: continue
    s = (p.get('Surface') or '').strip(' -').lower()
    items.append(((p.get('TrailName') or p.get('TRAIL_NAME') or '').strip(), *T[p['TrailType']], s, f['geometry']))
build('metro_east_il', 'Metro East Park and Recreation District', 'trail map linked by Fairview Heights', items)
