"""30 Dec 2026, vector bike maps without coordinates inside, placed on the Census streets: Peoria IL bicycle racks map (fit 2.4 m), Madison Heights MI routes (2.5 m),
Tracy CA bikeways and downtown bike parking (2023), Fremont CA bike map (2021). Proposed lines and parking are left out.   python3 tool/maps_dec30t.py <folder> [write]"""
import sys, os
_T = os.path.dirname(os.path.abspath(__file__))
_h = open(os.path.join(_T, 'maps_dec30n.py')).read().split("\nd_ =")[0]
exec(_h)
P_ = sys.argv[1] + 'nr2/pdf/'
from collections import Counter
def aff(M): M = np.array(M); return lambda x, y: tuple(float(v) for v in np.array([x, y, 1]) @ M)
if 'peoria' in sys.argv or len([a for a in sys.argv if a in ('madison', 'tracy', 'fremont')]) == 0:
    f = aff([[0.00010441486383956914, -4.866449514078432e-07], [-6.354926222658756e-07, -7.942015202880828e-05], [-89.71261003930951, 40.85222428481417]])
    G_ = Counter(); D = []
    for q in pymupdf.open(P_ + 'peoria.pdf')[0].get_drawings():
        c = col(q.get('fill')); r = q['rect']
        if c and c[1] > .6 and c[0] < .45 and c[2] < .3 and 4 < r.width < 16 and 4 < r.height < 16 and not (r.x0 > 1200 and r.y0 > 2150): D.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)); G_[(c, round(r.width, 1))] += 1
    print(G_, len(D)); D = sorted(set((round(x, 1), round(y, 1)) for x, y in D)); print(len(D))
    for x, y in D: lo, la = f(x, y); point(la, lo, {'amenity': 'bicycle_parking', 'bicycle_parking': 'stands', 'name': 'Bike rack', 'operator': 'City of Peoria', 'access': 'yes', 'source': 'City of Peoria IL bicycle racks map (records release COP-2026-11720), Dec 2026'})
    addpts()
if 'madison' in sys.argv or len(sys.argv) < 4:
    f = aff([[7.029762252327812e-05, 1.3139217500974187e-06], [1.7402012666936876e-06, -5.200190410800129e-05], [-83.13801161199008, 42.53695673836152]])
    R = vec(P_ + 'madisonheights.pdf', 0, lambda c, w, d, r, t: ('Madison Heights bike route', 'Shared lane (sharrows)') if c == (1.0, .67, 0.0) and w > 7 and not (r.x1 < 200 and 640 < r.y0 < 860) else None, f)
    go('madison_heights_mi', 'City of Madison Heights MI non-motorized transportation map, 2025 (records reply)', R)
