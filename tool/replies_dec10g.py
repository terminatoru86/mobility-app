"""Washoe County NV (Reno/Sparks): request #26-3732 was answered with 78 loose geodatabase pieces that cannot be reassembled.
Interim source: City of Reno public ArcGIS org (services5.arcgis.com/RjM4BJrv5ZkqP4XC), downloaded 10 Dec 2026 to /home/claude/d10g:
  bf0  Bicycle_Facilities/0 (edited Apr 2026): Existing Lane / Existing Path (planned left out)
  br0  Bike_Routes/0 (Dec 2023): ROUTE and SHARE (signed routes, shared lanes); LANE covered by bf0
  br1  Bike_Routes/1 Reno_Bike_Tour: 18 regional bike tour routes
  wrt  RegionalTrails/4 Washoe Rec Trails (Nov 2025): only trails whose TRAIL_USE allows bikes or is MULTIPURPOSE (hiking-only left out)
  rk0/rk1 Reno_Mulimodal_Data/0-1: bike racks on Virginia St corridors
    python3 -I tool/replies_dec10g.py
"""
import sys, json, math, hashlib, collections
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool')
import add_pts
OUT = '/home/claude/mob2/data/trails_user/'; D = '/home/claude/d10g/'
SRC = 'City of Reno / RTC Washoe / Washoe County public ArcGIS layers (Reno-Sparks bikeways, trails, racks), retrieved Dec 2026'
def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))
def feats(f): return json.load(open(D + f))['features']
grp = collections.defaultdict(list)
def add(nm, lab, g):
    if not g: return
    parts = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
    grp[(nm.strip().title() if nm else '', lab)] += [x for x in parts if len(x) > 1]
for f in feats('bf0.json'):
    t = {'Existing Lane': 'Bike lane', 'Existing Path': 'Shared-use path'}.get(f['properties']['Type'])
    if t: add(f['properties'].get('FULLNAME'), t, f.get('geometry'))
for f in feats('br0.json'):
    t = {'ROUTE': 'Bike route', 'SHARE': 'Shared lane'}.get(f['properties']['TYPE'])
    if t: add(f['properties'].get('FULLNAME'), t, f.get('geometry'))
for f in feats('br1.json'):
    add(f['properties'].get('ROUTE_NAME'), 'Regional bike tour route', f.get('geometry'))
for f in feats('wrt.json'):
    u = (f['properties'].get('TRAIL_USE') or '').upper()
    if 'BIK' in u or 'BICYCL' in u or u == 'MULTIPURPOSE':
        add(f['properties'].get('TRAIL'), 'Mountain bike / multi-use trail' if 'MOUNTAIN' in u else 'Multi-use trail', f.get('geometry'))
res = []
for (nm, lab), ls in sorted(grp.items()):
    res.append({'id': 'a/' + hashlib.sha1(f'washoe_nv|{nm}|{lab}'.encode()).hexdigest()[:12], 'name': f'{nm} ({lab.lower()})' if nm else f'Reno/Sparks {lab.lower()}',
                'ref': None, 'kind': 'mtb' if 'Mountain' in lab else 'bicycle', 'network': None, 'operator': None, 'km': round(sum(km(x) for x in ls), 2),
                'tags': {'bike_facility': lab}, 'source': SRC, 'url': None, 'lines': [[v for c in x for v in (round(c[1], 5), round(c[0], 5))] for x in ls]})
json.dump(res, open(OUT + 'washoe_nv.json', 'w'), separators=(',', ':'))
print('Washoe lines', len(res), 'km', round(sum(r['km'] for r in res), 1), collections.Counter(k[1] for k in grp))
pts = []
for fn in ('rk0.json', 'rk1.json'):
    for f in feats(fn):
        g = f.get('geometry')
        if not g: continue
        lo, la = g['coordinates'][:2]
        pts.append([add_pts.hid('reno_rack', fn + str(f['properties']['OBJECTID']), round(la, 5), round(lo, 5)), round(la, 6), round(lo, 6), {'amenity': 'bicycle_parking', 'source': SRC}])
print('Reno racks', len(pts), add_pts.add(pts, 8))
