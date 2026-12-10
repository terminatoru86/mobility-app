"""Public-records replies read on 10 Dec 2026 (afternoon), Yahoo 'mobility' folder — locations given as text.
    python3 -I tool/replies_dec10c.py
"""
import sys, json, time, urllib.request, urllib.parse
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool')
import add_pts
import user_text_dec02_geo as G0
BOX = {'NE': (40.0, 43.1, -104.1, -95.3), 'IA': (40.3, 43.6, -96.7, -90.1), 'FL': (24.4, 31.1, -87.7, -79.9), 'NH': (42.6, 45.4, -72.6, -70.6),
       'OH': (38.4, 42.0, -84.9, -80.5), 'MD': (37.9, 39.8, -79.5, -75.0), 'MO': (35.9, 40.7, -95.8, -89.1), 'CT': (40.9, 42.1, -73.8, -71.7),
       'MI': (41.6, 48.4, -90.5, -82.1), 'MN': (43.4, 49.4, -97.3, -89.4), 'VT': (42.7, 45.1, -73.5, -71.4), 'MA': (41.2, 42.9, -73.6, -69.9)}
def geo(q):
    if G0.GC.get(q): return G0.GC[q]
    r = None
    try:
        u = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': q, 'format': 'json', 'limit': 1, 'countrycodes': 'us'})
        f = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'MOBIlity-data/1.0'}), timeout=20))
        if f: r = [float(f[0]['lat']), float(f[0]['lon']), f[0].get('display_name', '')[:80]]
        time.sleep(1.1)
    except Exception as e: print('nominatim err', q, e)
    G0.GC[q] = r; json.dump(G0.GC, open(G0.GCF, 'w'), indent=0)
    return r
P = 'bicycle_parking'
L = [  # (query, state, amenity, name, source)
 *[(a + ', Wahoo, NE 68066', 'NE', P, nm, 'City of Wahoo NE') for a, nm in [('637 North Maple Street', 'Wahoo Public Library bike rack'), ('310 North Linden Street', 'Wahoo Civic Center bike rack'), ('165 East 5th Street', 'Bike rack'), ('418 East 4th Street', 'Bike rack'), ('811 North Hackberry Street', 'Bike rack')]],
 ('604 East Avenue, Holdrege, NE 68949', 'NE', P, 'Holdrege Public Library bike rack', 'City of Holdrege NE'),
 ('1120 3rd Avenue Northwest, Waukon, IA', 'IA', P, 'Waukon Wellness Center bike rack', 'City of Waukon IA'),
 ('1013 Rossville Road, Waukon, IA', 'IA', P, 'Waukon city pool bike rack', 'City of Waukon IA'),
 ('6000 54th Avenue North, Kenneth City, FL', 'FL', P, 'Kenneth City Town Hall bike rack', 'Town of Kenneth City FL'),
 ('4600 58th Street North, Kenneth City, FL', 'FL', P, 'Community Hall / Ernst Park bike rack', 'Town of Kenneth City FL'),
 ('Belmont Public Library, Belmont, NH', 'NH', P, 'Bike rack near Belmont Public Library', 'Town of Belmont NH'),
 *[(a + ', Marysville, OH 43040', 'OH', P, 'Bike rack', 'City of Marysville OH') for a in ['109 South Main Street', '209 South Main Street', '111 East 6th Street', '510 Park Avenue', '18375 Raymond Road', '701 Mill Wood Boulevard', '401 9th Street']],
 ('5545 Warwick Place, Chevy Chase, MD 20815', 'MD', P, 'Town of Somerset pool bike rack', 'Town of Somerset MD'),
 ('4510 Cumberland Avenue, Chevy Chase, MD 20815', 'MD', P, 'Town of Somerset Town Hall bike rack', 'Town of Somerset MD'),
 ('120 North 16th Street, Bethany, MO 64424', 'MO', P, 'Central Park bike rack (4 slots)', 'City of Bethany MO'),
 ('316 8th Avenue, Wellman, IA', 'IA', P, 'Wellman library / City Hall bike rack', 'City of Wellman IA'),
 ('North Park, Wellman, Iowa', 'IA', P, 'North Park bike rack', 'City of Wellman IA'),
 ('1350 Eastern Avenue, Marengo, IA', 'IA', P, 'Lions Park bike rack', 'City of Marengo IA'),
 ('1275 Marengo Avenue, Marengo, IA', 'IA', P, 'Marengo Aquatic Center bike rack', 'City of Marengo IA'),
 ('4 Main Street, Stafford Springs, CT 06076', 'CT', P, 'Bike rack (Main Street)', 'Town of Stafford CT'),
 ('125 North Bridge Street, Bellaire, MI', 'MI', P, 'Bike rack', 'Village of Bellaire MI'),
 ('700 Washington Street, Center Point, IA', 'IA', 'bicycle_repair_station', 'Historic Train Depot bike repair station (Cedar Valley Nature Trail)', 'City of Center Point IA'),
 ('Wildflower Park, Corcoran, Minnesota', 'MN', P, 'Wildflower Park bike rack', 'City of Corcoran MN'),
 ('Heritage Park, Corcoran, Minnesota', 'MN', P, 'Heritage Park bike rack', 'City of Corcoran MN'),
 ('8200 County Road 116, Corcoran, MN', 'MN', 'motorcycle_parking', 'Corcoran City Hall motorcycle parking (north end of lot)', 'City of Corcoran MN'),
 ('567 Governor Hunt Road, Vernon, VT', 'VT', P, 'Vernon Town Office bike rack', 'Town of Vernon VT'),
 ('West Bend Public Library, West Bend, Iowa', 'IA', P, 'West Bend library bike rack', 'City of West Bend IA'),
 ('Wendell Free Library, Wendell, Massachusetts', 'MA', P, 'Bike rack near Wendell library', 'Town of Wendell MA'),
]
pts, bad = [], []
for q, st, am, nm, src in L:
    g = geo(q)
    b = BOX[st]
    if not g or not (b[0] < g[0] < b[1] and b[2] < g[1] < b[3]): bad.append((q, g)); continue
    pts.append([add_pts.hid('dec10c', q, nm), round(g[0], 6), round(g[1], 6), {'amenity': am, 'name': nm, 'source': f'{src} (public records reply, Dec 2026)'}])
print('ok', len(pts), 'bad', bad)
print(add_pts.add(pts, 12))