if 'tracy' in sys.argv or len(sys.argv) < 4:
    BX = (-121.52, 37.66, -121.36, 37.78)
    f = fitcp(BX, [((276, 204), '%Grant Line Rd', '%Corral Hollow Rd'), ((274, 350), '%11th St', '%Corral Hollow Rd'), ((417.5, 635), '%Valpico Rd', '%Tracy Blvd'), ((490, 206), '%Grant Line Rd', '%Holly Dr'), ((92, 350), '%11th St', '%Lammers Rd'), ((418, 494), '%Schulte Rd', '%Tracy Blvd'), ((275, 632), '%Valpico Rd', '%Corral Hollow Rd'), ((418, 778), '%Linne Rd', '%Tracy Blvd')])
    TC = {(.39, .3, .63): ('Tracy bike lane', 'Bike lane'), (.97, .59, .13): ('Tracy bike route', RT), (.86, .22, .3): ('Tracy multi-use path', MU)}
    R = vec(P_ + 'tracy.pdf', 0, lambda c, w, d, r, t: TC.get(c) if w == 4.29 and not (r.y0 > 830 and r.x0 > 420) and r.y1 < 990 else None, f)
    go('tracy_ca', 'City of Tracy CA bikeways map, April 2023 (records release 26-1529, Dec 2026)', R, False)
    f2 = fitcp(BX, [((632 / 1.2, 590 / 1.2), '%10th St', '%Central Ave'), ((625 / 1.2, 447 / 1.2), '%9th St', '%Central Ave'), ((825 / 1.2, 590 / 1.2), '%10th St', 'B St'), ((963 / 1.2, 590 / 1.2), '%10th St', 'A St'), ((712 / 1.2, 444 / 1.2), '%9th St', 'C St'), ((612 / 1.2, 225 / 1.2), '%7th St', '%Central Ave')])
    I_ = []
    for q in pymupdf.open(P_ + 'tracy.pdf')[1].get_drawings():   # one bicycle figure is many small green shapes
        r = q['rect']
        if q['type'] == 'f' and col(q.get('fill')) == (.07, .62, .35) and 320 < r.x0 < 835 and 20 < r.y0 < 590 and not (r.x0 > 780 and r.y0 < 90):
            x, y = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
            for g in I_:
                if any(abs(x - a) < 9 and abs(y - b) < 9 for a, b in g): g.append((x, y)); break
            else: I_.append([(x, y)])
    I_ = [g for g in I_ if len(g) > 20]; print('downtown figures', len(I_), [len(g) for g in I_])
    for g in I_:
        lo, la = f2(np.mean([min(p[0] for p in g), max(p[0] for p in g)]), min(p[1] for p in g) + 1)   # the page is printed upside down: the point of the figure is at the top
        point(la, lo, {'amenity': 'bicycle_parking', 'bicycle_parking': 'stands', 'name': 'Bike rack, downtown Tracy', 'operator': 'City of Tracy', 'access': 'yes', 'source': 'City of Tracy CA bikeways map, downtown bike parking, April 2023 (records release 26-1529), Dec 2026'})
    addpts()
    c1, c2 = cross((-121.60, 37.66, -121.48, 37.78), '%Schulte Rd', '%Hansen Rd'), cross((-121.60, 37.66, -121.48, 37.78), '%Promontory%', '%Hansen Rd')   # two crossings give the place, the scale and the turn
    k = math.cos(math.radians(37.72)); p1, p2 = complex(238 / 1.2, -1050 / 1.2), complex(238 / 1.2, -905 / 1.2); g1, g2 = complex(c1[0] * k, c1[1]), complex(c2[0] * k, c2[1]); m_ = (g2 - g1) / (p2 - p1)
    f3 = lambda x, y: (lambda w: (w.real / k, w.imag))(g1 + m_ * (complex(x, -y) - p1))
    R = vec(P_ + 'tracy.pdf', 1, lambda c, w, d, r, t: ('Schulte Bike Path', MU) if c == (.86, .22, .3) and r.x1 < 275 and 640 < r.y0 < 885 else None, f3)
    print([[round(v, 4) for v in x[2][0] + x[2][-1]] for x in R]); go('tracy_ca_schulte', 'City of Tracy CA bikeways map, April 2023 (records release 26-1529, Dec 2026)', R, False)
if 'fremont' in sys.argv or len(sys.argv) < 4:
    f = aff([[0.00012140536809386369, 1.5310973790282932e-06], [1.943136115136352e-06, -9.661890006723757e-05], [-122.14579791294265, 37.610090396291284]])
    def want(c, w, d, r, t):
        if r.x0 < 365 or r.x1 > 2108 or r.y0 < 118 or r.y1 > 1692 or (r.x0 < 690 and r.y0 > 1115): return None
        if c == (.44, .66, .25): return ('Fremont multi-use trail', MU) if d.startswith('[ 0 3.96') else ('Fremont bike route', RT) if w == 1.49 else ('Fremont bike lane', 'Bike lane') if w == 2.97 else ('Fremont buffered bike lane', 'Buffered bike lane') if w == 4.95 else None
        if c == (.15, .3, .06) and w == 6.93: return 'Fremont separated bikeway', 'Protected bike lane'
    R = vec(P_ + 'fremont.pdf', 0, want, f)
    go('fremont_ca', 'City of Fremont CA bike map 2021 (records release 26-4060, Dec 2026)', R, False)
