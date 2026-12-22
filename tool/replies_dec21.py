"""Audit 19 nov - 21 dec 2026: replies whose text gives addresses, plus GIS layers that were received but missing."""
import sys, re, zipfile, io, csv, math
sys.path.insert(0, '/home/claude/mob2/tool')
import replies_dec17 as R
from replies_dec17 import *
import openpyxl
AU, N21 = '/tmp/aud/x/', '/tmp/n21/'
def geo2(q, city, key, tags, maxkm=9, poi=False):
    if city not in CEN:
        c = gref.geocode(city); CEN[city] = (c[1], c[0]) if c else None
    c0 = CEN[city]; g = gref.geocode(f'{q}, {city}')
    ok = c0 and g and g[2] >= 85 and math.hypot((g[0] - c0[1]) * 84, (g[1] - c0[0]) * 111) <= maxkm
    if ok and poi: ok = g[4] == 'POI' and len(set(re.findall(r'\w{4,}', q.lower())) & set(re.findall(r'\w{4,}', g[3].lower()))) > 0
    if ok and not poi: ok = g[4] in ('PointAddress', 'StreetAddress', 'StreetInt', 'Subaddress', 'StreetAddressExt')
    if not ok: bad.append((city, q, g and (g[2], g[3], g[4]))); return
    if poi: print('  poi', city, '|', q, '->', g[3], round(math.hypot((g[0]-c0[1])*84,(g[1]-c0[0])*111),1), 'km')
    P(key, q, g[1], g[0], tags)
