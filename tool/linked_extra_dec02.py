"""Extra layers found in services the cities linked (audit 2 Dec 2026):
 - Madison Area MPO bicycle map: bike repair stations (all of Dane County, not only Madison) + mountain bike trails
    python3 -I tool/linked_extra_dec02.py
"""
import sys, json, math, hashlib, collections, urllib.request, urllib.parse
sys.path.insert(0, '/home/claude'); import add_pts
M = 'https://maps.cityofmadison.com/arcgis/rest/services/MPO/BicycleMap_Pro/MapServer/'
def q(u, where='1=1'):
    out, off = [], 0
    while True:
        p = urllib.parse.urlencode({'where': where, 'outFields': '*', 'outSR': 4326, 'f': 'geojson', 'resultOffset': off, 'resultRecordCount': 1000})
        f = json.load(urllib.request.urlopen(urllib.request.Request(u + '/query?' + p, headers={'User-Agent': 'curl/8.5.0'}), timeout=60))['features']
        out += f; off += len(f)
        if len(f) < 1000: return out
pts = []
for f in q(M + '6'):
    c = f['geometry']['coordinates']; p = f['properties']
    pts.append(['usr/' + hashlib.sha1(f"madison-mpo-fix|{p['OBJECTID']}".encode()).hexdigest()[:10], round(c[1], 6), round(c[0], 6),
                {'amenity': 'bicycle_repair_station', **({'description': p['Description']} if p.get('Description') else {}), **({'operator': p['Owner']} if p.get('Owner') else {}),
                 'source': 'Madison Area MPO bicycle map (linked in city records reply, Dec 2026)'}])
print('Madison MPO repair stations', len(pts), add_pts.add(pts, maxd=15))
def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))
grp = collections.defaultdict(list)
for f in q(M + '24', "Status='EX'"):
    g = f['geometry']
    if not g: continue
    ls = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
    grp[(f['properties'].get('Pri_Name') or '').strip()] += [l for l in ls if len(l) > 1]
res = [{'id': 'a/' + hashlib.sha1(f'madison_mtb|{n}'.encode()).hexdigest()[:12], 'name': n or 'Dane County mountain bike trails', 'ref': None, 'kind': 'mtb', 'network': None,
        'operator': 'Madison Area MPO', 'km': round(sum(km(l) for l in ls), 1), 'tags': {'bike_facility': 'Mountain bike trail'},
        'source': 'Madison Area MPO bicycle map (Dec 2026)', 'url': None, 'lines': [[v for c in l for v in (round(c[1], 5), round(c[0], 5))] for l in ls]} for n, ls in sorted(grp.items())]
json.dump(res, open('/home/claude/mob2/data/trails_user/madison_mpo_mtb.json', 'w'), separators=(',', ':'))
print('MTB', len(res), round(sum(r['km'] for r in res)), 'km')
