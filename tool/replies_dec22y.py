"""22 Dec 2026 (night): rack and repair lists (docx/xlsx/pdf) behind the reply links that were not in the app."""
import sys, re, warnings; warnings.filterwarnings('ignore')
X = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
from replies_dec22 import rack, add_pts
from replies_dec21 import P, pts, bad
from replies_dec16 import rep, geo
import replies_dec16 as d16
import openpyxl, docx
pts.clear(); bad.clear(); d16.pts.clear(); d16.bad.clear(); F = '/tmp/crawl/f/'; D = ' records reply, Dec 2026'
R = lambda c, n: rack(f'{c}{D}', 'Bike rack - ' + n)
S = lambda c, n: rep(f'{c}{D}', 'Bike repair station - ' + n)
for r in [r for t in docx.Document(F + 'f1673a066630.docx').tables for r in t.rows]:
    c = [x.text.strip() for x in r.cells]; m = re.search(r'(3\d\.\d+),\s*(-10\d\.\d+)', ' '.join(c))
    if m: P('demingnm', c[1] + m[1], float(m[1]), float(m[2]), R('City of Deming NM', c[1]))
rows = list(openpyxl.load_workbook(F + '9b79176ce283.xlsx', data_only=True).worksheets[0].iter_rows(values_only=True)); h = [str(x) for x in rows[0]]
print(h)
for r in rows[1:]:
    d = dict(zip(h, r)); lo, la = d.get('x', None), d.get('y', None)
    if lo is None: q = [v for v in r if re.fullmatch(r'-?\d+\.\d{5,}', str(v))]; lo, la = (q + [None, None])[:2]
    if la is None or not (42.3 < float(la) < 42.45): continue
    t = str(d.get('Type of Rack') or ''); own = str(d.get('Owner') or '')
    if 'Seasonal' in t: continue
    P('cambridgema', str(r[0]), float(la), float(lo), {k: v for k, v in rack('City of Cambridge MA bike rack census 2025 (records reply), Dec 2026', 'Bike rack', access='customers' if re.search('private', own, re.I) else None).items() if v})
def G(city, key, src, L, f=R, mk=8):
    for q, n in L: geo(q, city, key, f(src, n), mk)
G('Acton, MA', 'actonma', 'Town of Acton MA', [('472 Main Street', 'Town Hall'), ('486 Main Street', 'Memorial Library'), ('21 Windsor Avenue', "West Acton Citizen's Library"), ('256 Central Street', 'Fire Station 3'), ('4 Central Street', 'South Acton commuter lot')])
G('Palos Heights, IL', 'palosheightsil', 'City of Palos Heights IL', [('7607 W College Dr', 'City Hall'), ('7402 Lake Katherine Dr', 'Lake Katherine'), ('12217 S Harlem Ave', 'Municipal parking lot'), ('6601 W 127th St', 'Orchards Park')])
G('Lynn, MA', 'lynnma', 'City of Lynn MA', [('650 Chestnut St', 'Flax Pond'), ('30 Circuit Ave', 'High Rock Tower'), ('186 Holyoke St', 'Hood Playground'), ('41 Northern Ave', 'Northern Ave Playground'), ('59 Warren St', 'Warren St Playground'), ('80 Williams Ave', 'Williams Ave')])
G('Pocatello, ID', 'pocatelloid', 'City of Pocatello ID', [('Zoo Idaho', 'Zoo Idaho'), ('S 4th Ave and Fredregill Rd', 'Ross Park'), ('Centennial Park', 'Centennial Park'), ('5501 Bannock Hwy', 'Bannock Highway'), ('City Creek Trailhead', 'Lower City Creek Trailhead')], S)
G('Statesville, NC', 'statesvillenc', 'City of Statesville NC', [(p, p) for p in ('Caldwell Park', 'Garfield Park', 'Harris Park', 'Kimbrough Park', 'Martin Luther King Jr Park', 'Statesville Park', 'Statesville Soccer Complex')])
G('Statesville, NC', 'statesvillenc', 'City of Statesville NC', [('310 Signal Hill Dr', '310 Signal Hill Dr')], S)
G('Hanahan, SC', 'hanahansc', 'City of Hanahan SC', [('Hanahan Recreation Complex', 'Hanahan Recreation Complex'), ('Hawks Nest Park', 'Hawks Nest Park'), ('Yeamans Hall Gym', 'Yeamans Hall Gym'), ('Creekside Park', 'Creekside Park')])
G('Rockland, MA', 'rocklandma', 'Town of Rockland MA', [('52 MacKinlay Way', 'High School'), ('100 Taunton Ave', 'Middle School'), ('30 Duffy Way', 'Phelps School'), ('317 Plain Street', 'Senior Center')])
G('Menlo Park, CA', 'menloparkca', 'City of Menlo Park CA', [], S)
P('menloparkca', 'fixlib', 37.453788, -122.179375, S('City of Menlo Park CA', 'Menlo Park Library')); P('menloparkca', 'fixpool', 37.452941, -122.174999, S('City of Menlo Park CA', 'Burgess Pool'))
import collections
if d16.pts is not pts: pts += d16.pts; bad += d16.bad
print(len(pts), collections.Counter(x[3]['source'][:30] for x in pts)); print('NOT FOUND', *bad, sep='\n ')
if 'ADD' in X: print('added, dup', add_pts.add(pts, 8))