# (city, [(kind, name, place, poi?)])   kind r=rack p=repair station a=air pump
T = {
 'Easton, MA': [('a', 'Town Hall air pump', '136 Elm Street, North Easton'), ('a', "Children's Museum lot air pump", '40 Mechanic Street, North Easton')],
 'Baldwinsville, NY': [('r', 'Van Buren Central Park pool', '7350 Canton Street')],
 'Huntington Woods, MI': [('r', 'Gillham Recreation Center', 'Gillham Recreation Center', 1)],
 'Dundee, NY': [('r', 'Seneca Street Park', '26 Seneca Street'), ('r', 'Millard Park', '26 Spring Street'), ('r', 'Dundee Library', '32 Water Street')],
 'West Peoria, IL': [('r', 'City Hall', 'West Peoria City Hall', 1)],
 'Dover, OH': [('r', 'Pickleball Courts', '2421 N Wooster Ave'), ('r', 'Ballpark concession stand', '2300 N Wooster Ave'), ('r', 'Dover Municipal Pool', '3000 Tremont'), ('r', 'Memorial Hall', '410 N Wooster Ave'), ('r', 'City Square', 'N Wooster Ave & W 3rd St'), ('r', 'Walnut & W 3rd corral', 'N Walnut St & W 3rd St'), ('r', 'Tuscarawas & W 3rd corral', 'N Tuscarawas Ave & W 3rd St'), ('r', 'Canal Dover Park', 'S Wooster Ave & E Front St')],
 'Oroville, WA': [('p', 'Bike repair station', '1206 Ironwood Street')],
 'Ashland, MO': [('r', 'Ashland Community Park', '399 N College Street')],
 'St. Johnsville, NY': [('r', 'Margaret Reaney Memorial Library', '19 Kingsbury Ave'), ('r', 'Youth Center', '19 E Main St')],
 'Lincolnville, ME': [('r', 'Town Office', '493 Hope Road'), ('r', 'Lincolnville Central School', '523 Hope Road')],
 'Egremont, MA': [('r', 'Town Hall rack with air pump', '171 Egremont Plain Road'), ('r', 'South Egremont Library rack with air pump', '1 Buttonball Lane')],
 'Burlington, CT': [('r', 'Bike rack', '39 Foote Road')],
 'Gill, MA': [('r', 'Riverside Municipal Building', '54 French King Highway'), ('r', 'Town Hall', '325 Main Road'), ('r', 'Slate Memorial Library', '332 Main Road'), ('r', 'Gill Elementary School', '48 Boyle Road'), ('a', 'The Mill (gas station)', '23 French King Highway')],
 'Wilber, NE': [('r', 'Saline County Courthouse', '204 S High Street')],
 'La Palma, CA': [('r', 'Central Park', '7821 Walker Street')],
 'Nixa, MO': [('r', 'The X Center', '701 N Taylor Way')],
 'Pendleton, SC': [('r', 'Exchange & Queen', 'Exchange St & Queen St')],
 'Long Beach, IN': [('r', 'Bike rack', '2501 Oriole Trail'), ('r', 'Bike rack', '2000 Lake Shore Drive')],
 'Graceville, MN': [('r', 'Community building', '415 Studdart Ave'), ('r', 'CGB school', '202 St Peter Ave')],
 'Tallmadge, OH': [('r', 'Maca Park', '183 Maca Drive'), ('r', 'Recreation Center', '46 N Munroe Rd')],
 'St. Anthony, ID': [('r', 'City Hall', '420 N Bridge St'), ('r', "Mayor's Park", '200 W 4th N')],
 'Virginia, MN': [('p', 'Virginia Public Library', '215 S 5th Ave')],
 'Blue Lake, CA': [('r', 'Prasch Hall', '312 S Railroad Avenue'), ('r', 'City Hall', '111 Greenwood Avenue')],
 'Chelsea, MI': [('r', 'City Offices', '305 S Main Street'), ('r', 'Park at Main', 'Park St & S Main St'), ('r', 'Main at E Middle', 'Main St & E Middle St'), ('r', 'Main at Jackson', 'Main St & Jackson St'), ('r', 'Main at W North', 'Main St & W North St'), ('r', 'Palmer Commons', 'Main St & Orchard St'), ('r', 'Veterans Park', 'N Main St & Sibley Rd'), ('r', 'Pierce Park', 'Pierce Park', 1), ('r', 'Timber Town Park', 'Timbertown Park', 1)],
 'Ida Grove, IA': [('r', 'Recreation Center', '311 Barnes Street'), ('r', 'Library', '100 E Second Street'), ('r', 'Elementary School', '403 Barnes Street'), ('r', 'High School', '900 John Montgomery Drive')],
 'Worthington, MA': [('r', 'Town center', '2 Packard Park'), ('r', 'R.H. Conwell School', '147 Huntington Rd')],
 'Cathlamet, WA': [('r', 'Motorcycle and bicycle parking', '20 Butler Street')],
 'Dayton, Columbia County, WA': [('r', 'City Park', '613 S 1st St'), ('r', 'Chamber of Commerce', '214 E Main St')],
 'Riverdale Park, MD': [('r', 'Bike corral', '4401 Woodberry Street'), ('r', 'Bike corral', '4501 Woodberry Street'), ('r', 'Bike corral', '4600 Woodberry Street'), ('r', 'Bike corral', '4440 Van Buren Street'), ('r', 'Bike corral', '4502 Van Buren Street'), ('r', 'Bike corral', '4575 Van Buren Street'), ('r', 'Bike corral', '4554 Van Buren Street'), ('r', 'Bike corral', '4600 Van Buren Street'), ('r', 'Bike corral', '4650 Van Buren Street'), ('r', 'Bike corral on trail', '4700 Van Buren Street')],
 'North Reading, MA': [('r', 'North Parish Park', '248 Park Street'), ('r', 'Clarke Park', '61 Burroughs Road'), ('r', 'Ipswich River Park', '15 Central Street')],
 'Shueyville, IA': [('r', 'Novotny Park', '2902 120th St NE')],
 'Lancaster, MA': [('r', 'Town Hall campus', '701 Main Street')],
 'Rolla, MO': [('r', 'Bike rack (2 bikes)', '619 N Pine St'), ('r', 'Bike racks (4 bikes)', '900 N Pine St'), ('r', 'City Hall (2 bikes)', '901 N Elm St'), ('r', 'Ber Juan Park (24 bikes)', '1100 E 18th Street'), ('r', 'Wedgewood Park', 'Winchester Dr & Chestnut'), ('r', 'Acorn Trail Highway O trailhead', '1311 Sycamore')],
 'Whiteville, NC': [('r', 'Recreation Center', '155 Rec Center Drive')],
 'Eliot, ME': [('r', 'William Fogg Library', '116 Old Road'), ('r', 'Town Hall', '1333 State Road')],
 'Hinckley, IL': [('r', 'Hinckley-Big Rock Elementary', '600 W Lincoln Hwy'), ('r', 'Hinckley-Big Rock High School', '700 E Lincoln Hwy'), ('r', 'Community Building', '120 Maple Street'), ('r', 'Pioneer Park', '710 E Lincoln Hwy')],
 'Lewiston, MI': [('r', 'Bingham Park', '4329 Lake St'), ('r', 'Beach', '4391 Grant Dr')],
 'Cicero, NY': [('r', 'Joseph F. Williams Memorial Park', '7033 Lakeshore Road'), ('r', 'Plank Road Park', '5471 Mudmill Road, Brewerton'), ('r', 'Skyway Park', '5950 E Taft Road, North Syracuse')],
 'Cummington, MA': [('r', 'Pettingill Memorial Field', '14 Main Street')],
 'Pine Plains, NY': [('r', 'Community Center', '7775 S Main Street')],
 'Oak Ridge, NC': [('r', 'Town Hall', '8315 Linville Road'), ('r', 'Town Park', '6231 Lisa Drive'), ('r', 'Heritage Farm Park', '8515 Scoggins Road')],
 'New Haven, VT': [('r', 'Library', '78 North St')],
 'Tivoli, NY': [('r', 'Bike rack', '86 Broadway'), ('r', 'Traghaven Pub', '66 Broadway'), ('r', 'Memorial Park', 'Pine St & Katherine Ln'), ('r', 'North Road', '2 North Road')],
 'Stanley, ID': [('r', 'City office', '510 Eva Falls Ave')],
 'De Tour Village, MI': [('r', 'Veterans Park', "500 St Marys St")],
 'Sweet Home, OR': [('r', 'City Hall', '3225 Main Street'), ('p', 'City Hall', '3225 Main Street')],
 'Frazeysburg, OH': [('r', 'Old elementary school', '68 N State St'), ('r', 'New elementary school', '120 E 3rd St')],
 'Belfast, NY': [('r', 'Belfast Central School', '1 King St')],
 'Atkinson, IL': [('r', 'Village park', '298 W Center St')],
 'Mayville, NY': [('r', 'Lakeside Park (24 spaces)', '50 W Lake Road'), ('r', 'Depot (12 spaces)', '16 Water Street'), ('r', 'Uptown (10 spaces)', '64 S Erie Street'), ('p', 'Bike repair station', '13 W Lake Road')],
 'Fairfield, ME': [('r', 'Community Center', '61 Water St'), ('r', 'Lawrence Library', '33 Lawrence Ave')],
 'Irvington, NY': [('r', 'Public Library, S Astor Street', 'Irvington Public Library', 1), ('r', 'Train station', 'Irvington Station', 1)],
 'Lake Forest, IL': [('r', 'Townline Park', '1555 W Kennedy Rd'), ('r', 'Everett Park', '1191 Everett School Rd')],
 'Forest Hill, LA': [('r', 'Wanda Johnson Memorial Park', 'Wanda Johnson Memorial Park', 1)],
 'Mount Pleasant, MI': [('p', 'Island Park', 'Island Park', 1), ('p', 'Nelson Park', 'Nelson Park', 1), ('p', 'Town Center', 'Town Center', 1)],
 'Walcott, IA': [('r', 'Prairie View Park', 'Prairie View Park', 1), ('r', 'Watertower Park', 'Watertower Park', 1)],
 'Brookfield, WI': [('r', 'Marx Park', 'Marx Park', 1), ('r', 'Wray Park', 'Wray Park', 1)],
 'Hoopeston, IL': [('r', 'McFerren Park pool', 'McFerren Park', 1)],
 'Norway, ME': [('r', 'Memorial Library', 'Norway Memorial Library', 1), ('r', 'Butters Park', 'Butters Park', 1), ('p', 'Longley Square', 'Longley Square', 1), ('r', 'Witherell Park', 'Witherell Park', 1)],
 'Highland Park, TX': [('r', 'Town Hall (2 racks)', 'Highland Park Town Hall', 1), ('r', 'Fairfax Park', 'Fairfax Park', 1)],
 'Lebanon, OR': [('r', 'Public Library', 'Lebanon Public Library', 1), ('r', 'Senior Center', 'Lebanon Senior Center', 1), ('r', 'City Hall', 'Lebanon City Hall', 1)],
 'Winder, GA': [('r', 'Jones Park', 'Jones Park', 1), ('r', 'Jackson Plaza', 'Jackson Plaza', 1)],
 'Boonville, NY': [('p', 'Erwin Park', 'Erwin Park', 1)],
 'Avon, CT': [('p', 'Avon Recreation Center', 'Avon Recreation Center', 1)],
 'Egg Harbor Township, NJ': [('r', 'Tony Canale Park', 'Tony Canale Park', 1), ('r', 'Nature Reserve', 'Egg Harbor Township Nature Reserve', 1), ('r', 'Community Center', 'Egg Harbor Township Community Center', 1), ('r', 'MK Betterment Park', 'MK Betterment Park', 1)],
 'Otsego, MN': [('r', 'Prairie Park', 'Prairie Park', 1), ("r", "Carrick's Landing", "Carrick's Landing", 1), ('r', 'Friedrich Park', 'Friedrich Park', 1)],
 'Parchment, MI': [('r', 'Riverfront Park (3 bikes)', 'Kindleberger Riverfront Park', 1)],
 'DeFuniak Springs, FL': [('r', 'Pat Covell Park', 'Pat Covell Park', 1), ('r', 'Library', 'Walton-DeFuniak Library', 1)],
 'West Paris, ME': [('r', 'Public Library', 'West Paris Public Library', 1)],
 'Castle Pines, CO': [('r', 'Elk Ridge Park (2 racks)', 'Elk Ridge Park', 1), ('r', 'Retreat Park', 'Retreat Park', 1), ('r', 'Pronghorn Park', 'Pronghorn Park', 1), ('r', 'Wild Oak Park', 'Wild Oak Park', 1), ('r', 'Ramble Park', 'Ramble Park', 1)],
 'Seal Beach, CA': [('r', 'Eisenhower Park', 'Eisenhower Park', 1), ('r', 'Fire Station 48', 'Fire Station 48', 1), ('r', 'Marina Park', 'Marina Park', 1), ('r', 'Tennis & Pickleball Center', 'Seal Beach Tennis Center', 1)],
 'Cresco, IA': [('r', 'Library', 'Cresco Public Library', 1), ('r', 'Fitness Center', 'Cresco Fitness Center', 1), ('r', 'Fareway', 'Fareway', 1)],
 'Avon, OH': [('r', 'Schwartz Road Park', 'Schwartz Road Park', 1), ('r', 'Veterans Memorial Park', 'Veterans Memorial Park', 1), ('r', 'Avon Aquatic Facility', 'Avon Aquatic Facility', 1), ('r', 'Eagle Point Park', 'Eagle Point Park', 1), ('p', 'Heritage Square Gazebo', 'Heritage Square Gazebo', 1), ('r', "Every Child's Playground", "Every Child's Playground", 1)],
 'Brodhead, WI': [('r', 'Municipal Pool', 'Brodhead Municipal Pool', 1)],
 'Rochelle Park, NJ': [('r', 'Municipal Building', 'Rochelle Park Municipal Building', 1), ('r', 'Carlock Field', 'Carlock Field', 1)],
 'Hayward, WI': [('r', 'Main & 2nd', 'Main St & 2nd St'), ('r', 'Main & 3rd', 'Main St & 3rd St'), ('r', "Shue's Pond Park", "Shue's Pond Park", 1), ('r', 'City Beach', 'Hayward City Beach', 1)],
 'Byron, MN': [('r', 'City Hall', 'Byron City Hall', 1), ('r', 'Swimming pool', 'Byron Swimming Pool', 1), ('r', 'Valley View Park', 'Valley View Park', 1)],
 'Cornelius, NC': [('r', 'Robbins Park', 'Robbins Park', 1), ('r', 'Bailey Road Park (2 racks)', 'Bailey Road Park', 1), ('r', 'Smithville Park', 'Smithville Park', 1), ('r', 'Town Hall (2 racks)', 'Cornelius Town Hall', 1), ('p', 'Antiquity Greenway', 'Antiquity Greenway', 1), ('p', 'McDowell Creek Greenway', 'McDowell Creek Greenway', 1)],
 'Kansas City, KS': [('r', 'Court House', 'Wyandotte County Court House', 1), ('r', 'Court Services Building', 'Court Services Building', 1), ('r', 'Health Department', 'Wyandotte County Health Department', 1)],
 'Lincoln, NE': [('r', 'Red 1 Garage (18 bike lockers)', 'Red 1 Garage', 1), ('r', 'Green 2 Garage', 'Green 2 Garage', 1), ('r', 'Blue 2 Garage', 'Blue 2 Garage', 1), ('r', 'Haymarket Garage', 'Haymarket Garage', 1), ('r', 'Carriage Park Garage', 'Carriage Park Garage', 1)],
 'Freetown, MA': [('r', 'Hathaway Park', 'Hathaway Park', 1), ('r', 'Hathaway Library', 'James White Memorial Library', 1)],
}
WOR = [('Herring Creek Nature Park', 'Ocean City, MD'), ('Homer Gudelsky Park', 'Ocean City, MD'), ('Worcester County Recreation Center', 'Snow Hill, MD'), ('Newtown Park', 'Pocomoke City, MD'), ('Newark Park', 'Newark, MD')]
def addr21():
    for city, rows in T.items():
        for x in rows:
            k, nm, q = x[:3]; S = f"{city} records reply (" + ('place named in email, located by name' if len(x) > 3 else 'address given by email') + '), Nov-Dec 2026'
            t = rack(S, 'Bike rack - ' + nm if 'rack' not in nm.lower() and 'corral' not in nm.lower() else nm) if k == 'r' else rep(S, ('Bike repair station - ' + nm) if 'station' not in nm.lower() else nm) if k == 'p' else {'amenity': 'compressed_air', 'name': nm if 'pump' in nm else 'Air pump - ' + nm, 'source': S}
            geo2(q, city, 'd21' + re.sub(r'\W', '', city.lower()), t, poi=len(x) > 3)
    for q, c in WOR: geo2(q, c, 'd21worcmd', rack('Worcester County MD records reply, Dec 2026', 'Bike rack - ' + q), poi=True)
    P('d21muscatine', 'deeplakes', 41 + 22/60 + 38.9/3600, -(91 + 5/60 + 3.1/3600), rep('Muscatine County IA records reply, Dec 2026', 'Bike repair station - Deep Lakes Park'))
