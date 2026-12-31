"""31 Dec 2026, morning replies: Norcross GA (rack list, repair station, streets with shared bike markings), Medford MN repair station, Avoca-style single places given in words; pumps added to stations already on the map.
The Norcross Beaver Ruin Greenway (works from January 2027, 20 months) is not drawn yet.   python3 tool/maps_dec31c.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nS = 'City of Dublin")[0]
exec(_h)
from shapely.geometry import LineString, box
from shapely.ops import unary_union, linemerge
_m = open('tool/replies_dec30_maps.py').read(); exec(_m[_m.index('def roads'):_m.index('# --- St. Joseph')])
o, S = 'City of Norcross', 'City of Norcross GA records reply (rack list and bike route), Dec 2026'
for a, b_, n in ((33.941415, -84.221216, 'Rossie Brundage Park'), (33.943387, -84.213769, 'Thrasher Park'), (33.942271, -84.21208, 'Betty Mauldin Park'), (33.941492, -84.212856, 'Skin Alley'), (33.940906, -84.20374, 'Summerour Park'), (33.938015, -84.209136, 'Norcross City Cemetery')):
    point(a, b_, {**R_('Bike rack, ' + n, o, S), 'note': 'Position from the park, not surveyed'})
point(33.94245, -84.21222, {**F_('Bike repair station, Jones St across from Betty Mauldin fountain', o, S), 'note': 'Position from the description'})
point(44.17380, -93.24630, {**F_('Bike repair station, Central Park pavilion', 'City of Medford', 'City of Medford MN records reply, Dec 2026'), 'note': 'Position from the description, just north of Main St at Central Ave'})
addpts()
b = (-84.24, 33.925, -84.195, 33.965)
def seg(road, name, bx):   # the piece of a street inside a box
    u = unary_union([r.intersection(box(*bx)) for r in roads(b, road)]); g = linemerge(u) if hasattr(u, 'geoms') else u
    return [(name, RT, [(c[0], c[1]) for c in l.coords]) for l in (g.geoms if hasattr(g, 'geoms') else [g]) if l.geom_type == 'LineString' and len(l.coords) > 1]
rows = seg('N Peachtree St', 'North Peachtree Street', (-84.2146, 33.9432, -84.2080, 33.9545)) + seg('Park Dr', 'Park Drive', (-84.2146, 33.9425, -84.2130, 33.9435)) + seg('Thrasher St', 'Thrasher Street', (-84.2157, 33.9391, -84.2129, 33.9436)) + seg('Autry St', 'Autry Street', (-84.2215, 33.9391, -84.2155, 33.9425))
print([(r[0], round(LineString(r[2]).length * 100, 2)) for r in rows])
go('norcross_ga', S, rows)
if W:
    p = 'data/user_official.json'; D = json.load(open(p)); n = 0
    for r in D:
        t = r[3]
        if t.get('amenity') == 'bicycle_repair_station' and any(k in str(t.get('source')) for k in ('Washington Park District records', 'City of Eldorado records', 'City of Adel records')) and t.get('service:bicycle:pump') != 'yes': t['service:bicycle:pump'] = 'yes'; n += 1
    json.dump(D, open(p, 'w'), separators=(',', ':'), ensure_ascii=False); print('pumps', n)
