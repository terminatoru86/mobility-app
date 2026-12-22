"""22 Dec 2026: places and GIS layers from replies received by email today."""
import sys
sys.argv = [sys.argv[0]] + sys.argv[1:]
sys.path.insert(0, '/home/claude/mob2/tool')
import replies_dec21 as D
from replies_dec21 import *
N22 = '/tmp/n22/'
T22 = {
 'Bristol, RI': [('r', 'Quinta Gamelin Community Center', '101 Asylum Road'), ('r', 'Bristol Town Beach & Sports Complex (3 racks)', '50 Asylum Road'), ('r', 'Independence Park (3 racks)', 'Thames St & Franklin St'), ('r', '448 Hope Street', '448 Hope Street'), ('r', 'Hope & State', 'Hope St & State St'), ('r', '365 Hope Street', '365 Hope Street'), ('p', 'Asylum Road at East Bay Bike Path', 'Asylum Road')],
 'Vernonia, OR': [('p', 'Jefferson Avenue', '450 Jefferson Avenue'), ('p', 'City Hall', '1001 Bridge Street')],
 'Torrington, WY': [],
 'Caseville, MI': [],
 'Berwyn, IL': [('r', 'Smirz Park', 'Smirz Park', 1), ('r', 'Freedom Park', 'Freedom Park', 1), ('r', 'Proksa Park', 'Proksa Park', 1), ('r', 'Sunshine Park', 'Sunshine Park', 1), ('p', 'Proksa Park', 'Proksa Park', 1)],
 'Oregon, IL': [('r', 'Nash Recreation Center', 'Nash Recreation Center', 1), ('r', 'Park East', 'Park East', 1), ('r', 'Fairground Park', 'Fairground Park', 1), ('p', 'Ogle County Courthouse square', 'Ogle County Courthouse', 1), ('p', 'Oregon Park West', 'Oregon Park West', 1)],
 'Greenville, IL': [('r', 'William S. Wait Park pool', 'Wait Park', 1), ('r', 'Jaycee Park', 'Jaycee Park', 1)],
 'Taylorville, IL': [('r', 'Manners Park pool', 'Manners Park', 1)],
 'Cresco, IA': [('r', 'Fitness Center', '316 3rd Ave E'), ('r', 'NICC', '1020 2nd Ave SE')],
 'Geneva, NY': [('r', 'Town Hall', '3750 County Road 6')],
 'Stetsonville, WI': [('r', 'Library', 'Jean M. Thomsen Memorial Library', 1)],
 'Warwick, MA': [('r', 'Town Hall', '12 Athol Road')],
 'Norway, ME': [('p', 'Longley Square (with air pump)', '413 Main Street'), ('r', 'Dolci Amici', '427 Main Street'), ('r', "Don's Redemption", 'Main St & Cottage St')],
 'Mercer, WI': [('r', 'Library and park', 'Mercer Public Library', 1), ('p', 'Library and park', 'Mercer Public Library', 1)],
 'Whitewater, KS': [('r', 'Library', 'Whitewater Memorial Library', 1)],
 'Williamsburg, OH': [('r', 'Marathon Park (2-3 bikes)', '5464 Marathon Edenton Road')],
 'Maumee, OH': [('p', 'behind the Municipal Building', '400 Conant Street')],
 'Avon, OH': [('r', 'Little League Park', '36744 Detroit Road'), ('r', 'Heritage Square Gazebo', '37001 Detroit Road'), ('p', 'Heritage Square Gazebo', '37001 Detroit Road'), ('r', "Every Child's Playground", '36265 Detroit Road'), ('r', 'Traxler Family Arboretum', '3075 Stoney Ridge Road'), ('c', 'Little League Park', '36744 Detroit Road')],
 'Belchertown, MA': [('r', 'Skate park', '66 State Street')],
 'Waterville, ME': [('r', 'City Hall', '1 Common Street')],
 'Millerton, NY': [('r', 'Harlem Valley Rail Trail at Main Street (about 3 racks)', 'Harlem Valley Rail Trail', 1), ('r', "Veterans Park", 'Veterans Park', 1)],
 'Marysville, MI': [('r', 'City Hall', '1111 Delaware Avenue'), ('r', 'Veterans Park', 'Veterans Park', 1), ('r', 'Marysville Park', 'Marysville City Park', 1), ('r', 'Chrysler Beach', 'Chrysler Beach', 1)],
 'Liverpool, NY': [('r', 'Electronics Park Pool, Wemesfelder Park', '6901 Larkin Street')],
 'Boyne City, MI': [('a', 'Boyne Valley Bike Park trailhead air pump', '869 Dam Road')],
 'Pawtucket, RI': [('r', 'Old Slater Mill National Historic Landmark', '67 Roosevelt Avenue')],
 'Aztec, NM': [('r', 'Aztec Ruins National Monument visitor center (2 racks)', '725 Ruins Road')],
 'Torrey, UT': [('r', 'Capitol Reef visitor center', 'Capitol Reef National Park Visitor Center', 1)],
 'Bayfield, WI': [],
 'Winder, GA': [],
 'West Salem, WI': [('p', 'Heritage Boulevard bike path entrance', 'Heritage Boulevard')],
 'Wausau, WI': [('p', 'Hummingbird & County NN, Rib Mountain', 'Hummingbird Rd & County Road NN')],
}
def text22():
    for city, rows in T22.items():
        for x in rows:
            k, nm, q = x[:3]; poi = len(x) > 3
            S = f'{city} records reply (' + ('place named in email, located by name' if poi else 'address given by email') + '), Dec 2026'
            t = rack(S, 'Bike rack - ' + nm) if k == 'r' else rep(S, 'Bike repair station - ' + nm) if k == 'p' else {'amenity': 'charging_station', 'bicycle': 'yes', 'name': 'E-bike charging - ' + nm, 'source': S} if k == 'c' else {'amenity': 'compressed_air', 'name': nm, 'source': S}
            geo2(q, city, 'd22' + re.sub(r'\W', '', city.lower()) + k, t, maxkm=30 if city in ('Torrey, UT', 'Bayfield, WI', 'San Diego, CA', 'Boyne City, MI', 'Williamsburg, OH', 'Wausau, WI') else 9, poi=poi)
    S = 'Town of Shelburne MA records reply (coordinates given by email), Dec 2026'
    P('d22shelburne', 'arms', 42.604, -72.738, rack(S, 'Bike rack - Arms Library')); P('d22shelburne', 'cowell', 42.607, -72.733, rack(S, 'Bike rack - Cowell Gymnasium'))
    S = 'City of Monroe OH records reply (GIS + coordinates), Dec 2026'
    P('d22monroeoh', 'a', 39.443586, -84.432845, rack(S, 'Bike rack - Monroe Bicentennial Commons Park')); P('d22monroeoh', 'b', 39.443142, -84.432576, rack(S, 'Bike rack - Monroe Bicentennial Commons Park'))