def files21():
    S = 'City of Winooski VT records reply (CSV), Dec 2026'
    for i, r in enumerate(csv.DictReader(open('/mnt/user-data/uploads/Downloads/PublicBikeParking.csv', encoding='utf-8-sig'))): P('winooskivt', f'r{i}', float(r['LAT']), float(r['LONG']), rack(S))
    P('winooskivt', 'rep', 44.490070909933266, -73.1850857623903, rep(S))
    ptsof(gpd.read_file(N21 + 'a1/Kane_County_Bike_Repair_12212026.shp'), 'kanerep', lambda r: rep('Kane County IL records reply (bike repair GIS), Dec 2026'))
    d = gpd.read_file(N21 + 'a5/MC_BikeRoutes/MarquetteBikeRoutes.shp').to_crs(4326)
    dump('marquette_county_wi_routes.json', 'marquettewi', [(r.Route_Name, 'Signed bike route', r.geometry) for r in d.itertuples()], 'Marquette County WI records reply (bike routes GIS), Dec 2026')
    import xml.etree.ElementTree as E
    from shapely.geometry import LineString
    def kml(f):
        ns = '{http://www.opengis.net/kml/2.2}'
        for p in E.fromstring(re.sub(r'(?<=<)(/?)(gx|xsi|atom):|xsi:\w+="[^"]*"', r'\1', open(f, encoding='utf-8').read())).iter(ns + 'Placemark'):
            n = (p.findtext(ns + 'name') or '').strip()
            for l in p.iter(ns + 'LineString'):
                c = [tuple(map(float, x.split(',')[:2])) for x in l.findtext(ns + 'coordinates').split()]
                if len(c) > 1: yield n, LineString(c)
    S = 'Lindon City UT records reply (KMZ), Dec 2026'
    dump('lindon_ut_bike.json', 'lindonut', [(n, 'Shared lane' if 'shared' in n.lower() else 'Bike lane', g) for n, g in kml(N21 + 'a4/doc.kml')] + [(n, 'Multi-use trail', g) for n, g in kml(N21 + 'a6/doc.kml')], S)
    dump('newaygo_dragon_trail_mi.json', 'newaygomi', [('Dragon Trail (Hardy Dam)', 'Mountain bike trail', g) for n, g in kml(N21 + 'a3/doc.kml')], 'Newaygo County MI records reply (KMZ), Dec 2026')
