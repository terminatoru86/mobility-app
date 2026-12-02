"""City bikeway / trail lines from the 2 Dec 2026 public records replies -> data/trails_user/<city>.json
    python3 -I tool/trails_dec02.py <download dir>
"""
import sys, os, json, math, hashlib, collections, warnings
warnings.filterwarnings('ignore')
import geopandas as gpd
D = sys.argv[1]; OUT = '/home/claude/mob2/data/trails_user'


def km(ln):
    return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))


def parts(geom):
    if geom is None or geom.is_empty: return []
    if geom.geom_type == 'LineString': gs = [geom]
    elif geom.geom_type == 'MultiLineString': gs = list(geom.geoms)
    else: return []
    return [[(c[0], c[1]) for c in g.coords] for g in gs if len(g.coords) > 1]


def rd(p, layer=None):
    g = gpd.read_file(os.path.join(D, p), layer=layer) if layer else gpd.read_file(os.path.join(D, p))
    return g.to_crs(4326)


def s(v):
    v = '' if v is None else str(v).strip()
    return '' if v.lower() in ('nan', 'none', '<null>') else v


def build(slug, city, operator, src, items):
    """items: (name, facility label, kind, surface, geometry)"""
    g = collections.defaultdict(list)
    for name, label, kind, surf, geom in items:
        g[(name, label, kind, surf)] += parts(geom)
    out = []
    for (name, label, kind, surf), lines in sorted(g.items()):
        if not lines: continue
        if not name: nm = f'{city} {label.lower()}'
        elif any(w in name.lower() for w in ('trail', 'path', 'greenway', 'trace', 'loop', 'route', 'lane', 'park', 'parkway')): nm = name
        else: nm = f'{name} {label.lower()}'
        out.append({'id': 'a/' + hashlib.sha1(f'{slug}|{name}|{label}|{surf}'.encode()).hexdigest()[:12], 'name': nm, 'ref': None, 'kind': kind,
                    'network': None, 'operator': operator, 'km': round(sum(km(l) for l in lines), 1),
                    'tags': {'bike_facility': label, **({'surface': surf} if surf else {})},
                    'source': f'{operator} ({src}, Dec 2026)', 'url': None,
                    'lines': [[v for lon, lat in ln for v in (round(lat, 5), round(lon, 5))] for ln in lines]})
    json.dump(out, open(f'{OUT}/{slug}.json', 'w'), separators=(',', ':'))
    print(f'{slug:22} {len(out):4} routes {round(sum(r["km"] for r in out)):5} km')
    return out


RR = 'public records reply'
# Montpelier VT
g = rd('BikePath_10_16_23.geojson')
build('montpelier_vt', 'Montpelier', 'City of Montpelier', RR, [('Montpelier bike path', 'Shared use path', 'bicycle', s(r.Material).lower(), r.geometry) for _, r in g.iterrows()])
# Ankeny IA
g = rd('x_Ankeny_Trails_20261130/Ankeny_Trails.shp')
T = {'Recreational trail': ('Shared use path', 'bicycle'), 'Bike lane': ('Bike lane', 'bicycle'), 'Shared roadway': ('Shared roadway', 'bicycle')}
build('ankeny_ia', 'Ankeny', 'City of Ankeny', RR, [(s(r.Name), *T[r.Type], s(r.Surface).lower(), r.geometry) for _, r in g.iterrows() if r.Status == 'Open' and r.Type in T])
# Chandler AZ
CH = 'x_Bicycle, Scooter and Motorcycle Parking Data - Nov 2026/Bicycle, Scooter and Motorcycle Parking Data - Nov 2026/'
g = rd(CH + 'Chandler Bikeways - shapefile/Bike_Lane_Type.shp')
T = {'Collector Street with Bike Lanes': ('Bike lane', 'bicycle'), 'Arterial Street with Bike Lanes': ('Bike lane', 'bicycle'), 'Paved Shared Use Path': ('Shared use path', 'bicycle'),
     'Unpaved Shared Use Path': ('Unpaved shared use path', 'bicycle'), 'Bike Corridor': ('Bike corridor', 'bicycle')}
