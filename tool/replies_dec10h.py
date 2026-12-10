"""Southern Nevada (Clark County: Las Vegas, Henderson, North Las Vegas, Boulder City, Mesquite) bikeways from the public
RTC of Southern Nevada layers hosted on the City of Las Vegas ArcGIS org (services1.arcgis.com/F1v0ufATbBQScMtY), downloaded 10 Dec 2026
to /home/claude/d10h: RTC_Bicycle_Lane/10 (Jan 2024), RTC_Bicycle_Route/11, RTCTrailsoffStreet/18 (May 2024; existing shared-use
trails/paths only; sidewalk trails/connectors, equestrian and proposed left out).   python3 -I tool/replies_dec10h.py
"""
import json, math, hashlib, collections
OUT = '/home/claude/mob2/data/trails_user/'; D = '/home/claude/d10h/'
SRC = 'Regional Transportation Commission of Southern Nevada bikeway layers (public ArcGIS, City of Las Vegas org), retrieved Dec 2026'
def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))
grp = collections.defaultdict(list)
def add(nm, lab, g):
    if not g: return
    parts = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
    grp[((nm or '').strip().title(), lab)] += [x for x in parts if len(x) > 1]
LT = {'Bike lane': 'Bike lane', 'Buffered bike lane': 'Buffered bike lane', 'Bus/Bike lane': 'Bus/bike lane', 'Seperated bike lane': 'Separated bike lane'}
for f in json.load(open(D + 'rtc_lane.json'))['features']:
    add(f['properties'].get('NAME'), LT.get(f['properties'].get('TYPE'), 'Bike lane'), f.get('geometry'))
for f in json.load(open(D + 'rtc_route.json'))['features']:
    add(f['properties'].get('NAME'), 'Bike route', f.get('geometry'))
for f in json.load(open(D + 'rtc_trails.json'))['features']:
    p = f['properties']
    if p.get('RTC_STATUS') == 'EX' and p.get('RTC_TYPE') in ('SHARED USE TRAIL', 'SHARED USE PATH'):
        add(p.get('NAME'), 'Shared-use trail' if p['RTC_TYPE'] == 'SHARED USE TRAIL' else 'Shared-use path', f.get('geometry'))
res = []
for (nm, lab), ls in sorted(grp.items()):
    res.append({'id': 'a/' + hashlib.sha1(f'south_nv|{nm}|{lab}'.encode()).hexdigest()[:12], 'name': f'{nm} ({lab.lower()})' if nm else f'Las Vegas area {lab.lower()}',
                'ref': None, 'kind': 'bicycle', 'network': None, 'operator': None, 'km': round(sum(km(x) for x in ls), 2),
                'tags': {'bike_facility': lab}, 'source': SRC, 'url': None, 'lines': [[v for c in x for v in (round(c[1], 5), round(c[0], 5))] for x in ls]})
json.dump(res, open(OUT + 'southern_nv.json', 'w'), separators=(',', ':'))
print('Southern NV lines', len(res), 'km', round(sum(r['km'] for r in res), 1), collections.Counter(k[1] for k in grp))
