"""22 Dec 2026 (night): Byron MN, Grand Haven Township MI, Medford MN maps; Dover OH signed urban path (perspective fit on street corners); Warrensburg MO signed bike routes built from the streets named on its brochure."""
import sys, json
if len(sys.argv) < 2: sys.argv.append('x')
from replies_dec22 import *
from replies_dec21 import geo2, P, pts, bad
from shapely.geometry import LineString, Point, MultiLineString
from shapely.ops import unary_union, linemerge, substring
T = json.load(open('/mnt/user-data/uploads/Downloads/mob_tiger6.json')); DEC = ', Dec 2026'
def st(k, pat): return unary_union([LineString(q) for l, n, p in T[k] if l != 'Rail' and n and re.search(pat, n) for q in p if len(q) > 1])
def pt(k, s):
    a, b = s; A, B = st(k, a), st(k, b); i = A.intersection(B)
    if i.is_empty:
        from shapely.ops import nearest_points
        p, q = nearest_points(A, B); d = p.distance(q) * 1e5
        print('   gap', s, round(d), 'm'); return p if d < 80 else None
    return i.centroid
def seg(k, road, a, b):
    """part of a street between two crossings"""
    g = st(k, road); g = linemerge(g) if g.geom_type != 'LineString' else g
    if g.geom_type != 'LineString':
        import networkx as nx
        G = nx.Graph()
        for q in unary_union(g).geoms:
            c = [(round(x, 6), round(y, 6)) for x, y in q.coords]; G.add_edge(c[0], c[-1], weight=q.length, c=c)
        near = lambda p: min(G.nodes, key=lambda n: math.hypot(n[0] - p.x, n[1] - p.y))
        u, v = near(a), near(b)
        if not nx.has_path(G, u, v): print('   no path', road); return None
        o = nx.shortest_path(G, u, v, weight='weight'); C = []
        for m, n in zip(o, o[1:]):
            c = G[m][n]['c']; C += c if c[0] == m else c[::-1]
        if len(C) < 2: return None
        g = LineString(C)
    x, y = sorted((g.project(a), g.project(b))); return substring(g, x, y)
WB = [('Gay St', r'^[EW] Gay St', ('Warren St', 'Gay St'), ('Ridgeview Dr', 'Gay St')), ('Holden St', 'Holden St', ('Holden St', 'Russell Ave'), ('Holden St', 'Hale Lake Rd')), ('Russell Ave', 'Russell Ave', ('Holden St', 'Russell Ave'), ('Burkarth', 'Russell Ave')),
      ('Burkarth Rd', 'Burkarth', ('Burkarth', 'Russell Ave'), ('Burkarth', 'Gay St')), ('Mitchell St', 'Mitchell St', ('Mitchell St', 'Gay St'), ('Mitchell St', 'Hale Lake Rd')), ('Ridgeview Dr', 'Ridgeview Dr', ('Ridgeview Dr', 'Gay St'), ('Ridgeview Dr', 'Hale Lake Rd')),
      ('Hale Lake Rd', 'Hale Lake Rd', ('Holden St', 'Hale Lake Rd'), ('Mitchell St', 'Hale Lake Rd')), ('Warren St', 'Warren St', ('Warren St', 'Gay St'), ('Warren St', 'South St'))]
def warrensburg():
    R = []
    for n, pat, a, b in WB:
        a, b = pt('wb', a), pt('wb', b)
        s = a and b and seg('wb', pat, a, b)
        print(n, s and round(s.length * 100, 2), a and a.coords[0], b and b.coords[0])
        if s is not None and s and s.length > .0015: R.append((f'Warrensburg bike route - {n}', 'Signed bike route', s))
    return R
def dover():
    p = json.load(open('/tmp/mf/dv_fit.json')); K0 = 111320 * math.cos(math.radians(40.525)); O = []
    for x, y in ((500, 1130), (428, 1092), (435, 1078), (325, 968), (508, 806), (480, 772), (342, 502), (293, 521), (267, 473), (315, 452), (156, 147), (228, 118), (210, 78), (232, 68), (385, 48), (405, 120), (422, 116), (519, 289), (464, 313), (560, 490), (647, 648), (832, 816), (783, 861), (962, 1018)):
        u, v = (x + 780 - 1400) / 1000, (1700 - y - 580) / 1000; w = 1 + p[6] * u + p[7] * v
        O.append((-81.475 + (p[0] * u + p[1] * v + p[2]) / w * 1000 / K0, 40.525 + (p[3] * u + p[4] * v + p[5]) / w * 1000 / 111030))
    return [('Dover Urban Bike Path', 'Signed bike route', LineString(O))]
if __name__ == '__main__':
    from replies_dec22e import km
    M = {'by': ('byron_mn', 'Byron', 'City of Byron MN'), 'gh': ('grand_haven_twp_mi', 'Grand Haven Township', 'Grand Haven Charter Township MI'), 'md': ('medford_mn', 'Medford', 'City of Medford MN')}
    L = 'LINES' in sys.argv
    for k, (f, n, who) in M.items():
        rows = [(f'{n} {lab.lower()}' if lab != 'Loop' else 'Byron trail loops', lab if lab != 'Loop' else 'Signed bike route', LineString(l)) for lab, ls in json.load(open(f'/tmp/mf/{k}.json'))['lines'].items() for l in ls if km(l) > .1]
        print(k, len(rows), round(sum(km(list(r[2].coords)) for r in rows), 1))
        if L: dump(f + '.json', f.replace('_', ''), rows, f'{who} records reply (map, georeferenced to streets)' + DEC)
    d = dover(); print('dover km', km(list(d[0][2].coords)), '(city says 4.41 mi = 7.1 km)'); w = warrensburg()
    if L: dump('dover_oh.json', 'doveroh', d, 'City of Dover OH records reply (map, georeferenced to streets)' + DEC); dump('warrensburg_mo.json', 'warrensburgmo', w, 'City of Warrensburg MO records reply (bike route brochure, streets named on the map)' + DEC)
    S = 'City of Warrensburg MO records reply (address given by email)' + DEC
    geo2('428 E Mill St', 'Warrensburg, MO', 'warrensburgmo', rack(S, 'Bike rack - Nassif Aquatic Center')); geo2('445 E Gay St', 'Warrensburg, MO', 'warrensburgmo', rack(S, 'Bike rack - Warrensburg Community Center'))
    print('points', len(pts), 'bad', bad)
    if 'ADD' in sys.argv: print('added, dup', add_pts.add(pts, 8))