def miss21():
    d = gpd.read_file(AU + 'BikeTrailsPathsAC/BikeTrailsPathsAC.shp').to_crs(4326)
    dump('albany_county_ny_trails.json', 'albanyny', [(r['name'], 'Mountain bike trail' if 'mountain' in str(r['Type']).lower() else 'Multi-use trail', r.geometry) for _, r in d.iterrows() if re.search('bik', str(r['Type']), re.I)], 'Albany County NY records reply (bike trails GIS), Dec 2026')
    d = gpd.read_file(AU + 'independenceor_nr/trails.shp').to_crs(4326)
    dump('independence_or_trails.json', 'independenceor', [('Independence trail', 'Multi-use trail', r.geometry) for r in d.itertuples() if r.existing == 'yes'], 'City of Independence OR records reply (GIS), Dec 2026')
    d = gpd.read_file(AU + 'Leelanau_Trails1/SBHT.shp').to_crs(4326)
    dump('leelanau_sbht_mi.json', 'leelanaumi', [('Sleeping Bear Heritage Trail', 'Multi-use trail', g) for g in d.geometry], 'Leelanau County MI records reply (GIS), Dec 2026')
    d = gpd.read_file(AU + 'Bike/Yellowstone Kelly Heritage Trail.shp').to_crs(4326)
    dump('paradise_ca_ykht.json', 'paradiseca', [('Yellowstone Kelly Heritage Trail', 'Multi-use trail', g) for g in d.geometry], 'Town of Paradise CA records reply (GIS), Dec 2026')
