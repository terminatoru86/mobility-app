"""30 Dec 2026, open data named in portal answers: Santa Rosa CA bike racks, lanes and named paths; Rancho Cucamonga CA bike lanes and routes; Havre de Grace MD (US Bicycle Route 201, North Park Loop Trail).
Left out: planned, unnamed off-street paths, racks marked REVIEW.   python3 tool/maps_dec30an.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nS = 'City of Dublin")[0]
exec(_h)
S = 'City of Santa Rosa CA open data (named in records reply 26-2518), Dec 2026'
for x in L('x_city_of_santa_rosa_bike_racks_0'):
    p = x['properties']; o, a = x['geometry']['coordinates'][:2]; t = s_(p['Type'])
    if t == 'REVIEW' or s_(p['Location']).lower().startswith('propos'): continue
    q = s_(p['Quantity']); ty = {'Wave': 'wave', 'Wheel': 'wall_loops', 'Bollard': 'bollard', 'Lockers': 'lockers'}.get(t, 'stands')
    point(round(a, 6), round(o, 6), R_(('Bike lockers, ' if ty == 'lockers' else 'Bike rack, ') + (re.split(r'[;\n]', s_(p['Location']))[0][:60] or 'Santa Rosa'), 'City of Santa Rosa' if p['Installed_By'] == 'City' else None, S, str(2 * int(q)) if q.isdigit() and t == 'Inverted U' else None, ty))
addpts()
BL = 'Bike lane'; k = {'BIKE LANE': BL, 'BIKE ROUTE': RT, 'BICYCLE BOULEVARD': 'Neighborhood greenway', 'BUFFERED BIKE LANE': 'Buffered bike lane'}
def E(n, fn): return [(a.strip('?'), b, l) for a, b, l in LN(n, fn)]
go('santa_rosa_ca', S, LN('x_open_multiuse_paths_0', lambda p: (s_(p['LocationNm']) + ('' if re.search('(?i)trail|greenway|path', s_(p['LocationNm'])) else ' path'), MU) if p['TYPE'] == 'SHARED USE PATH' and s_(p['LocationNm']) else None)
   + E('x_santa_rosa_bike_routes_0', lambda p: ('?', k[p['TYPE']]) if p['TYPE'] in k else None), True)
go('rancho_cucamonga_ca', 'City of Rancho Cucamonga CA open data (named in the records reply), Dec 2026', E('x_bicycleplan_0', lambda p: ('?', {'Class II': BL, 'Class III': RT, 'Class IV': 'Protected bike lane'}[p['Type']]) if p['Type'] in ('Class II', 'Class III', 'Class IV') else None), True)
H = 'City of Havre de Grace MD GIS hub (linked in records reply 26-75), Dec 2026'
go('havre_de_grace_md', H, LN('x_us_bikeway_201_0', lambda p: ('U.S. Bicycle Route 201', RT)))