def osm22():
    def q(city, rows, src='place named in email, located on OpenStreetMap'):
        for k, n, la, lo in rows:
            S = f'{city} records reply ({src}), Dec 2026'
            P('d22o' + re.sub(r'\W', '', city.lower()), n, la, lo, rack(S, 'Bike rack - ' + n) if k == 'r' else rep(S, 'Bike repair station - ' + n))
    q('Oregon Park District IL', [('r', 'Park East', 42.018281, -89.32577)])
    q('Kingsbury Park District (Greenville, IL)', [('r', 'William S. Wait Park pool', 38.889582, -89.399431)])
    q('Taylorville, IL', [('r', 'Manners Park pool', 39.540651, -89.294529)])
    q('Apostle Islands National Lakeshore', [('r', 'Little Sand Bay visitor center', 46.946488, -90.889644), ('r', 'Meyers Beach', 46.883556, -91.048975)])
    q('Capitol Reef National Park', [('r', 'Capitol Gorge trailhead', 38.20954, -111.168607)])
    q('Millerton, NY', [('r', 'Harlem Valley Rail Trail near Main Street (about 3 racks)', 41.954431, -73.512649)])
    q('Doddridge County Parks WV', [('r', 'Doddridge County Park, Lone Pine Campground', 39.272834, -80.73409)])
    q('Cabrillo National Monument', [('r', 'Cabrillo National Monument (3 racks)', 32.674608, -117.239638)], 'located by name')
    q('West Salem, WI', [('p', 'Heritage Boulevard bike path entrance', 43.898195, -91.105733)])
    q('Parchment, MI', [('r', 'Riverfront Park lookout, Commerce Lane', 42.320568, -85.572989)], 'map link and drawing from the City Clerk')