def gis21():
    G = N21 + 'gis/'; from shapely.geometry import shape as sh
    def F(fn): return [(f['properties'], sh(f['geometry'])) for f in json.load(open(G + fn))['features'] if f.get('geometry')]
    dump('anacortes_wa_bikelanes.json', 'anacorteswa', [((p.get('Location_Description') or 'Anacortes bike lane').split(' - ')[0], 'Bike lane', g) for p, g in F('06a574db3b.geojson') if p.get('Type') == 'Bike Lane'], 'City of Anacortes WA records reply (ArcGIS), Dec 2026')
    dump('heber_city_ut_trails.json', 'heberut', [(p.get('NAME') or p.get('TRAILNAME') or p.get('Name') or 'Heber City trail', 'Mountain bike trail' if 'MTB' in str(p.get('TrailNotes')) else 'Multi-use trail', g) for p, g in F('9b18dbeae0.geojson') if p.get('STATUS') == 'ACT' and p.get('TRAILTYPE') in ('PVD', 'GRV') or (p.get('STATUS') == 'ACT' and 'MTB' in str(p.get('TrailNotes')))], 'Heber City UT records reply (trails ArcGIS), Dec 2026')
    lab = {'SUP': 'Shared-use path', 'BL1': 'Bike lane', 'BL2': 'Bike lane', 'MSR': 'Signed bike route', 'MBT': 'Mountain bike trail', 'PS': 'Paved shoulder'}; S = 'City of Wausau WI records reply (Wausau MPO bike map GIS), Dec 2026'
    for p, g in F('dacd41eda8.geojson'): P('wausauwi', p['Name'], g.y, g.x, rep(S, 'Bike repair station - ' + p['Name'].replace(' Fixation', '')))
    S = 'Village of Irvington NY records reply - Westchester County trail system GIS, Dec 2026'
    dump('westchester_ny_trails.json', 'westchesterny', [(p.get('NAME') or p.get('TRAILWAY') or p.get('Name') or 'Westchester trailway', 'Signed bike route' if p['STATUS'] == 'ROUTEXST' else 'Multi-use trail', g) for p, g in F('33444e3837.geojson') if p['STATUS'] in ('PATHEXST', 'ROUTEXST') and p.get('TYPE') != 'sidewalk' and p.get('USES') not in ('pedestrian', 'hiking')], S)
    S = 'City of San Juan Capistrano CA records reply (bikeways & trails GIS), Dec 2026'
    dump('san_juan_capistrano_ca_bike.json', 'sjccaca', [((p.get('NAME') or 'San Juan Capistrano bikeway').title(), {'Class 1': 'Bike path', 'Class 2': 'Bike lane', 'Class 3': 'Signed bike route'}[p['TYPE']], g) for p, g in F('6556b00230.geojson') if p['STATUS'] == 'ACT' and p.get('TYPE')] + [((p.get('NAME') or 'San Juan Capistrano trail').title(), 'Multi-use trail', g) for p, g in F('8ba239bdcf.geojson') if p['STATUS'] == 'ACT' and 'Bike' in str(p['MODE']) and p['OWNER'] != 'PVT'], S)
    S = 'City of Edinburg TX records reply (hike & bike trails GIS), Dec 2026'
    dump('edinburg_tx_bike.json', 'edinburgtx', [(p.get('NAME') or p.get('TRAIL_NAME') or 'Edinburg hike & bike', 'Bike lane' if p['PHASE'] == 'BIKE LANE' else 'Multi-use trail', g) for p, g in F('5593b843ed.geojson') if p['PHASE'] in ('EXISTING', 'BIKE LANE') and p['HB_TYPE'] in ('BOTH', 'BIKE')], S)
    S = 'City of Fridley MN records reply (trails GIS), Dec 2026'
    dump('fridley_mn_trails.json', 'fridleymn', [((p.get('name') or '').strip() or 'Fridley trail', 'Bike lane' if 'Bike Lane' in p['class'] else 'Multi-use trail', g) for p, g in F('0d97c06951.geojson') if p.get('status') == 'CURRENT' and p.get('class') and p['class'].strip() and p['class'] != 'Sidewalk'], S)
    S = 'County of San Luis Obispo CA records reply (existing bikeways 2021 GIS), Dec 2026'
    def cl(p): return 'Bike path' if p['ClassI'] == 'Existing' else 'Bike lane' if p['ClassII'] == 'Existing' else 'Signed bike route' if p['ClassIII'] == 'Existing' else None
    dump('slo_county_ca_bikeways.json', 'slocountyca', [(str(p.get('FULLNAME') or p.get('BikeName') or 'SLO County bikeway').strip().title() or 'SLO County bikeway', cl(p), g) for p, g in F('871c22e4a7.geojson') if cl(p)], S)
