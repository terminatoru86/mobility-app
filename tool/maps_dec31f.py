"""31 Dec 2026, replies of the morning: Clermont County OH bike trails and named road routes (GIS), Denver PA racks and repair station, Newbury MA school and library racks and the Plum Island lanes,
McIntosh County GA Hwy 99 path, Brookhaven PA, Fort Recovery OH, Jackson MN.   python3 tool/maps_dec31f.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nS = 'City of Dublin")[0]
WR = 'write' in sys.argv; exec(_h)
from shapely.geometry import LineString, box
from shapely.ops import unary_union, linemerge
import math, hashlib
_dist = lambda a, b, c, d: math.hypot((a - c) * 110540, (b - d) * 111320 * math.cos(math.radians(a)))
P = [['bicycle_parking', 'Bike racks (2), Denver Memorial Park', 'Denver Borough, PA', 40.23789, -76.14175, 2],
     ['bicycle_repair_station', 'Bike repair station, Denver Memorial Park', 'Denver Borough, PA', 40.23795, -76.1416, None],
     ['bicycle_parking', 'Bike rack, North 4th Street Playground', 'Denver Borough, PA', 40.2359, -76.13438, None],
     ['bicycle_parking', 'Bike rack, Denver Community Pool', 'Denver Borough, PA', 40.23569, -76.12896, None],
     ['bicycle_parking', 'Bike rack, Triton Regional High School', 'Newbury, MA', 42.74441, -70.91982, None],
     ['bicycle_parking', 'Bike rack, Newbury Elementary School', 'Newbury, MA', 42.79032, -70.87092, None],
     ['bicycle_parking', 'Bike rack, Newbury Town Library', 'Newbury, MA', 42.75746, -70.94825, None],
     ['bicycle_parking', 'Bike rack, Brookhaven Borough Hall', 'Brookhaven Borough, PA', 39.87609, -75.39248, None],
     ['bicycle_parking', 'Bike rack, Fort Site Park', 'Fort Recovery, OH', 40.41425, -84.78022, None],
     ['bicycle_parking', 'Bike rack, Jackson library', 'Jackson, MN', 43.620226, -94.988672, None]]
def points():
    p = 'data/user_official.json'; D = json.load(open(p)); C = json.load(open('data/city_pts.json')); n = dup = 0
    old = [(r[1], r[2], r[3].get('amenity')) for r in D] + [(r[1], r[2], r[3].get('amenity')) for r in C]
    for k, nm, town, a, b, cap in P:
        near = [o for o in old if o[2] == k and abs(o[0] - a) < .001 and _dist(a, b, o[0], o[1]) < (12 if 'Rolla' in town or 'Clyde' in town else 40)]
        if near: dup += 1; print('there', nm, '|', town); continue
        t = {'amenity': k, 'name': nm, 'access': 'yes', 'source': f'{town} records reply (named in the e-mail), Dec 2026'}
        if k == 'bicycle_parking': t['bicycle_parking'] = 'lockers' if 'lockers' in nm else 'stands'
        if k == 'bicycle_repair_station': t['service:bicycle:tools'] = 'yes'; t.update({'service:bicycle:pump': 'yes'} if 'pump' in nm else {})
        if k == 'small_electric_vehicle_parking': t['small_electric_vehicle'] = 'kick_scooter'
        cap = None
        t['note'] = 'Position from the address or the place name, not surveyed'
        D.append(['usr/' + hashlib.sha1(f'{a:.6f},{b:.6f},{k}'.encode()).hexdigest()[:10], a, b, t]); old.append((a, b, k)); n += 1
    print('POINTS', n, 'there', dup)
    if WR: json.dump(D, open(p, 'w'), separators=(',', ':'), ensure_ascii=False)
points()
_m = open('tool/replies_dec30_maps.py').read(); exec(_m[_m.index('def roads'):_m.index('def cross')])
BL = 'Bike lane'
RL = [('mcintosh_ga', 'GA Highway 99 path', MU, 'State Rte 99', (31.3825, -81.4332), (31.4083, -81.4008), None, None), ('newbury_ma', 'Plum Island Turnpike bike lanes', BL, '%Plum Island', (42.8003, -70.8497), (42.7965, -70.8122), None, None)]
exec(_m[_m.index('def cross'):_m.index('# --- St. Joseph')])
def lines():
    for fn, nm, f, road, a, z, x1, x2 in RL:
        try:
            big = (-95.72, 39.11, -95.62, 39.15) if a is None else (min(a[1], z[1]) - .03, min(a[0], z[0]) - .03, max(a[1], z[1]) + .03, max(a[0], z[0]) + .03)
            for s, w in ((x1, 0), (x2, 1)):
                if s:
                    c = cross(big, road, '%' + s.strip('%'))
                    if c: a, z = ((c[1], c[0]), z) if w == 0 else (a, (c[1], c[0]))
                    else: print('  no crossing', nm, s)
            if a is None or z is None: print('skip', nm); continue
            pd = .0012; bx = box(min(a[1], z[1]) - pd, min(a[0], z[0]) - pd, max(a[1], z[1]) + pd, max(a[0], z[0]) + pd)
            u = unary_union([r.intersection(bx) for r in roads(big, road)]); u = linemerge(u) if hasattr(u, 'geoms') else u
            ls = [l for l in (u.geoms if hasattr(u, 'geoms') else [u]) if l.geom_type == 'LineString' and l.length > 3e-4]
            km = sum(l.length for l in ls) * 95; want = _dist(a[0], a[1], z[0], z[1]) / 1000; print(nm, 'km', round(km, 2), 'straight', round(want, 2), len(ls))
            if not ls or km < want * .6: print('   NOT DRAWN'); continue
            if f == MU and km > 1.7 * want: ls = [max(ls, key=lambda l: l.length)]   # one side of a divided road
            go(fn , nm.split(' (')[0] + f' as described in the {fn.split("_")[0].title()} records reply, Dec 2026', [(nm, f, [(c[0], c[1]) for c in l.coords]) for l in ls])
        except Exception as e: print('ERR', nm, repr(e)[:120])
lines()
S = 'Clermont County OH bike data (shapefile sent with the records reply, Dec 2026)'
go('clermont_oh_trails', S, LN('clermont_Bike_Trails', lambda r: (r['NAME'], MU) if r['descript'] == 'OPEN' else None))
go('clermont_oh_routes', S, LN('clermont_Bike_Routes', lambda r: ({'Underground Railroad': 'Underground Railroad Bicycle Route', 'US 52 Bike  Lane': 'US 52 bike lane', 'Beechmont Bike Lane Part 1': 'Beechmont bike lane', 'Beechmont Bike Lane Part 2': 'Beechmont bike lane'}.get(r['NAME'], r['NAME']), RT)))