build('chandler_az', 'Chandler', 'City of Chandler', RR, [(s(r.Name), *T[r.Type], '', r.geometry) for _, r in g.iterrows() if r.Type in T and s(r.Status) in ('Active', '')])
# Plantation FL
g = rd('x_BicycleInfrastructure2026/BicycleInfrastructure2026.shp')
T = {'Marked Bike lane': 'Bike lane', 'Buffered Bike Lane': 'Buffered bike lane', 'Wide Curb Lane': 'Wide curb lane', 'Multi Use Trail': 'Shared use path'}
build('plantation_fl', 'Plantation', 'City of Plantation', RR, [('', T[r.Type], 'bicycle', '', r.geometry) for _, r in g.iterrows() if r.Type in T])
# Paradise CA
it = [(s(r.Name), 'Shared use path', 'bicycle', '', r.geometry) for _, r in rd('x_Bike/Class 1 Paths.shp').iterrows()]
it += [(s(r.Name), 'Bike lane', 'bicycle', '', r.geometry) for _, r in rd('x_Bike/Class 2 Paths.shp').iterrows()]
build('paradise_ca', 'Paradise', 'Town of Paradise', RR, it)
# Moline IL
g = rd('x_BikePathFOIA/BikePathFOIA/Current_Bike_Paths_On_Street_Bike_Lanes.shp')
build('moline_il', 'Moline', 'City of Moline', 'FOIA 2026-442', [(s(r.Name), 'Shared use path' if r.Route_Type == 'Bike Path' else 'On-street bike route', 'bicycle', '', r.geometry) for _, r in g.iterrows()])
# Hattiesburg MS
g = rd('x_BikePaths/BikePaths.shp')
T = {'Lane': 'Bike lane', 'Trail': 'Shared use path', 'Path': 'Shared use path'}
build('hattiesburg_ms', 'Hattiesburg', 'City of Hattiesburg', RR, [(s(r.PathName), T.get(r.PathType, 'Bikeway'), 'bicycle', '', r.geometry) for _, r in g.iterrows() if r.Status == 'Complete'])
# Birmingham MI
it = [('Birmingham Bike Loop', 'Signed bike route', 'bicycle', '', r.geometry) for _, r in rd('x_Default.gdb/Default.gdb', 'Bham_Bike_Loop').iterrows()]
it += [(s(r.RDNAME), 'Signed bike route', 'bicycle', '', r.geometry) for _, r in rd('x_Default.gdb/Default.gdb', 'Birmingham_Bike_Route').iterrows()]
build('birmingham_mi', 'Birmingham', 'City of Birmingham', RR, it)
# Chino CA
g = rd('x_GISData/GISData/GISData.gdb', 'BicycleMasterPlan')
T = {'Class 1 - Shared Use Path': 'Shared use path', 'Class 2 - Bicycle Lane': 'Bike lane', 'Class 3 - Bicycle Route': 'Signed bike route'}
build('chino_ca', 'Chino', 'City of Chino', RR, [(s(r.STREET_ON), T[r.BICYCLEFACILITY], 'bicycle', '', r.geometry) for _, r in g.iterrows() if r.STATUS == 'Existing' and r.BICYCLEFACILITY in T])
# Grimes IA
build('grimes_ia', 'Grimes', 'City of Grimes', RR, [('Grimes trail', 'Shared use path', 'bicycle', '', r.geometry) for _, r in rd('x_Grimes_GIS_FOIA11302026/TrailPaths_Grimes.shp').iterrows()])
# Portland ME
PR = 'x_Public_Records_Request_11_24_2026/Public Records Request/'
it = [(s(r.StreetName).title(), 'Bike lane', 'bicycle', '', r.geometry) for _, r in rd(PR + 'Portland_Bike_Lanes_2026.shp').iterrows()]
it += [(s(r.Name).title(), 'Trail', 'hiking', '', r.geometry) for _, r in rd(PR + 'Portland_Trails_11_24_2026.shp').iterrows()]
build('portland_me', 'Portland', 'City of Portland', RR, it)
# South Jordan UT
g = rd('x_SJC_Data_1Dec2026/SJC_BikeLanes.shp')
T = {'On Street Bike Route': ('On-street bike route', 'bicycle'), 'Park Trail': ('Park trail', 'bicycle'), 'Recreation Trail': ('Shared use path', 'bicycle'),
     'Competitive Bike Trail': ('Bike course', 'mtb'), 'Bike Trail': ('Bike trail', 'bicycle')}
build('south_jordan_ut', 'South Jordan', 'South Jordan City', 'GRAMA reply', [(s(r.Feature), *T[r.Type], s(r.Surface).lower(), r.geometry) for _, r in g.iterrows() if r.Type in T])
# Bainbridge Island WA
it = [(s(r.TrailName) or s(r.TRAIL_SYST), 'Trail', 'hiking', s(r.Surface).lower(), r.geometry) for _, r in rd('x_all_trails_11226/IWMP_trails_11226.shp').iterrows()]
it += [(s(r.STREET), 'Bikeway', 'bicycle', '', r.geometry) for _, r in rd('x_existing_bike_network_2725/existing_bike_network_2725.shp').iterrows()]
build('bainbridge_island_wa', 'Bainbridge Island', 'City of Bainbridge Island', 'records request 26-1249', it)