def late21():
    B = N21 + 'b/'
    d = gpd.read_file(B + 'aur/Trails.shp').to_crs(4326)
    dump('aurora_ne_trails.json', 'aurorane', [('Aurora trail', 'Multi-use trail', g) for g in d.geometry], 'City of Aurora NE records reply (GIS), Dec 2026')
    d = gpd.read_file(B + 'doug/Trails/Existing_Trails.shp').to_crs(4326)
    dump('douglas_county_nv_trails.json', 'douglasnv', [(r.TRAIL or r.Segment or 'Douglas County path', 'Bike lane' if r.STATUS == 'Bike Lane' else 'Shared-use path', r.geometry) for r in d.itertuples() if r.STATUS in ('Bike Lane', 'Paved Shared-Use Path')], 'Douglas County NV records reply (existing trails GIS), Dec 2026')
    d = gpd.read_file(B + 'dal/BikeTrail.shp').to_crs(4326)
    dump('dallas_county_ia_trails.json', 'dallasia', [(str(r.Name).title() if isinstance(r.Name, str) else 'Dallas County bike trail', 'Multi-use trail', r.geometry) for r in d.itertuples() if r.Status == 'OPEN'], 'Dallas County IA records reply (GIS), Dec 2026')
    d = gpd.read_file(B + 'tracc/TRACC.gdb', layer='Trails').to_crs(4326); L = {'Shared Use Path': 'Shared-use path', 'Marked Bike Lane': 'Bike lane', 'Bike Routes with Signage': 'Signed bike route', 'Bike Routes Wide Shoulder': 'Bike route (wide shoulder)', 'Hiking Mt Bike and Equestrian': 'Mountain bike trail'}
    dump('churchill_county_nv_bike.json', 'churchillnv', [('Churchill County ' + L[r.TYPE].lower(), L[r.TYPE], r.geometry) for r in d.itertuples() if r.TYPE in L], 'Churchill County NV records reply (TRACC GIS), Dec 2026')
    def q(city, rows, src='place named in email, located on OpenStreetMap'):
        S = f'{city} records reply ({src}), Nov-Dec 2026'
        for k, n, la, lo in rows: P('d21b' + re.sub(r'\W', '', city.lower()), n, la, lo, rack(S, 'Bike rack - ' + n) if k == 'r' else rep(S, 'Bike repair station - ' + n))
    q('Norway, ME', [('r', 'Bob Butters Park', 44.213348, -70.546784), ('r', 'Witherell Park', 44.212874, -70.538697)])
    q('Walcott, IA', [('r', 'Water Tower Park', 41.582781, -90.774311)])
    q('DeFuniak Springs, FL', [('r', 'Pat Covell Park 1', 30.721220, -86.133035), ('r', 'Pat Covell Park 2', 30.726860, -86.101776)])
    q('Cresco, IA', [('r', 'Fareway', 43.372054, -92.117918)])
    q('Castle Pines, CO', [('r', 'Pronghorn Park', 39.476294, -104.85591)])
    q('Seal Beach, CA', [('r', 'Marina Park', 33.746324, -118.11029)])
    q('Worcester County, MD', [('r', 'Herring Creek Nature Park', 38.347871, -75.123287), ('r', 'Newark Park', 38.248416, -75.292585)])
    q('Fairfield, ME', [('r', 'Mill Island Park', 44.591588, -69.593535), ('r', "Veterans' Monument Park", 44.588708, -69.598581)])
    q('Lincoln, NE', [('r', 'Center Park Garage bike corral', 40.812841, -96.704794), ('r', 'Haymarket Garage', 40.816521, -96.708930), ('r', 'Cornhusker Garage', 40.811030, -96.703675), ('r', 'Carriage Park Garage', 40.810613, -96.704797)])
    for k, n, a in [('r', 'Red 1 Garage (18 bike lockers)', '555 R Street'), ('r', 'Green 2 Garage', '530 P Street')]: geo2(a, 'Lincoln, NE', 'd21blincolnne', rack('Lincoln, NE records reply (address from the City parking website), Nov-Dec 2026', 'Bike rack - ' + n))
    geo2('701 N 7th St', 'Kansas City, KS 66101', 'd21bkck', rack('Kansas City, KS records reply (City Hall, public address), Dec 2026', 'Bike rack - City Hall'))
    geo2('5 Washburn Rd', 'East Freetown, MA', 'd21bfreetown', rack('Freetown, MA records reply (library, public address), Dec 2026', 'Bike rack - James White Memorial Library'))
