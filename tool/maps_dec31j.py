"""31 Dec 2026, every office reply since 19 Nov read a second time by two readers, with 300 attachments that had never been opened: places and routes they found missing
(tool/replies_dec31_reread_A.json and _B.json; positions checked against town and ZIP), and the skateparks for the BMX map.   python3 tool/maps_dec31j.py <folder> A|B|D [write]"""
import sys, os
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec31h.py')).read(); exec(_s[_s.index('import sys, os'):_s.index("NP = 'Position")])
NP = 'Position from the address or the place name, not surveyed'; HF = next((a for a in ('A', 'B', 'D') if a in sys.argv), 'B'); J_ = json.load(open(f'tool/replies_dec31_reread_{HF}.json')); parks = []
for k, n, a, b, c, how, sure, s in J_['points']:
    x = {} if how == 'coordinates' else {'note': NP}
    c = str(c) if str(c).isdigit() and int(c) > 0 else None
    if k == 'bicycle_parking':
        t = R_(n, None, s, c, 'lockers' if 'locker' in n.lower() else 'stands'); t.update(x); point(a, b, t)
    elif k == 'bicycle_repair_station': P(a, b, 'fix', n, s, **x)
    elif k == 'skatepark': parks.append((n, a, b, s))
    else: P(a, b, k, n, s, **x)
addpts()
p = 'data/ride_parks_own.json'; D = json.load(open(p)); have = [(r[1], r[2]) for r in D['places']]
import glob as _g
for n, a, b, s in parks:
    if any(math.hypot((a - y) * 110540, (b - z) * 85000) < 150 for y, z in have): continue
    ride = 'Pump track' if 'ump track' in n else 'Bike park' if 'ike park' in n.lower() or 'Bike Park' in n else 'Skatepark'
    D['places'].append(['own/' + re.sub(r'[^a-z0-9]+', '-', (n + ' ' + s.split(' records')[0]).lower()).strip('-')[:60], a, b, {'name': n, 'ride': ride, 'source': s.split(',')[0] + ' records reply, Dec 2026'}]); print('ride park', n)
if 'write' in sys.argv: json.dump(D, open(p, 'w'), ensure_ascii=False, indent=1)
import collections as _c
G_ = _c.defaultdict(list)
for n, k, town, osm, lines in J_['routes']:
    for l in lines:
        if len(l) > 1: G_[town].append((n, k, [(q[1], q[0]) for q in l]))
for town, rows in G_.items(): go(re.sub(r'[^a-z]+', '_', town.lower()).strip('_') + '_reread', f'{town} records reply, Dec 2026', rows)
