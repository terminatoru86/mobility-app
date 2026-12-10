"""Northern Nevada (Carson City, Lyon County, Douglas County) bikeways from the Carson Area MPO public layer
'RTP Bicycle Transportation Facilities Map v2' (services5.arcgis.com/C0ejqMIMxJZHALms, 2025), downloaded to /home/claude/d10l.
Found while following up NDOT's county bicycle plans (PDF only, no GIS). Kept: Carson City paved paths, bike lanes on shoulder,
shared streets (unpaved single/double-track trails left out: use not stated); Lyon County USBR 50 striping; Douglas County bike lanes;
historic V&T bike route.   python3 -I tool/replies_dec10l.py
"""
import json, math, hashlib, collections
OUT = '/home/claude/mob2/data/trails_user/'; D = '/home/claude/d10l/'
SRC = 'Carson Area MPO, RTP Bicycle Transportation Facilities map (public ArcGIS), retrieved Dec 2026'
def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))
grp = collections.defaultdict(list)
def add(key, g):
    if g: grp[key] += [x for x in ([g['coordinates']] if g['type'] == 'LineString' else g['coordinates']) if len(x) > 1]
TT = {'PAVED PATH': 'Shared-use path', 'BIKE LANE ON SHOULDER': 'Bike lane', 'SHARED STREET': 'Shared street (bike route)'}
for f in json.load(open(D + 'l11.json'))['features']:
    p = f['properties']; lab = TT.get(p.get('Trail_Type'))
    if lab: add(('Carson City', (p.get('Trail_Name') or '').strip().title(), lab), f.get('geometry'))
for f in json.load(open(D + 'l6.json'))['features']:
    add(('Lyon County', 'US Bicycle Route 50' if f['properties'].get('NOTES') == 'USBR 50' else (f['properties'].get('STREET') or '').title(), 'Bike lane / shoulder bikeway'), f.get('geometry'))
for f in json.load(open(D + 'l7.json'))['features']:
    p = f['properties']; add(('Douglas County', (p.get('STREET') or '').title(), 'Shared-use path' if p.get('LINETYPE') == 'paved path' else 'Bike lane'), f.get('geometry'))
for f in json.load(open(D + 'l8.json'))['features']:
    add(('Carson-Storey-Lyon', 'Historic V&T ' + (f['properties'].get('ROUTE') or '').replace('V&T ', ''), 'Bike route'), f.get('geometry'))
res = []
for (area, nm, lab), ls in sorted(grp.items()):
    res.append({'id': 'a/' + hashlib.sha1(f'campo_nv|{area}|{nm}|{lab}'.encode()).hexdigest()[:12], 'name': f'{nm} ({lab.lower()})' if nm else f'{area} {lab.lower()}',
                'ref': 'USBR 50' if 'Route 50' in nm else None, 'kind': 'bicycle', 'network': None, 'operator': None, 'km': round(sum(km(x) for x in ls), 2),
                'tags': {'bike_facility': lab, 'area': area}, 'source': SRC, 'url': None,
                'lines': [[v for c in x for v in (round(c[1], 5), round(c[0], 5))] for x in ls]})
json.dump(res, open(OUT + 'campo_nv.json', 'w'), separators=(',', ':'))
print('CAMPO NV', len(res), round(sum(r['km'] for r in res), 1), collections.Counter(k[0] for k in grp))
