"""30 Dec 2026: Princeton NJ Central Area Bike Map, linked in the records reply (vector: bike parking places, quiet streets, paths). Locations only.   python3 tool/maps_princeton.py <folder of linked_layers> [fit|write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30j.py')).read().split("\ns_ = 72")[0]
exec(_h)
import urllib.parse
PF = '/home/claude/hv/d/eb3a09c2.pdf'; U = ''
z = lambda x, y: (880 + x / 3, 520 + y / 3); w = lambda x, y: (x * 1.18, y * 1.18)
f = fitcp((-74.70, 40.32, -74.61, 40.38), [(z(402, 375), '%Nassau St', '%Witherspoon St'), (z(636, 352), '%Nassau St', '%Washington Rd'), (z(1028, 293), '%Nassau St', '%Olden St'), (z(1057, 615), '%Prospect Ave', '%Olden St'), (z(393, 122), '%Wiggins St', '%Witherspoon St'), (z(826, 38), '%Wiggins St', '%Moore St'), (z(1265, 263), '%Nassau St', '%Murray Pl'),
    (z(122, 408), '%Nassau St', '%University Pl'), (z(734, 656), '%Prospect Ave', '%Washington Rd'), (w(1015, 846), '%Washington Rd', '%Faculty Rd'), (w(838, 188), '%Witherspoon St', '%Valley Rd'), (w(1097, 108), '%Harrison St', '%Terhune Rd'), (w(880, 882), '%Alexander St', '%Faculty Rd'), (w(1165, 512), '%Nassau St', '%Harrison St'), (w(488, 490), '%Rosedale Rd', '%Elm Rd'), (w(1200, 402), '%Harrison St', '%Hamilton Ave'), (w(690, 350), '%Bayard Ln', '%Leigh Ave')], 45)
BK = []
for q in pymupdf.open(PF)[0].get_drawings():
    r = q['rect']
    if q['type'] == 'f' and tuple(round(v, 2) for v in q.get('fill') or ()) == (.85, .12, .28) and round(r.width) in (3, 6) and not (r.x0 > 1100 and r.y0 > 1105): BK.append((f((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2), r.width > 5))
print('Princeton bike parking', len(BK))
OR_, PU = (.99, .69, .3), (.7, .41, .67)
RP = vec(PF, 0, lambda c, k, d, r, t: None if t != 's' or r.x0 > 1100 and r.y0 > 1105 or r.x1 < 236 else ('', RT) if c == OR_ and k == 2.5 else ('', MU if d.startswith('[]') else 'Unpaved trail') if c == PU and k == 2. else None, f)
if 'fit' in sys.argv: sys.exit()
def Q(u, w_='1=1'):
    out = []; o = 0
    while True:
        j = json.load(urllib.request.urlopen(urllib.request.Request(u + '/query?' + urllib.parse.urlencode(dict(where=w_, outFields='*', outSR=4326, f='json', resultOffset=o)), headers={'User-Agent': 'Mozilla/5.0'}), timeout=90)); F = j.get('features', []); out += F; o += len(F)
        if not F or not j.get('exceededTransferLimit'): return out
def ln(F, fn): return [(*fn(x['attributes']), [(c[0], c[1]) for c in p]) for x in F if fn(x['attributes']) for p in (x.get('geometry') or {}).get('paths', []) if len(p) > 1]
S = 'Municipality of Princeton NJ, Central Princeton Area Bike Map (2020), linked in the records reply, Dec 2026'
for (lo, la), big in BK: point(la, lo, {'amenity': 'bicycle_parking', 'bicycle_parking': 'stands', 'name': 'Bike parking, Princeton' + (' (large)' if big else ''), 'access': 'yes', 'source': S, 'note': 'Read from the map; position accurate to about 15 m'})
addpts()
go('princeton_nj', 'Municipality of Princeton NJ, Central Princeton Area Bike Map (2020)', RP, True)
