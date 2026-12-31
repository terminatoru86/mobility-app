"""30 Dec 2026: Winter Park FL Transportation Master Plan 2023 (map 8, existing bike lanes, sharrows, signed routes, shared path) and Montebello CA existing bike lanes map.
The drawn stretches are short and follow named streets, so each one is taken from the Census street between the two crossings where the drawing starts and ends.
python3 tool/maps_dec30x.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30n.py')).read().split("\nd_ =")[0]
exec(_h)
import shapely
from shapely.ops import linemerge, unary_union
def cut(b, st, a, z, tol=130):
    """the street st between crossing a and crossing z (street name or lon,lat)"""
    P = [v if isinstance(v, tuple) else cross(b, st, v) for v in (a, z)]
    if None in P: print('no crossing', st, a, z, P); return None
    L = [l for g in roads(b, st) for l in getattr(g, 'geoms', [g])]
    import networkx as nx
    G_ = nx.Graph(); K_ = lambda p: (round(p[0], 5), round(p[1], 5))
    for l in L:
        c = list(l.coords)
        for u, v in zip(c[:-1], c[1:]): G_.add_edge(K_(u), K_(v), weight=hv(u[1], u[0], v[1], v[0]))
    near = lambda p: min(G_.nodes, key=lambda n: hv(p[1], p[0], n[1], n[0]))
    s, t = near(P[0]), near(P[1])
    if not nx.has_path(G_, s, t):   # small breaks between the Census pieces
        N = list(G_.nodes); C = [list(c) for c in nx.connected_components(G_)]
        for i in range(len(C)):
            for j in range(i):
                d, u, v = min((hv(u[1], u[0], v[1], v[0]), u, v) for u in C[i] for v in C[j])
                if d < tol: G_.add_edge(u, v, weight=d)
    if not nx.has_path(G_, s, t): print('broken', st, a, z); return None
    p = nx.shortest_path(G_, s, t, weight='weight'); print(st, a, z, round(sum(hv(u[1], u[0], v[1], v[0]) for u, v in zip(p[:-1], p[1:])) / 1000, 2), 'km', [round(hv(q[1], q[0], n[1], n[0])) for q, n in zip(P, (s, t))]); return p
def run(fn, src, b, J):
    R = []
    for n, t, st, a, z in J:
        l = cut(b, st, a, z)
        if l: R.append((n, t, l))
    go(fn, src, R)
BL = 'Bike lane'; SL = 'Shared lane markings'; b = (-81.41, 28.54, -81.29, 28.65)
run('winter_park_fl', 'City of Winter Park FL Transportation Master Plan 2023, map 8 (records release), Dec 2026', b, [
    ('Lee Rd', BL, '%Lee Rd', '%Wymore Rd', '%Lewis Dr'), ('Fairbanks Ave', BL, '%Fairbanks Ave', '%Formosa Ave', '%Orlando Ave'), ('Lakemont Ave', BL, '%Lakemont Ave', '%Glenridge Way', '%Whitehall Dr'),
    ('Lakemont Ave', BL, '%Lakemont Ave', '%Whitehall Dr', '%Loch Berry Rd'), ('Glenridge Way', BL, '%Glenridge Way', '%Winter Park Rd', '%Lakemont Ave'), ('Palmer Ave', SL, '%Palmer Ave', '%Park Ave', '%Lakemont Ave'),
    ('Denning Dr Path', MU, '%Denning Dr', '%Webster Ave', '%Minnesota Ave'), ('Brookshire Ave', BL, '%Brookshire Ave', '%Lakemont Ave', '%Greene Dr'), ('General Rees Ave', BL, '%General Rees Ave', '%Glenridge Way', '%Corrine Dr')])
b = (-118.14, 33.97, -118.05, 34.05)
run('montebello_ca', 'City of Montebello CA existing bike lanes map (records release), Dec 2026', b, [
    ('Montebello Blvd', BL, '%Montebello Blvd', '%Lincoln Ave', '%Paramount Blvd'), ('Avenida De La Merced', BL, '%Merced', '%Montebello Blvd', '%Poplar Ave')])
AV = lambda a, c: '%' + a + '%'
LM = 'Kings County CA Regional Active Transportation Plan, Sept 2025 (records release), Dec 2026'
b = (-120.16, 35.98, -120.10, 36.03)
run('avenal_ca', LM, b, [('San Joaquin St', BL, '%Joaquin%', '%Laneva%', '%Skyline Blvd'), ('First Ave', BL, AV('1st','First'), '%Joaquin%', '%Mariposa St'), ('Seventh Ave', BL, AV('7th','Seventh'), '%Joaquin%', '%Laneva%'), ('Fifth Ave', RT, AV('5th','Fifth'), '%Fresno St', '%Merced St')])
b = (-119.84, 36.27, -119.75, 36.33)
run('lemoore_ca', LM, b, [('Hanford Armona Rd', BL, '%Hanford Armona Rd', '%Liberty Dr', '%17th Ave'), ('Liberty Dr', BL, '%Liberty Dr', '%Hanford Armona Rd', '%Cinnamon Dr'), ('Lemoore Ave', BL, '%Lemoore Ave', '%Glendale Ave', '%Hanford Armona Rd'), ('18th Ave', RT, '%18th Ave', '%Lacey Blvd', '%Glendale Ave'),
    ('Fox St', BL, '%Fox St', '%Hanford Armona Rd', '%Cinnamon Dr'), ('D St', RT, '%D St', '%Lemoore Ave', '%Bush St')])
b = (-122.16, 37.44, -122.11, 37.49)
run('east_palo_alto_ca', 'City of East Palo Alto CA Bicycle Transportation Plan 2017, table 2, existing bikeways (records release), Dec 2026', b, [('Bay Rd', BL, '%Bay Rd', '%Addison Ave', '%Clarke Ave'), ('University Ave', BL, '%University Ave', '%Donohoe St', '%Purdue Ave'), ('Willow Rd', BL, '%Willow Rd', '%Newbridge St', '%Bayshore%'),
    ('Woodland Ave', RT, '%Woodland Ave', '%University Ave', '%Manhattan Ave'), ('Manhattan Ave', RT, '%Manhattan Ave', '%Woodland Ave', '%Bayshore Rd'), ('W Bayshore Rd', RT, '%Bayshore Rd', '%Manhattan Ave', '%Euclid Ave')])
b = (-121.62, 38.98, -121.48, 39.16)
run('yuba_county_ca', 'Yuba County CA Bikeway Master Plan, existing bikeways, 2012 (records release), Dec 2026', b, [('N Beale Rd', BL, '%Beale Rd', '%Feather River Blvd', '%Griffith Ave'), ('Feather River Blvd', BL, '%Feather River Blvd', '%Beale Rd', '%Alicia Ave'), ('Arboga Rd', BL, '%Arboga Rd', '%McGowan Pkwy', '%Ella Ave'),
    ('Lindhurst Ave', BL, '%Lindhurst Ave', '%Beale Rd', '%Erle Rd'), ('Olivehurst Ave', BL, '%Olivehurst Ave', '7th Ave', '%McGowan Pkwy'), ('River Oaks Blvd', BL, '%River Oaks Blvd', '%Plumas Lake Blvd', '%Feather River Blvd'), ('Edgewater Cir', BL, '%Edgewater Cir', '%Erle Rd', '%Riverbank Dr'), ('Simpson Ln', BL, '%Simpson Ln', '%Davis Rd', '%Hammonton Smartville%'),
    ('Loma Rica Rd', BL, '%Loma Rica Rd', '%Smith Rd', '%Virginia Rd')])
f = lambda x, y: tuple(float(v) for v in np.array([x, y, 1]) @ np.array([[7.696860916139445e-05, 1.422149525167932e-06], [1.799187515231682e-06, -6.0634914100684444e-05], [-122.73294443047715, 38.3526060952646]]))   # fitted to the Census streets, median 3 m
CT = {(.98, .66, .09): ('Cotati and Rohnert Park bike lane', BL), (.9, .29, .29): ('Cotati and Rohnert Park bike route', RT), (.0, .55, .6): ('Cotati and Rohnert Park multi-use path', MU), (.73, .42, .8): ('Cotati and Rohnert Park separated bikeway', 'Protected bike lane')}
go('cotati_ca', 'SCTA Countywide Active Transportation Plan, City of Cotati, July 2024, existing bikeways (records release), Dec 2026', vec('/home/claude/nr2/pdf/cotati.pdf', 14, lambda c, w, d, r, t: CT.get(c) if .9 < w < 1.2 and not (r.y0 > 545 and r.x1 < 180) else None, f))
b = (-122.60, 47.17, -122.48, 47.26)
run('university_place_wa', 'City of University Place WA Comprehensive Plan, figure 6-7, November 2024, streets with bike lanes (records release R000265-121526), Dec 2026', b, [
    ('Bridgeport Way W', BL, '%Bridgeport Way%', '%19th St%', '%Cirque Dr%'), ('Grandview Dr W', BL, '%Grandview Dr%', '%19th St%', '%64th St%'), ('67th Ave W', BL, '%67th Ave%', '%Regents Blvd', '%Bridgeport Way%'),
    ('27th St W', BL, '%27th St%', '%Grandview Dr%', '%67th Ave%'), ('35th St W', BL, '%35th St%', '%Bridgeport Way%', '%67th Ave%'), ('40th St W', BL, '%40th St%', '%Olympic%', '%67th Ave%'),
    ('Cirque Dr W', BL, '%Cirque Dr%', '%Grandview Dr%', '%Orchard St%')])
