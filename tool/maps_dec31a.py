"""31 Dec 2026, after the audit of every file saved since 19 Nov: racks, repair stations and motorcycle spaces that offices described in letters and that had not reached the map, places opening in spring 2027,
San Angelo TX existing bike trails, Mariposa CA Creek Parkway phase III and Groveland FL South Lake Trail IIIB (both being built).   python3 tool/maps_dec31a.py <folder> [write]
Positions come from the address, the named park or the named car park (not surveyed). Held back: McKay Forest trail plan, Jackson County GA walks, Stow MA woods trails (bikes not confirmed), undated plans."""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nS = 'City of Dublin")[0]
exec(_h)
from shapely.geometry import LineString, box
from shapely.ops import unary_union, linemerge
N = 'Position from the address, park or car park, not surveyed'
def src(o): return o + ' records reply, Dec 2026'
def r(o, a, b, n, c=None, s=None): t = R_('Bike rack, ' + n, o, s or src(o), str(c) if c else None); t['note'] = N; point(a, b, t)
def f(o, a, b, n, pump=False):
    t = F_('Bike repair station, ' + n, o, src(o)); t['note'] = N
    if pump: t['service:bicycle:pump'] = 'yes'
    point(a, b, t)
o = 'Pittsfield Charter Township MI'
for a, b, n in ((42.23413, -83.67362, 'Montibeller Park'), (42.22680, -83.69442, 'Lillie Park North (4 racks)'), (42.22560, -83.69442, 'Lillie Park South (6 racks)'), (42.20997, -83.66494, 'Hickory Woods Park (2 racks)'), (42.19720, -83.72044, 'Marsh View Meadows Park (4 racks)'),
                (42.19749, -83.70084, 'Prairie Park (2 racks)'), (42.18048, -83.69374, 'Wall Park (6 racks)')): r(o, a, b, n)
f(o, 42.22560, -83.69442, 'Lillie Park South'); f(o, 42.19720, -83.72044, 'Marsh View Meadows Park')
o = 'Clay County MO (Smithville Lake)'
for a, b, n, st in ((39.44683, -94.52977, 'Smoke and Davey Trail access, W Hwy', 1), (39.43497, -94.54603, 'Little Platte North Trail access', 1), (39.40803, -94.56403, 'Little Platte South Trail access and dog park', 1), (39.40512, -94.51919, 'Camp Branch Swim Beach, Bone Bender Trail access', 1),
                    (39.40772, -94.52189, 'Camp Branch Campground playground', 0), (39.40685, -94.51765, 'Park Office, Camp Branch Marina', 0), (39.41517, -94.54099, 'Paradise Pointe Marina', 0)):
    r(o, a, b, n)
    if st: f(o, a, b, n)
for a, b, n in ((39.39392, -94.52859, 'Crows Creek Campground, loop D'), (39.40727, -94.55593, 'Little Platte Swim Beach')): r(o, a, b, n + ' (opening soon)')
o = 'Albany County NY'
r(o, 42.6563, -73.9203, 'Albany County Rail Trail, Voorheesville Ave lot'); f(o, 42.6563, -73.9203, 'Albany County Rail Trail, Voorheesville Ave lot', 1)
r(o, 42.62462, -73.82737, 'Albany County Rail Trail, Hudson Ave'); f(o, 42.62462, -73.82737, 'Albany County Rail Trail, Hudson Ave', 1)
r(o, 42.74702, -73.81451, 'Albany County Hockey Facility (2 racks)'); f(o, 42.53176, -73.95936, 'Lawson Lake County Park', 1)
o = 'Town of Oriental NC'
for a, b, n in ((35.02442, -76.69224, 'Lou Mac Park pier'), (35.02811, -76.69144, 'Lupton Park'), (35.02928, -76.69452, 'New Village Brewery')): r(o, a, b, n)
o = 'Village of River Grove IL'
for a, b, n in ((41.92838, -87.83689, 'River Grove Elementary School'), (41.92209, -87.84803, 'Rhodes School'), (41.92157, -87.83038, 'Elmwood Park High School')): r(o, a, b, n)
o = 'Town of Bellingham MA'
for a, b, n, c in ((42.07570, -71.47023, 'Bellingham Public Library', 4), (42.07496, -71.46899, 'Bellingham High School', 6), (42.07464, -71.47453, 'Bellingham Memorial School', None)): r(o, a, b, n, c)
o = 'City of Plymouth MI'
for a, b, n, c in ((42.37829, -83.45981, 'Knights of Columbus Park', 5), (42.36515, -83.47123, 'Garden Club Park', 5), (42.37164, -83.46728, 'Plymouth District Library', None), (42.37290, -83.46759, 'Plymouth Arts and Recreation Complex', None)): r(o, a, b, n, c)
f(o, 42.37164, -83.46728, 'Plymouth District Library')
for q, n, c in (('510 Starkweather St, Plymouth, MI', 'Starkweather Park (opening soon, spring 2027)', 6), ('900 Starkweather St, Plymouth, MI', 'Liberty St at Starkweather St (opening soon, spring 2027)', 5)):
    m = json.load(urllib.request.urlopen('https://geocoding.geo.census.gov/geocoder/locations/onelineaddress?' + urllib.parse.urlencode(dict(address=q, benchmark=4, format='json')), timeout=40))['result']['addressMatches']
    print(q, m and (m[0]['matchedAddress'], m[0]['coordinates']))
    if m and 'Park' in n: r(o, round(m[0]['coordinates']['y'], 5), round(m[0]['coordinates']['x'], 5), n, c)
