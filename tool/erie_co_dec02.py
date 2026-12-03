"""Erie CO trails dataset linked in the town's records reply PR-2026-662 (23 Nov); missed then, added 2 Dec 2026.
    python3 -I tool/erie_co_dec02.py
"""
import json, math, hashlib, collections, urllib.request, urllib.parse
U = 'https://eags.erieco.gov/arcgis/rest/services/OpenData/FeatureServer/23'
out, off = [], 0
while True:
    p = urllib.parse.urlencode({'where': "TRAILSTATUS_ER='EXISTING' AND TRAIL_TYPE_ER IN ('SPINE','LOCAL','BIKE LANE','SINGLETRACK')", 'outFields': 'NAME,TRAIL_TYPE_ER,SURFTYPE', 'outSR': 4326, 'f': 'geojson', 'resultOffset': off, 'resultRecordCount': 1000})
    f = json.load(urllib.request.urlopen(urllib.request.Request(U + '/query?' + p, headers={'User-Agent': 'curl/8.5.0'}), timeout=60))['features']
    out += f; off += len(f)
    if len(f) < 1000: break
LAB = {'SPINE': ('Regional trail', 'bicycle'), 'LOCAL': ('Local trail', 'bicycle'), 'BIKE LANE': ('Bike lane', 'bicycle'), 'SINGLETRACK': ('Singletrack', 'mtb')}
def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))
grp = collections.defaultdict(list)
for f in out:
    p, g = f['properties'], f['geometry']
    if not g: continue
    ls = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
    grp[((p.get('NAME') or '').strip(), *LAB[p['TRAIL_TYPE_ER']])] += [l for l in ls if len(l) > 1]
res = []
for (name, lab, kind), ls in sorted(grp.items()):
    res.append({'id': 'a/' + hashlib.sha1(f'erie_co|{name}|{lab}'.encode()).hexdigest()[:12], 'name': f'{name} ({lab.lower()})' if name else f'Erie {lab.lower()}s',
                'ref': None, 'kind': kind, 'network': None, 'operator': 'Town of Erie', 'km': round(sum(km(l) for l in ls), 1), 'tags': {'bike_facility': lab},
                'source': 'Town of Erie trails dataset (records reply PR-2026-662)', 'url': None,
                'lines': [[v for c in l for v in (round(c[1], 5), round(c[0], 5))] for l in ls]})
json.dump(res, open('/home/claude/mob2/data/trails_user/erie_co.json', 'w'), separators=(',', ':'))
print(len(res), 'routes', round(sum(r['km'] for r in res)), 'km')
