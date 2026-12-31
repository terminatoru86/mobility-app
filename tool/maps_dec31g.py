"""31 Dec 2026, after the independent check: Abbeville LA lanes (Charity St to about Graceland Ave), McIntosh County GA Hwy 99 path measured back 3 miles from Blue N Hall Rd (as the county wrote), Newbury MA piece on another street
taken out, building sides in the Lincoln NE rack names written in words.   python3 tool/maps_dec31g.py <folder> write"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nS = 'City of Dublin")[0]
WR = 'write' in sys.argv; exec(_h)
import re
from shapely.geometry import LineString
_m = open('tool/replies_dec30_maps.py').read(); exec(_m[_m.index('def roads'):_m.index('def cross')])
L99 = max(roads((-81.46, 31.36, -81.38, 31.43), 'State Rte 99'), key=lambda l: l.length)
def back(line, want=4.83):
    P = sorted([c for c in line.coords if c[1] <= 31.40908], key=lambda c: -c[1]); o = [P[0]]; d = 0
    for c in P[1:]:
        s = math.hypot((c[1] - o[-1][1]) * 110.54, (c[0] - o[-1][0]) * 95.05)
        if d + s >= want: f = (want - d) / s; a = o[-1]; return o + [(a[0] + (c[0] - a[0]) * f, a[1] + (c[1] - a[1]) * f)]
        d += s; o.append(c)
    return o
out = back(L99); print('end', out[-1])
if WR:
    for f in ('mcintosh_ga_links.json', 'newbury_ma_links.json'):
        if os.path.exists('data/trails_user/' + f): os.remove('data/trails_user/' + f)
go('mcintosh_ga', 'McIntosh County GA records reply, Dec 2026', [('GA Highway 99 path', MU, out)])
go('abbeville_la_mail', 'City of Abbeville LA records reply, Dec 2026', [('North Saint Charles Street', 'Bike lane', [(-92.134547, 29.973866), (-92.134297, 29.974961), (-92.13398, 29.976235), (-92.13378, 29.977283), (-92.133611, 29.978104), (-92.133569, 29.97839), (-92.133448, 29.978854)])])
p = 'data/user_official.json'; D = json.load(open(p)); W = dict(N='north', S='south', E='east', W='west', NE='northeast', NW='northwest', SE='southeast', SW='southwest'); n = 0
for r in D:
    m = re.match(r'(.+)_([NS]?[EW]?)$', r[3].get('name') or '')
    if m and m[2] in W and 'Lincoln' in str(r[3].get('source')) + str(r[3].get('operator')) + 'Lincoln' * (40.7 < r[1] < 40.95 and -96.85 < r[2] < -96.55): r[3]['name'] = f'{m[1]} ({W[m[2]]} side)'; n += 1
print('names', n)
if WR: json.dump(D, open(p, 'w'), separators=(',', ':'), ensure_ascii=False)
