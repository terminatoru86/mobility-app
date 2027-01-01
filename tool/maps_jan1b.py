"""1 Jan 2027, pages and releases read late: Port Townsend WA GIS (racks, lanes, paths; linked from release 26-977), Lenawee County MI trail map (fitted to Census roads), Greece NY Parkway Trail map,
Yountville CA bikeways and racks, Boulder County CO Bike-n-Ride shelters, Lincoln County NC park racks.   python3 tool/maps_jan1b.py <folder> <folder with the downloads> write"""
import sys, os
I = sys.argv[2] + '/'
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'links_audit_streets.py')).read(); _a = sys.argv; sys.argv = [_a[0], _a[1], I, I] + _a[3:]
exec(_s[:_s.index("NCK = {")])
J = lambda n: [f for f in json.load(open(I + n))['features'] if f.get('geometry')]
def P(a, b, kind, n, src, cap=None, **x):
    t = R_(n, None, src, str(cap) if cap else None) if kind == 'rack' else {'amenity': kind, 'name': n, 'access': 'yes', 'source': src}
    t.update(x); point(round(a, 6), round(b, 6), t)
def street(a, b):
    t, g, n, m = tiger(CO[GEO].values[CT.nearest(shapely.Point(b, a))]); j = t.nearest(shapely.Point(b, a)); return n[j]
S = 'City of Port Townsend WA GIS (named in records release 26-977), Dec 2026'
for f in J('pt_Active_Transportation_System_1.geojson'):
    o, a = f['geometry']['coordinates'][:2]; P(a, o, 'rack', 'Bike rack, ' + street(a, o), S)
S = 'Town of Yountville CA GIS (linked in records release 26-148), Dec 2026'
for f in J('y_BikeRack.geojson'):
    p = f['properties']; o, a = f['geometry']['coordinates'][:2]; P(a, o, 'rack', 'Bike rack, ' + s_(p['Location']), S)
S = 'Boulder County CO Bike-n-Ride shelters GIS (linked from Commuting Solutions), Jan 2027'
for f in json.load(open(I + 'shelters.json'))['features']:
    p = f['attributes']
    if p['Status'] == 'Existing': P(f['geometry']['y'], f['geometry']['x'], 'rack', 'Bike-n-Ride shelter, ' + p['Location'], S, p['Capacity'], bicycle_parking='shed', covered='yes', access='permissive', note='Locked shelter, access card needed (free application, Commuting Solutions or Boulder County)')
    else: print('not built', p['Status'], p['Location'])
P(35.533498, -81.010121, 'rack', 'Bike rack, Rock Springs Nature Preserve', 'Lincoln County NC records release 26-2959, Dec 2026', note='Position of the park, not of the rack')
addpts()
KD = {'Bike Lane': 'Bike lane', 'MultiModal Path': 'Shared-use path', 'Bike Path': 'Bicycle path', 'WideShoulder': 'Paved shoulder'}
rows = []; no = 0
for f in J('pt_ActiveTransportationOnline_gdb_9.geojson'):
    p = f['properties']; k = KD.get(p['TYPE'])
    if not k: continue
    lo = s_(p.get('LOCATION')); nm = s_(p.get('NAME'))
    for l in parts(f):
        if nm or lo in ('Kah Tai', 'Larry Scott Memorial Trail', 'Fort', 'Fort Worden'): rows.append((nm or {'Kah Tai': 'Kah Tai Lagoon path', 'Fort': 'Fort Worden path', 'Fort Worden': 'Fort Worden path'}.get(lo, lo), k, l)); continue
        for c in pieces(l, .5):
            n = name(c) or (street(*shapely.LineString(c).interpolate(.5, normalized=True).coords[0][::-1]))
            rows.append((n + ('' if k in ('Bike lane', 'Paved shoulder') else ' path'), k, c))
go('port_townsend_city_wa', 'City of Port Townsend WA GIS', rows)
rows = []
for f in J('y_BikeAccess.geojson'):
    k = {'Class I': 'Shared-use path', 'Class II': 'Bike lane', 'Class III': 'Bike route'}.get(s_(f['properties']['BikeClasses']))
    for c in (q for l in parts(f) for q in pieces(l, .6)) if k else ():
        n = name(c) or street(*shapely.LineString(c).interpolate(.5, normalized=True).coords[0][::-1]); rows.append((n + (' path' if k[0] == 'S' else ''), k, c))
go('yountville_ca', 'Town of Yountville CA GIS', rows)
rows = []
for c in json.load(open(I + 'lenawee.json'))[0]:
    x, y = c[0]
    if x > -83.75: continue   # the line in the legend
    n = ('Hidden Lake Gardens trails (bike access not confirmed)' if x < -84.06 and y > 42 else 'Lenawee County trail, Carson Highway (bike access not confirmed)' if y > 42.035 and x < -84 else 'Hudson city trail' if x < -84.3 else
         'Lake Hudson trail (bike access not confirmed)' if x < -84.2 else 'Tecumseh city trail' if y > 41.99 else 'Kiwanis Trail')
    rows.append((n, 'Shared-use path' if 'not conf' not in n else 'Trail', c))
go('lenawee_county_mi', 'Lenawee County MI trails map, 16 Dec 2026 (fitted to Census roads)', rows)
go('greece_parkway_ny', 'Town of Greece NY, Lake Ontario State Parkway Trail map', [('Lake Ontario State Parkway Trail', 'Shared-use path', [tuple(q) for q in c]) for c in json.load(open(I + 'greece.json'))])
go('st_croix_falls_wi', 'Trails of Saint Croix Falls WI map, Polk County, Feb 2022 (fitted to Census roads)', [(n, k, [tuple(q) for q in c]) for n, k, c in json.load(open(I + 'sc_rows.json'))])
m = shapely.line_merge(shapely.union_all([shapely.LineString(c) for c in json.load(open(I + 'stmichael.json')) if len(c) > 1])); rows = []
for l in m.geoms:
    for c in pieces(list(l.coords), .7):
        n = name(c) or street(*shapely.LineString(c).interpolate(.5, normalized=True).coords[0][:2][::-1]); rows.append((n + ' trail', 'Shared-use path', c))
go('st_michael_mn', 'City of St. Michael MN parks and trails map 2022 (fitted to Census roads)', rows)