def pdf21():
    from shapely.geometry import LineString
    J = json.load(open(N21 + 'pdf_lines.json'))
    dump('forsyth_il_paths.json', 'forsythil', [('Forsyth multi-use path', 'Multi-use path', LineString(c)) for c in J['forsyth']], 'Village of Forsyth IL records reply (bikeways map PDF, traced), Dec 2026')
    dump('new_prague_mn_trails.json', 'newpraguemn', [('New Prague trail', 'Multi-use trail', LineString(c)) for c in J['newprague']], 'City of New Prague MN records reply (trails map PDF, traced), Dec 2026')
def mankato21():
    B = N21 + 'mank/'; S = 'City of Mankato MN records reply #26-3818 (GIS shapefiles), Dec 2026'
    L = {'Dedicated Bike Ln': 'Bike lane', 'Advisory Bike Ln': 'Advisory bike lane', 'Share the Road': 'Signed bike route', 'Mountain Bike': 'Mountain bike trail', 'Off Street Trail': 'Multi-use trail', 'Trail': 'Multi-use trail'}
    d = gpd.read_file(B + 'Trails.shp').to_crs(4326)
    dump('mankato_mn_trails.json', 'mankatomn', [(r.Trail_Name or r.Trail_Syst or 'Mankato trail', L[r.Lane_Type], r.geometry) for r in d.itertuples() if r.geometry is not None and r.Lane_Type in L and (L[r.Lane_Type] != 'Multi-use trail' or r.Trail_Type in ('Paved', 'Bridge'))], S)
    for r in gpd.read_file(B + 'BikeRacks_RepairStations.shp').to_crs(4326).itertuples():
        P('mankatomn', r.TYPE, r.geometry.y, r.geometry.x, rack(S, 'Bike rack - City of Mankato') if r.TYPE == 'Bike Rack' else rep(S, 'Bike repair station - City of Mankato'))
if __name__ == '__main__' and 'MANKATO' in sys.argv:
    run(mankato21); print('points', len(pts), 'bad', bad, pts[:2]); print('added, dup', add_pts.add(pts, 12)); print(R.STAT)
elif __name__ == '__main__' and 'PDF' in sys.argv: run(pdf21)
elif __name__ == '__main__' and 'LATE' in sys.argv:
    run(late21); print('points', len(pts), 'bad', bad); print('added, dup', add_pts.add(pts, 12))
elif __name__ == '__main__' and 'GIS' in sys.argv:
    run(gis21); print('points', len(pts)); print('added, dup', add_pts.add(pts, 12))
elif __name__ == '__main__':
    for f in (files21, miss21, addr21): run(f)
    print('points', len(pts), 'bad', len(bad)); [print('  -', b) for b in bad]
    print('added, dup', add_pts.add(pts, 12)); print(R.STAT)
