"""31 Dec 2026, after two readers compared every e-mail answer since 19 Nov (about 1,590 offices) with the database: the places named in words that were missing (tool/replies_dec31_mail.json), streets with bike lanes drawn on Census road lines
between the ends the office gave, and the corrections offices sent.   python3 tool/maps_dec31e.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nS = 'City of Dublin")[0]
WR = 'write' in sys.argv; exec(_h)
from shapely.geometry import LineString, box
from shapely.ops import unary_union, linemerge
import math, hashlib
_dist = lambda a, b, c, d: math.hypot((a - c) * 110540, (b - d) * 111320 * math.cos(math.radians(a)))
def points():
    p = 'data/user_official.json'; D = json.load(open(p)); C = json.load(open('data/city_pts.json')); n = dup = 0
    gone = {'usr/1c3e88252c', 'usr/b5bfd91aa2', 'usr/e6a405d935'}   # the same rack twice (Quogue Village Beach; Posen Memorial and Commissioners parks)
    D = [r for r in D if r[0] not in gone]
    for r in D:
        if r[0] == 'usr/f863317d4a': r[3]['name'] = 'Bike rack - Cabrillo National Monument (2 racks)'
        if abs(r[1] - 40.381367) < 1e-4 and abs(r[2] + 90.158908) < 1e-4: r[1], r[2] = 40.395709, -90.155272; print('moved', r[3].get('name'))
    old = [(r[1], r[2], r[3].get('amenity')) for r in D] + [(r[1], r[2], r[3].get('amenity')) for r in C]
    for k, nm, town, a, b, cap, how in json.load(open('tool/replies_dec31_mail.json')):
        near = [o for o in old if o[2] == k and abs(o[0] - a) < .001 and _dist(a, b, o[0], o[1]) < (12 if 'Rolla' in town or 'Clyde' in town else 40)]
        if near: dup += 1; print('there', nm, '|', town); continue
        t = {'amenity': k, 'name': nm, 'access': 'yes', 'source': f'{town} records reply (named in the e-mail), Dec 2026'}
        if k == 'bicycle_parking': t['bicycle_parking'] = 'lockers' if 'lockers' in nm else 'stands'
        if k == 'bicycle_repair_station': t['service:bicycle:tools'] = 'yes'; t.update({'service:bicycle:pump': 'yes'} if 'pump' in nm else {})
        if k == 'small_electric_vehicle_parking': t['small_electric_vehicle'] = 'kick_scooter'
        if cap and str(cap).isdigit(): t['capacity'] = str(cap)
        if 'coord' not in how: t['note'] = 'Position from the address or the place name, not surveyed'
        D.append(['usr/' + hashlib.sha1(f'{a:.6f},{b:.6f},{k}'.encode()).hexdigest()[:10], a, b, t]); old.append((a, b, k)); n += 1
    print('POINTS', n, 'there', dup)
    if WR: json.dump(D, open(p, 'w'), separators=(',', ':'), ensure_ascii=False)
points()
_m = open('tool/replies_dec30_maps.py').read(); exec(_m[_m.index('def roads'):_m.index('def cross')])
BL = 'Bike lane'
RL = [('abbeville_la', 'North Saint Charles Street', BL, '%Charles', (29.97385, -92.13455), (29.9905, -92.1335), 'Charity', 'Graceland'), ('rockland_me', 'Old County Road', BL, 'Old County', (44.11349, -69.13169), (44.1270, -69.1200), 'Talbot', None),
      ('west_plains_mo', 'Garner Boulevard', BL, 'Garner', (36.70917, -91.882), (36.72371, -91.88335), None, None), ('fitzgerald_ga', 'Central Avenue', BL, '%Central Ave', (31.71481, -83.24387), (31.71477, -83.2649), None, None),
      ('fitzgerald_ga2', 'Main Street', BL, '%Main St', (31.70587, -83.25417), (31.72384, -83.25443), None, None), ('kountze_tx', 'US 69 / 287 bike path', MU, 'US Hwy 69', (30.456846, -94.387583), (30.382148, -94.316192), None, None),
      ('riverside_mo', 'Highway 9 shared-use path (opening soon, by July 2027)', MU, 'State Hwy 9', (39.1734, -94.63124), (39.17547, -94.63922), None, None), ('fairfield_id', 'Soldier Road (wide shoulder)', 'Paved shoulder', '%Soldier', (43.35027, -114.80029), (43.36978, -114.79204), None, None),
      ('tallmadge_oh', 'Howe Road bike lanes (works from spring 2027)', BL, '%Howe', (41.118444, -81.440301), (41.118055, -81.414879), None, None), ('grafton_ma', 'Route 122A', RT, '%Main St', (42.177697, -71.705812), (42.17644, -71.680456), None, None),
      ('topeka_ks_dec31', 'SW Auburn Road path', MU, '%Auburn', (39.01439, -95.81668), (39.031589, -95.816656), None, None), ('topeka_ks_dec31b', 'SE 29th Street path', MU, '%29th', (39.015153, -95.67457), (39.01514, -95.61424), None, None),
      ('topeka_ks_dec31c', 'NW 46th Street path', MU, '%46th', None, None, '%Fielding', '%Rochester'),
      ('west_peoria_il', 'West Rohmann Avenue', BL, '%Rohmann', (40.69596, -89.6297), (40.69599, -89.6228), None, None), ('dexter_mi', 'Central Street', BL, 'Central St', (42.33769, -83.888), (42.33986, -83.8805), None, None),
      ('purcell_ok', 'James C. Nance Bridge path', MU, 'US Hwy 77', (35.01354, -97.3587), (35.01478, -97.3458), None, None)]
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
            go(fn.rstrip('23') if fn[-1] in '23' and False else fn + '_mail', nm.split(' (')[0] + f' as described in the {fn.split("_")[0].title()} records reply, Dec 2026', [(nm, f, [(c[0], c[1]) for c in l.coords]) for l in ls])
        except Exception as e: print('ERR', nm, repr(e)[:120])
lines()