r('Comstock Charter Township MI', 42.28490, -85.51482, 'Merrill Park (2 racks)')
r('Borough of Avoca PA', 41.33558, -75.74590, 'West Avoca Park, Commerce St', 10)
r('City of Solon OH', 41.37166, -81.43974, 'Solon Community Pool (3 racks)'); r('Village of Northbrook IL', 42.11226, -87.85634, 'Floral Park')
r('Town of Skykomish WA', 47.70963, -121.35762, 'Railroad Avenue Park'); r('Dalton Township MI', 43.31682, -86.25332, 'Beegle Sports Park')
r('Town of Rockland MA', 42.12247, -70.89793, 'Rail trail parking, 630 Market St (opening soon)'); 
o = 'Town of Salina NY'; r(o, 43.10497, -76.18238, 'Electronics Park Pool, 6901 Larkin St'); r(o, 43.10247, -76.14588, 'Hoosock-Jensen Community Center (opening soon, spring 2027)')
f(o, 43.0952, -76.1597, 'Bear Trap Creek Trail near Richfield Blvd (opening soon, spring 2027)', 1); f(o, 43.0902, -76.16388, 'Bear Trap Creek Trail near Ley Creek (opening soon, spring 2027)', 1)
FB = src('Town of Fort Myers Beach FL') 
point(26.4543, -81.95555, {'amenity': 'motorcycle_parking', 'name': 'Motorcycle parking, Old San Carlos Blvd', 'operator': 'Town of Fort Myers Beach', 'capacity': '12', 'fee': 'yes', 'access': 'yes', 'source': FB, 'note': 'Along the street, middle point'})
addpts()
# --- lines
d = gpd.read_file('/home/claude/audit/x/e762f0/Bike_Ped ShpFile/GIS.shp').to_crs(4326); d = d[d.BIKETYPE == 'EXISTING BIKE TRAIL']; print(d.drop(columns='geometry').T.to_string()[:900])
ln = lambda g: [[(c[0], c[1]) for c in l.coords] for l in ([g] if g.geom_type == 'LineString' else g.geoms)]
nm = next((c for c in d.columns if c.upper() in ('NAME', 'TRAILNAME', 'STREET', 'LOCATION')), None)
go('san_angelo_tx_trails', 'City of San Angelo TX GIS (records release, existing bike trails), Dec 2026', [((s_(x.get(nm)).title() if nm and s_(x.get(nm)) not in ('', 'None', 'nan') else 'San Angelo bike trail'), MU, l) for x in d.to_dict('records') for l in ln(x['geometry'])])
m = gpd.read_file('/home/claude/audit/x/8275ee/Mariposa_County_ATP_Data_Export.gdb', layer='Proposed_Bike_Facilities').to_crs(4326); m = m[m.Notes.astype(str).str.contains('Phase III funded')]
go('mariposa_ca_soon', 'Mariposa County CA records reply (ATP data: funded, to be completed within a year), Dec 2026', [('Mariposa Creek Parkway (under construction)', MU, l) for g in m.geometry for l in ln(g)])
