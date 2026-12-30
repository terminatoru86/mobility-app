"""30 Dec 2026: Wheaton IL bike route map 2026, Bondurant IA parks and trails map (Jan 2025) + bike amenities, Mt. Pleasant MI signed routes (Nov 2026).
Read from the maps in the replies, laid over Census street crossings; what the app has already is skipped.   python3 tool/maps_dec30k.py <folder of linked_layers> [fit|write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30j.py')).read().split("\ns_ = 72")[0]
exec(_h)
A = '/home/claude/n1/'; U = ''
# Wheaton IL
a = lambda x, y: (30 + x / 3, 95 + y / 3); b = lambda x, y: (400 + x / 3, 95 + y / 3); w = lambda x, y: (x / 1.2255, y / 1.2255)
f = fitcp((-88.17, 41.81, -88.05, 41.90), [(b(209, 139), '%Main St', '%Geneva Rd'), (b(630, 130), '%President St', '%Geneva Rd'), (b(213, 700), '%Main St', '%Harrison Ave'), (b(633, 688), '%President St', '%Harrison Ave'), (b(636, 1250), '%President St', '%Roosevelt Rd'), (b(77, 826), '%West St', '%Franklin St'),
    (b(636, 1393), '%President St', '%Elm St'), (b(304, 697), '%Scott St', '%Harrison Ave'), (a(480, 157), '%Pleasant Hill Rd', '%Geneva Rd'), (a(195, 687), '%County Farm Rd', '%Jewell Rd'), (a(297, 1308), '%County Farm Rd', '%Roosevelt Rd'), (w(863, 684), '%Lorraine Rd', '%Elm St'), (w(838, 1087), '%Briarcliffe Blvd', '%Butterfield Rd')])
WC = {(.4, .18, .57): RT, (.5, 1., .01): RT}
R1 = vec('/mnt/user-data/uploads/Downloads/Wheaton Bike Map 2026.pdf', 0, lambda c, k, d, r, t: ('', WC[c]) if t == 's' and c in WC and k > 1.5 and r.y0 < 1080 else None, f)
WP = [('bicycle_repair_station', 'Bike repair station, Wheaton Public Library', b(312, 966)), ('bicycle_repair_station', 'Bike repair station, Downtown Wheaton', b(189, 1084)), ('bicycle_parking', 'Downtown Bike Shelter, Main St', b(188, 1041))]
print([(n, [round(v, 5) for v in f(*p)]) for _, n, p in WP])
# Bondurant IA
g = fitcp((-93.52, 41.66, -93.42, 41.73), [((275, 602), '%Franklin St%', '%2nd St NW'), ((865, 602), '%Garfield St%', '%2nd St%'), ((904, 482), '%Grant St N', '%5th St%'), ((992, 433), '%Lincoln St%', '%6th St%'), ((1455, 602), '%Pleasant St%', '%2nd St%'), ((940, 775), '%Main St%', '%3rd St SE'), ((866, 122), '%Grant St%', '%13th St%'),
    ((279, 1193), '%Franklin St%', '%15th St%'), ((862, 1193), '%Garfield St%', '%15th St%'), ((862, 1820), '%Garfield St%', '%32nd St%'), ((978, 738), '%Lincoln St%', '%2nd St SE'), ((1455, 1193), '%Pleasant St%', '%15th St%')])
BO = lambda c, k, d, r, t: ('', MU) if t == 's' and c and c[0] > .9 and .2 < c[1] < .5 and c[2] < .2 and d.startswith('[]') and not (r.x0 > 1480 and r.y0 > 900) else None
R2 = vec(A + 'a59/parks_trails_map_2 (1).pdf', 0, BO, g)
h = fitcp((-93.50, 41.68, -93.42, 41.72), [((780, 558), '%Grant St%', '%2nd St%'), ((1547, 558), '%Pleasant St%', '%2nd St%'), ((888, 747), '%Lincoln St%', '%2nd St SE'), ((834, 797), '%Main St%', '%3rd St SE'), ((888, 797), '%Lincoln St%', '%3rd St SE'), ((834, 747), '%Main St%', '%2nd St SE'), ((912, 443), '%Lincoln St%', '%4th St NE'), ((1145, 797), '%Washington Ave%', '%3rd St SE')])
BP = [('Bike rack, Eagle Park', (466, 544)), ('Bike rack, Renaud Ridge Park', (647, 445)), ('Bike rack, 1st St and Main St', (808, 623)), ('Bike rack, Lake Petocka', (1648, 428)), ('Bike rack, Pleasant St SE', (1721, 878))]
for n, p in BP + [('repair', (808, 677))]: print(n, [round(v, 5) for v in h(*p)])
# Nantucket MA: downtown racks 2019 (map frame = the PDF's geographic frame) and town racks of the 2026 paths map
nx = lambda x, y: (-70.10137 + (x - 43 * .816) / ((1456 - 43) * .816) * .00630, 41.28584 - (y - 15 * .816) / ((954 - 15) * .816) * .00317)
ND = []; 
for c, col_, sz, fo, bb in json.load(open(A + 'nan.json')):
    x, y = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    if col_ == 0xffff00 or x > 1045 and y < 180: continue
    ND.append((*nx(x, y), {0xff0000: 'bollard', 0xff00: 'grid', 0xc5ff: 'triangular', 0xffaa00: 'U-loop'}[col_]))
CL = []
for lo, la, k in ND:
    for q in CL:
        if q[2] == k and math.hypot((q[0] - lo) * .751, q[1] - la) * 111000 < 14: q[3].append((lo, la)); break
    else: CL.append([lo, la, k, [(lo, la)]])
print('Nantucket downtown', len(ND), 'racks in', len(CL), 'groups')
t_ = lambda x, y: (x / 1.185, y / 1.185)
n = fitcp((-70.12, 41.27, -70.08, 41.31), [(t_(230, 893), '%Bathing Beach Rd', '%North Beach St'), (t_(538, 1057), '%North Beach St', '%Easton St'), (t_(445, 1117), '%Cliff Rd', '%Easton St'), (t_(512, 1238), '%Broad St', '%Centre St'), (t_(585, 1318), '%Main St', '%Centre St'), (t_(412, 1340), '%India St', '%Gardner St'),
    (t_(455, 1465), '%Main St', '%Gardner St'), (t_(486, 1433), '%Main St', '%Pleasant St'), (t_(630, 1172), '%Broad St', '%Easy St'), (t_(830, 1437), '%Washington St', '%Francis St'), (t_(573, 1328), '%Main St', '%Fair St'), (t_(594, 1312), '%Main St', '%Orange St'), (t_(538, 1262), '%Centre St', '%Hussey St')], 40)
NT = [('Jetties Beach', (167.6, 603.7)), ('Jetties Beach tennis courts', (174.2, 664.5)), ('Charles Street Beach access', (259.9, 671)), ('Steps Beach', (43.8, 718.5)), ('Brant Point Beach', (669.3, 761.8)), ("Children's Beach", (483.2, 923.3)), ('Town Parking Lot, Washington St', (618.6, 1167)), ('Francis Street Beach', (719.5, 1215.7))]
for m, p in NT: print(m, [round(v, 5) for v in n(*p)])
# Park Falls WI
X = [((447, 275), -90.45416, 45.95023), ((765, 514), -90.43913, 45.94147), ((483, 827), -90.45246, 45.93149), ((140, 1080), -90.4682, 45.92339), ((1053, 652), -90.4264, 45.93706), ((499, 1100), -90.45176, 45.92272), ((385, 450), -90.45657, 45.94349)]
M = np.c_[[q[0] for q in X], np.ones(len(X))]; sx = np.linalg.lstsq(M, [q[1] for q in X], rcond=None)[0]; sy = np.linalg.lstsq(M, [q[2] for q in X], rcond=None)[0]
pf = lambda x, y: (float(sx @ (x, y, 1)), float(sy @ (x, y, 1)))
print('Park Falls', [round(math.hypot((pf(*q[0])[0] - q[1]) * .695, pf(*q[0])[1] - q[2]) * 111000) for q in X])
PF = [('Chequamegon High School and Park Falls Elementary', (399, 280)), ('Park Falls Athletic Complex, north', (497, 484)), ('Park Falls Athletic Complex, west', (470, 533)), ('Hines Park', (792, 520)), ('downtown Park Falls', (521, 728)), ('Tuscobia Trailhead County Park', (326, 859)), ('YMCA', (476, 877))]
for m, p in PF: print(m, [round(v, 5) for v in pf(*p)])
# Mt. Pleasant MI signed neighborhood connector routes (map of 23 Nov 2026), corners read at 1.5x
mp = fitcp((-84.81, 43.555, -84.73, 43.64), [((676, 540), '%Mission St', '%Pickard%'), ((676, 903), '%Mission St', '%High St'), ((678, 1266), '%Mission St', '%Broomfield%'), ((313, 540), '%Crawford%', '%Pickard%'), ((318, 1266), '%Crawford%', '%Broomfield%'), ((1040, 1265), '%Isabella%', '%Broomfield%'), ((1033, 545), '%Isabella%', '%Pickard%'), ((599, 721), '%Fancher%', '%Broadway%')])
MPR = [[(672, 333), (601, 333), (602, 402), (597, 427), (598, 744)], [(828, 185), (824, 234), (728, 332), (728, 356), (678, 356)], [(434, 652), (514, 652), (514, 608), (828, 608), (828, 631), (940, 631)], [(761, 537), (761, 565), (768, 575), (764, 903), (756, 910), (755, 947), (722, 947), (722, 993)],
    [(414, 721), (452, 721), (452, 846), (717, 846), (722, 828), (735, 822), (764, 822)], [(429, 748), (429, 776)], [(660, 993), (955, 993), (985, 989), (1041, 989)], [(560, 990), (560, 1086)], [(361, 900), (362, 1178), (389, 1178)], [(951, 1080), (951, 1118), (945, 1140), (903, 1190), (899, 1204), (899, 1265)]]
R3 = [('', RT, [mp(*p) for p in l]) for l in MPR]
# Bondurant trails: colour traced (solid lines only; the dashed ones were to be built in 2025)
pm = pymupdf.open(A + 'a59/parks_trails_map_2 (1).pdf')[0].get_pixmap(matrix=pymupdf.Matrix(1.5, 1.5)); im = np.frombuffer(pm.samples, 'u1').reshape(pm.h, pm.w, pm.n)[:, :, :3]
R2 = [('', MU, ll(lambda x, y: g(x / 1.5, y / 1.5), l)) for l in trace(im, (255, 85, 0), 45, [(0, 1290, 585, 1500), (2250, 1370, 3240, 3240), (380, 890, 420, 900), (400, 880, 660, 905), (1400, 880, 1790, 1010), (2170, 1020, 2300, 1160), (2300, 960, 2400, 1160)], 40)]
print('Bondurant', len(R2), round(sum(km(r[2]) for r in R2), 1), 'km')
if 'fit' in sys.argv: sys.exit()
S = 'City of Wheaton IL Bike Route Map 2026, records reply, Dec 2026'
def pt_(kind, name, op, src, lo, la, **k): point(la, lo, {'amenity': kind, **({'bicycle_parking': 'stands'} if kind == 'bicycle_parking' else {}), 'name': name, 'operator': op, 'access': 'yes', 'source': src, **k})
MAPN = {'note': 'Read from the map sent by the office; position accurate to about 20 m'}
for k_, n_, p in WP: pt_(k_, n_, 'City of Wheaton', S, *f(*p), **MAPN)
S = 'City of Bondurant IA records reply (bike amenities map), Dec 2026'
for n_, p in BP: pt_('bicycle_parking', n_.replace('1st St and Main St', 'Bondurant Regional Trailhead (Depot)'), 'City of Bondurant', S, *h(*p), **MAPN)
pt_('bicycle_repair_station', 'Bike repair station, 1st St and Main St', 'City of Bondurant', S, *h(808, 677), **MAPN)
S = 'Town of Nantucket MA records reply (Downtown Bike Parking map, NP&EDC, 2019), Dec 2026'
for lo, la, k_, G_ in CL: pt_('bicycle_parking', 'Bike racks, downtown Nantucket' if len(G_) > 1 else 'Bike rack, downtown Nantucket', 'Town of Nantucket', S, sum(q[0] for q in G_) / len(G_), sum(q[1] for q in G_) / len(G_), description=f'{len(G_)} {k_} rack' + 's' * (len(G_) > 1))
S = 'Town of Nantucket MA records reply (Nantucket Multi-Use Paths map, June 2026), Dec 2026'
for n_, p in NT: pt_('bicycle_parking', 'Bike rack, ' + n_, 'Town of Nantucket', S, *n(*p), **MAPN)
for n_, la, lo in [('Dionis Beach', 41.29401, -70.15363), ('Nobadeer Beach', 41.24483, -70.07777), ('Tom Nevers Field', 41.24082, -70.00681), ('Sconset Market Park', 41.26197, -69.96434)]: pt_('bicycle_parking', 'Bike rack, ' + n_, 'Town of Nantucket', S, lo, la, note='Named by the Town; placed at the center of the site')
S = 'City of Park Falls WI records reply (bike rack map), Dec 2026'
for n_, p in PF: pt_('bicycle_parking', 'Bike rack, ' + n_, 'City of Park Falls', S, *pf(*p), note='Read from the map sent by the office; position accurate to about 50 m')
S = 'City of Empire MN records reply (bike rack map), Dec 2026'
pt_('bicycle_parking', 'Bike racks, Town Hall Park', 'City of Empire', S, -93.13337, 44.66376, description='2 racks beside the tennis courts')
pt_('bicycle_parking', 'Bike rack, Stelzel Fields', 'City of Empire', S, -93.13494, 44.67064, note='Placed at the center of the park; the rack is by the playground at the parking lot')
S = 'City of Eldridge IA records reply, Dec 2026'
pt_('bicycle_parking', 'Bike racks, Sheridan Meadows Park', 'City of Eldridge', S, -90.58095, 41.66378, note='Placed at the center of the park'); pt_('bicycle_repair_station', 'Bike repair station, Sheridan Meadows Park', 'City of Eldridge', S, -90.58085, 41.66386, note='Placed at the center of the park')
for _, r in gpd.read_file(A + 'City of Montrose Bike Racks/Bike_Racks.shp').to_crs(4326).iterrows(): rack(r.geometry.y, r.geometry.x, 'Bike rack', 'City of Montrose', 'City of Montrose CO records reply (GIS), Dec 2026')
addpts()
go('wheaton_il', 'City of Wheaton IL Bike Route Map 2026 (routes rated excellent or good)', R1, True)
go('mt_pleasant_mi', 'City of Mt. Pleasant MI, signed neighborhood connector bike routes (Nov 2026)', R3, True)
go('bondurant_ia', 'City of Bondurant IA parks and trails map (Jan 2025)', R2, True)