def gis22():
    d = gpd.read_file(N22 + 'mo/MCBikeTrails.shp').to_crs(4326)
    dump('montgomery_county_il_trails.json', 'montgomeryil', [(r.Name, 'Rail trail', r.geometry) for r in d.itertuples()], 'Montgomery County IL records reply (bike trails GIS), Dec 2026')
def late22():
    from shapely.geometry import shape as sh
    S = 'City of Caseville MI records reply (addresses given by email), Dec 2026'
    geo2('6770 Pine Street', 'Caseville, MI', 'd22casevillemir', rack(S, 'Bike rack - Main Street Park (about 20 bikes)')); geo2('6474 Bayview Street', 'Caseville, MI', 'd22casevillemir', rack(S, 'Bike rack - Point Park, Breakwall (about 15 bikes)'))
    F = lambda n: [(f['properties'], sh(f['geometry'])) for f in json.load(open(N22 + f'jx/{n}.json'))['features'] if f.get('geometry')]
    L = {'On-Street': 'Signed bike route', 'Bike Lanes': 'Bike lane', 'Multi Use Path': 'Multi-use path', 'Mountain Bike': 'Mountain bike trail', '3 Foot Plus Shoulders': 'Paved shoulder', 'Sharrows': 'Shared lane', 'Shared Lane': 'Shared lane'}
    dump('jackson_county_or_bike.json', 'jacksonor', [((p.get('STREETNAME') or 'Bike route').strip() or 'Bike route', L.get(p.get('LANE_TYPE'), 'Bike route'), g) for p, g in F(5) if p.get('STAGE') == 'Complete'] + [(p['NAME'], 'Multi-use path', g) for p, g in F(6) if p.get('STAGE') == 'Complete'], 'Jackson County OR records reply (Bike Routes and Bear Creek Greenway open GIS), Dec 2026')
def maps22():
    from shapely.geometry import shape as sh
    F = [(f['properties'], sh(f['geometry'])) for f in json.load(open(N22 + 'maps22.geojson'))['features']]
    for k, fn, key, src in (('al', 'alpena_mi_bipath.json', 'alpenami', 'City of Alpena MI records reply (Bi-Path map PDF, georeferenced to street lines), Dec 2026'),
                            ('bl', 'blue_lake_township_mi_trails.json', 'bluelakemi', 'Blue Lake Township MI records reply (trail map PDF, georeferenced to roads, approximate), Dec 2026'),
                            ('mh', 'morehead_city_nc_trails.json', 'moreheadnc', 'Morehead City NC records reply (trail map PDF, georeferenced to street lines), Dec 2026')):
        dump(fn, key, [(p['name'], p['type'], g) for p, g in F if p['key'] == k], src)
if __name__ == '__main__':
    for f in ((maps22,) if 'MAPS' in sys.argv else (late22,) if 'LATE' in sys.argv else (text22, osm22, gis22)): run(f)
    print('points', len(pts), 'bad', len(bad)); [print('  -', b) for b in bad]
    if 'ADD' in sys.argv: print('added, dup', add_pts.add(pts, 12))
    print(R.STAT)
