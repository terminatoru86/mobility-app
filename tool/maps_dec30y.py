"""30 Dec 2026, files released in the GovQA portals: Glendale Heights IL park paths (aerial maps V004405, drawn paths placed by the scale bar and Census street crossings),
Edmonds WA bike routes (Transportation Element GIS R003129, existing only), Yakima County WA pathways (Y039486). Left out: Edmonds downtown racks (map from the 2014 project),
Yakima "City Bike Paths 2005" and "Emphasis Routes 2002" (planning layers with short, medium and long priorities).   python3 tool/maps_dec30y.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30n.py')).read().split("\nd_ =")[0]
exec(_h)
import geopandas as gpd
GQ = '/home/claude/gq/'
def place(mpp, A, L):   # metres per pixel, anchors (px, py, lon, lat), lines in pixels
    k = 111320 * math.cos(math.radians(A[0][3])); lo = np.mean([a[2] - a[0] * mpp / k for a in A]); la = np.mean([a[3] + a[1] * mpp / 111100 for a in A])
    print('anchor error m', [round(math.hypot((lo + a[0] * mpp / k - a[2]) * k, (la - a[1] * mpp / 111100 - a[3]) * 111100)) for a in A])
    return [[(lo + x * mpp / k, la - y * mpp / 111100) for x, y in l] for l in L]
ft = .3048; X = []
def add(n, *a): X.extend((n, MU, l) for l in place(*a))
add('Heritage Park Path', 900 * ft / 496, [(965, 372, -88.073084, 41.92483), (712, 965, -88.074896, 41.921795)], [[(549, 952), (550, 915), (531, 872), (553, 785), (547, 640), (541, 495), (577, 482), (640, 512), (706, 529), (738, 515), (772, 495), (800, 432), (828, 374), (862, 369), (887, 432)], [(550, 915), (665, 916), (686, 900), (703, 829), (752, 829)]])
add('Camera Park Path', 1000 * ft / 276, [(1178, 422, -88.081395, 41.917543)], [[(609, 460), (622, 597), (686, 640), (680, 690), (689, 740), (675, 800), (676, 866), (708, 883), (803, 868), (818, 888)], [(622, 597), (525, 635), (515, 680), (467, 735), (469, 800), (472, 887), (545, 865), (676, 866)], [(752, 466), (755, 547), (805, 570), (811, 620), (735, 612), (686, 640)], [(735, 612), (730, 590), (755, 547)], [(811, 620), (792, 720), (814, 800), (803, 868)], [(905, 695), (928, 721), (1152, 721)], [(1075, 721), (1077, 785), (1015, 795), (950, 785), (957, 725)], [(1015, 795), (1009, 865)]])
add('Ollman Park Path', 400 * ft / 441, [(378, 250, -88.076153, 41.928465), (695, 290, -88.075167, 41.928295), (988, 308, -88.074177, 41.928235), (1310, 190, -88.073059, 41.928633)], [[(611, 345), (592, 547)], [(592, 547), (493, 546), (448, 680), (482, 805), (727, 924), (798, 765), (798, 590), (765, 560), (592, 547)]])
add('Siems Path', 900 * ft / 496, [(925, 290, -88.090776, 41.93511), (940, 432, -88.090724, 41.934396), (918, 590, -88.090867, 41.933623), (905, 740, -88.090913, 41.932869), (930, 940, -88.090741, 41.931916)], [[(890, 304), (735, 325), (635, 356), (521, 368), (524, 600), (533, 940), (620, 956), (712, 915), (755, 832), (850, 810), (842, 670), (705, 612), (664, 555), (672, 470), (725, 419), (835, 412), (845, 376), (905, 370), (890, 304)]])
add('Mill Pond Bike Path', 900 * ft / 496, [(95, 497, -88.10107, 41.930826), (1080, 552, -88.094454, 41.930468), (752, 535, -88.096646, 41.930623)], [[(122, 481), (280, 484), (400, 490), (500, 505), (600, 522), (720, 514), (820, 511), (960, 522), (1070, 532), (1200, 559), (1300, 578), (1420, 610), (1558, 652)]])
go('glendale_heights_il', 'Village of Glendale Heights IL park path maps (records release V004405-122926), Dec 2026', X)
def L_(d, fn):
    o = []
    for _, r in d.iterrows():
        t = fn(r)
        if t and r.geometry is not None:
            for l in ([r.geometry] if r.geometry.geom_type == 'LineString' else r.geometry.geoms): o.append((t[0], t[1], [(c[0], c[1]) for c in l.coords]))
    return o
e = gpd.read_file(GQ + 'edm/commondata/edmonds_te_update.gdb', layer='TG_Edmonds_TE_BikeRoutes_Update').to_crs(4326)
def ed(r):
    t = str(r['Type'])
    if 'Lane' in t: return '', 'Bike lane'
    if 'Sharrow' in t: return '', 'Shared lane markings'
    if 'Routes' in t: return '', RT
    if 'Trails' in t or 'MultiUse' in t: return ('Interurban Trail', MU) if 'Outside' in t and r.geometry.centroid.x > -122.345 else ('Edmonds bike path', MU) if 'Outside' not in t else None
go('edmonds_wa', 'City of Edmonds WA Transportation Element GIS, existing bike routes (records release R003129-121026), Dec 2026', L_(e, ed), True)
y = gpd.read_file(GQ + 'yak/bicycle.shp').to_crs(4326)
for _, r in y.iterrows(): print('yakima', [round(v, 3) for v in r.geometry.bounds], round(r['LENGTH'] / 5280, 1), 'mi')
go('yakima_county_wa', 'Yakima County WA pathways GIS (records release Y039486-122226), Dec 2026', L_(y, lambda r: ('Lower Yakima Valley Pathway' if r.geometry.centroid.y < 46.45 else 'Cowiche Canyon Trail' if r.geometry.bounds[2] < -120.6 else 'Yakima Greenway', MU)))
# Lake Forest CA park racks (portal release R004990-121826)
F_ = gpd.read_file(GQ + 'lf/ParkPoint_ExportFeatures.shp').to_crs(4326)
for _, r in F_.iterrows():
    if r['Status'] != 'Active': continue
    m = re.match(r'(\d+)-Loop', str(r['Size'])); t = {'amenity': 'bicycle_parking', 'bicycle_parking': 'stands', 'name': 'Bike rack, ' + str(r['Location']), 'operator': 'City of Lake Forest', 'access': 'yes', 'source': 'City of Lake Forest CA park racks GIS (records release R004990-121826), Dec 2026'}
    if m: t['description'] = m[1] + ' loops'
    point(r.geometry.y, r.geometry.x, t)
addpts()
