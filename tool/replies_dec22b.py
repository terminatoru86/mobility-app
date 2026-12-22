"""Records replies of 22 Dec 2026 (afternoon): linked GIS, georeferenced PDF maps, places named in emails."""
import json, math, re, sys, collections
import geopandas as gpd, numpy as np
from shapely.geometry import LineString, MultiLineString
sys.argv.append('x') if len(sys.argv) < 2 else None
from replies_dec22 import *
from replies_dec21 import geo2, P, pts, bad
D = '/mnt/user-data/uploads/Downloads/'; N = '/tmp/n22/'; DEC = ', Dec 2026'
G = lambda f: json.load(open(D + f'mob_gis_{f}.json'))
ln = lambda x: MultiLineString([[c[:2] for c in p] for p in x['geometry']['paths'] if len(p) > 1]) if x.get('geometry', {}).get('paths') else None
T = lambda v, d: (str(v).strip().title() if v and str(v).strip() not in ('None', 'N/A') else d)
CL = {'I': 'Class I path', 'II': 'Class II bike lane', 'III': 'Class III bike route'}
def lines():
    a, b, c = G('a'), G('b'), G('c')
    dump('buena_park_ca.json', 'buenaparkca', [(T(x['attributes']['RouteName'] or x['attributes']['StreetName'], 'Bikeway'), CL[x['attributes']['RouteClass']], ln(x)) for x in a['bp'] if ln(x)], 'City of Buena Park CA records reply #26-1719 (Bicycle Facilities open data)' + DEC)
    r = [(T(x['attributes']['TrailName'], 'Shared-use trail'), x['attributes']['RouteType'], ln(x)) for x in a['lk0'] if x['attributes']['Bike'] == 'Recommended' and ln(x)]
    r += [(T(x['attributes']['RoadName'], 'Bikeway'), x['attributes']['BikeFacilityType'], ln(x)) for x in a['lk1'] if ln(x)]
    r += [(T(x['attributes']['Name'], 'Bikeway'), x['attributes']['FacilityType'], ln(x)) for x in a['lk2'] if x['attributes']['Manager'] in ('Jefferson County', 'Golden', 'Wheat Ridge', 'Littleton', 'Edgewater', 'Morrison') and ln(x)]
    dump('lakewood_co.json', 'lakewoodco', r, 'City of Lakewood CO records reply #26-1486 (bike facilities GIS)' + DEC)
    dump('marin_county_ca_bikeways.json', 'marinca', [(T(x['attributes']['StreetName'], 'Bikeway'), {'Class I': 'Class I path', 'Class II': 'Class II bike lane', 'Class III': 'Class III bike route', 'Class II / III Hybrid': 'Class II / III hybrid', 'Class IIr': 'Class II buffered or restriped lane', 'Class IV (two-way)': 'Class IV separated bikeway'}[x['attributes']['ExistingBikeClass']], ln(x)) for x in b['mab'] if x['attributes']['ExistingBikeClass'] in ('Class I', 'Class II', 'Class III', 'Class II / III Hybrid', 'Class IIr', 'Class IV (two-way)') and 'SAN RAFAEL' not in str(x['attributes']['Jurisdiction']).upper() and ln(x)], 'County of Marin CA records reply #26-1627 (MarinMap bikeway layer)' + DEC)
    dump('marin_county_ca_trails.json', 'marintrails', [(T(x['attributes']['FENAME'], 'Fire road or trail'), 'Fire road open to bicycles' if x['attributes']['Road_Type'] == 'Fire Road' else 'Trail open to bicycles', ln(x)) for x in b['mat'] if 'Bicyclists' in str(x['attributes']['Use_Type']) and ln(x)], 'County of Marin CA records reply #26-1627 (Marin County Parks published trails)' + DEC)
    U = {'Trails open to bikers and hikers': 'Trail open to bicycles', 'Trails open to mountain bikes only': 'Mountain bike trail'}
    r = [(T(x['attributes']['NAME'], 'Trail'), U[x['attributes']['Legend']], ln(x)) for x in c['sut'] if x['attributes']['Legend'] in U and x['attributes']['MAP_DISPLA'] != 'NO' and x['attributes']['USE_'] == 'Non-motorized' and ln(x)]
    r += [(T(x['attributes']['FullName'], 'Recpath') if x['attributes']['FullName'] != 'Bike Lane' else T(x['attributes']['SharedRdName'], 'Bike lane'), x['attributes']['Type'].replace('On-Street Bike Lane', 'Bike lane'), ln(x)) for x in c['sur'] if ln(x)]
    dump('summit_county_co.json', 'summitco', r, 'Summit County CO CORA reply (Open Space & Trails interactive map GIS)' + DEC)
    d = gpd.read_file(N + 'br/20261222_PIA_SHP_MOBILLity/Rivers Edge Trails.shp').to_crs(4326)
    dump('brunswick_md_rivers_edge.json', 'brunswickmd', [(str(r.Trail_Name), "River's Edge trail", r.geometry) for r in d.itertuples() if r.geometry is not None], 'City of Brunswick MD records reply (GIS)' + DEC)
    p = json.load(open(N + 'pet_out.json'))
    dump('petaluma_ca.json', 'petalumaca', [(k, k, LineString(l)) for k, v in p.items() if k != 'racks' for l in v], 'City of Petaluma CA records reply #26-1347 (Bicycle Facilities map PDF, georeferenced to streets)' + DEC)
    dump('east_brunswick_nj.json', 'eastbrunswicknj', [('East Brunswick bikeway', 'Existing bikeway', LineString(l)) for l in json.load(open(N + 'eb_out.json'))], 'East Brunswick NJ OPRA reply #26-1886 (Bikeway network map, georeferenced to streets)' + DEC)
    dump('grosse_ile_mi.json', 'grosseile', [('Grosse Ile bike path', 'Bike path', LineString(l)) for l in json.load(open(N + 'gi_out.json'))], 'Grosse Ile Township MI records reply #26-100 (Natural Areas and Bike Paths map, georeferenced, approximate)' + DEC)
    t = [LineString(q) for _, n, pa in json.load(open(D + 'mob_tiger.json'))['cs'] if n and re.search('Brainard Ave', n) for q in pa]
    from shapely.ops import linemerge
    t = [LineString([c for c in l.coords if 41.7755 <= c[1] <= 41.7935]) for l in t if sum(41.7755 <= c[1] <= 41.7935 for c in l.coords) > 1]
    dump('countryside_il.json', 'countrysideil', [('Brainard Avenue Shared-Use Path', 'Shared-use path', l) for l in t], 'City of Countryside IL FOIA #2026-0574 (Brainard Ave path, Joliet Rd to 55th St)' + DEC)
def points():
    b = G('b'); S = 'City of Lakewood CO records reply #26-1486 (bike parking inventory)' + DEC
    for x in b['lkp']:
        g, at = x['geometry'], x['attributes']; k = at['Type']
        if k == 'Repair Station': P('lakewoodco', str(at['OBJECTID']), g['y'], g['x'], rep(S, 'Bike repair station')); continue
        t = {'amenity': 'bicycle_parking', 'source': S, 'bicycle_parking': {'Bike Locker': 'lockers', 'Inverted U': 'stands', 'Wheelwell': 'wall_loops', 'Bollard': 'bollard', 'Wave': 'wave'}.get(k, 'rack')}
        if at.get('Capacity'): t['capacity'] = str(at['Capacity'])
        P('lakewoodco', str(at['OBJECTID']), g['y'], g['x'], t)
    d = gpd.read_file(N + 'br/20261222_PIA_SHP_MOBILLity/Bike Racks.shp').to_crs(4326)
    for i, r in enumerate(d.itertuples()): t = rack('City of Brunswick MD records reply (GIS)' + DEC, 'Bike rack - downtown Brunswick'); t['capacity_note'] = f'{r.Count} rack(s)'; P('brunswickmd', str(i), r.geometry.y, r.geometry.x, t)
    for i, (la, lo) in enumerate(json.load(open(N + 'pet_out.json'))['racks']): P('petalumaca', str(i), la, lo, rack('City of Petaluma CA records reply #26-1347 (Bicycle Facilities map, georeferenced)' + DEC, 'Bike rack'))
    for i, (la, lo) in enumerate(json.load(open(N + 'lg_out.json'))['R']): P('losgatosca', str(i), la, lo, rack('Town of Los Gatos CA records reply #26-595 (downtown rack map 2023, georeferenced)' + DEC, 'Bike rack - downtown Los Gatos'))
    for i, (la, lo) in enumerate(json.load(open(N + 'pk_out.json'))): P('parkerco', str(i), la, lo, rack('Town of Parker CO records reply (Downtown Bicycle Racks map, georeferenced)' + DEC, 'Bike rack - downtown Parker'))
    t = json.load(open(D + 'mob_rows_text.json'))['492']['t']; t = t[:t.index('An Excel/CSV')]
    for i, (la, lo) in enumerate(re.findall(r'(41\.\d{4,}), ?(-82\.\d{4,})', t)): P('sanduskyoh', str(i), float(la), float(lo), rack('City of Sandusky OH records reply (coordinates given by email)' + DEC, 'Bike rack - downtown Sandusky'))
    # Berkeley IL: marks on an aerial, scaled between two street corners
    A, B = gref.geocode('Electric Ave & Coolidge Ave, Berkeley, IL'), gref.geocode('Electric Ave & N Taft Ave, Berkeley, IL'); print('berkeley', A, B)
    if A and B and A[4] == B[4] == 'StreetInt':
        c = math.cos(math.radians(A[1])); w = complex((B[0] - A[0]) * c, B[1] - A[1]) / complex(1112 - 30, -(400 - 297))
        for n, x, y, k in (('Kouba Drive', 282, 149, 'r'), ('Gazebo, Taft Avenue', 1083, 331, 'r'), ('1756 Taft Avenue', 1092, 515, 'r'), ('Berkeley Park lot, Prairie Path', 804, 293, 'r'), ('Berkeley Park lot, Prairie Path', 804, 293, 'p')):
            z = complex(x - 30, -(y - 297)) * w; S = 'Village of Berkeley IL records reply (marked map)' + DEC
            P('berkeleyil' + k, n, A[1] + z.imag, A[0] + z.real, rack(S, f'Bike rack - {n} (6 bikes)') if k == 'r' else rep(S, 'Bike repair station - ' + n))
Q = {
 'Voorheesville, NY': [('r', 'Nichols Park', '29 Voorheesville Ave'), ('p', 'Nichols Park', '29 Voorheesville Ave'), ('r', 'Rail Trail Pavilion', '8 Grove St'), ('p', 'Rail Trail Pavilion', '8 Grove St')],
 'San Rafael, CA': [('r', 'Marin Civic Center (Hall of Justice and Admin Building arches)', '3501 Civic Center Dr')],
 'Kenilworth, IL': [('r', 'Kenilworth Park District (7 bikes)', '410 Kenilworth Ave')],
 'Hodgkins, IL': [('r', 'Hodgkins Park District recreation center (2 racks)', '8997 Lyons St'), ('r', 'Kubicki Park', 'Kubicki Park', 1)],
 'Jacksonville, IL': [('r', 'Nichols Park Pool (12 bikes)', 'Nichols Park Pool', 1), ('r', 'Community Park playground (6 bikes)', 'Community Park', 1)],
 'Ferdinand, IN': [('r', 'Old Town Lake (2 racks)', 'Old Town Lake', 1), ('r', 'Forest Park High School gym', 'Forest Park High School', 1)],
 'Garden City, UT': [('r', 'Garden City Park', 'Garden City Park', 1), ('p', 'Highway 30 and 300 West, bike path', 'Highway 30 & 300 West')],
 'Sharon, CT': [('r', 'Town Hall', '63 Main St'), ('r', 'Hotchkiss Library', 'Hotchkiss Library', 1), ('r', 'Veterans Field', 'Veterans Field', 1)],
 'Justice, IL': [('r', 'Justice Park District (about 8 bikes)', 'Justice Park District', 1)],
 'Corydon, IA': [('r', 'Wayne Community High School', 'Wayne Community High School', 1)],
 'Waterville, ME': [('r', 'The Concourse', 'The Concourse', 1)],
 'Santaquin, UT': [('p', 'Prospector View Park Trailhead', 'Prospector View Park', 1)],
 'Carmel-by-the-Sea, CA': [('r', 'Devendorf Park', 'Mission St & 6th Ave'), ('r', 'Forest Hill Park (2 racks)', 'Mission St & 2nd Ave'), ('r', 'Post Office lot', 'Dolores St & 5th Ave'), ('r', 'Sunset Center main lot', 'San Carlos St & 9th Ave'), ('r', 'Sunset Center north lot', 'Mission St & 8th Ave'), ('r', 'Carmel Police Department', 'Junipero St & 4th Ave'), ('m', 'Junipero between 5th and 6th (3 spaces)', 'Junipero St & 5th Ave'), ('m', '6th and Dolores, southwest corner', 'Dolores St & 6th Ave'), ('m', 'Mission and Ocean, southeast corner', 'Mission St & Ocean Ave')],
 'Wilmington, NC': [('r', n, n, 1) for n in ('Hanover Pines Nature Park', 'River Road Park' , 'Long Leaf Park', 'Ogden Park', 'Pages Creek Park Preserve', 'Smith Creek Park', 'Airlie Gardens', 'Myrtle Grove Library')] + [('r', 'Veterans Park', '835 Halyburton Memorial Pkwy'), ('r', 'Northeast Regional Library', '1241 Military Cutoff Rd'), ('r', 'Pine Valley Library', '3802 S College Rd')],
 'Frisco, CO': [('b', 'Rebel Sports', '220 Main St'), ('b', 'Rebel Sports', '1121 Dillon Dam Rd'), ('b', 'Podium Sports', '700 E Main Street'), ('b', 'Epic Mountain Sports', '223 Lusher Ct'), ('b', 'Pioneer Sports', '842 N Summit Blvd')],
 'Dillon, CO': [('b', 'Pioneer Sports', '701 Anemone Trail'), ('b', 'Lake Dillon Bike Rentals', '149 Tenderfoot St'), ('b', 'Sun & Ski Sports', '761 W Anemone Trail'), ('b', 'Norski', '70 River Run Road'), ('b', 'Mountain View Sports', '22869 US-6')],
 'Silverthorne, CO': [('b', '4th Street Ski and Sports', '375 Blue River Parkway'), ('b', 'Blue Valley Sport Rentals', '246 Rainbow Dr')],
 'Breckenridge, CO': [('b', n, q) for n, q in (('Carvers Ski and Bike Rental', '230 N Main St'), ('Elevation', '324 N Main St'), ('Mountain Wave', '600 S Park Ave'), ('Ridden', '520 S Main St'), ('Avalanche Sports', '540 S Main St'), ('Charter Sports', '505 S Main St'), ('Base Mountain Sports', '500 S Park Ave'), ('Black Tie Adventure Rentals', '170 Continental Ct'), ('Alpine Sports', '435 N Park Ave'), ('Breckenridge Ski and Sport', '116 Huron Road'), ('Craniologie / Pedego', '101 N Main St'))],
}
def places():
    for city, rows in Q.items():
        for x in rows:
            k, nm, q = x[:3]; poi = len(x) > 3
            who = 'Summit County CO CORA reply (bike shop list)' if k == 'b' else 'New Hanover County NC records reply' if city == 'Wilmington, NC' else 'County of Marin CA records reply' if city == 'San Rafael, CA' else f'{city} records reply'
            S = who + (' (place named by the office, located by name)' if poi else ' (address given by the office)') + DEC
            t = {'r': lambda: rack(S, 'Bike rack - ' + nm), 'p': lambda: rep(S, 'Bike repair station - ' + nm), 'b': lambda: {'amenity': 'bicycle_rental', 'bicycle_rental': 'shop', 'name': nm, 'source': S}, 'm': lambda: {'amenity': 'motorcycle_parking', 'name': 'Motorcycle parking - ' + nm, 'source': S}}[k]()
            geo2(q, city, 'd22b' + re.sub(r'\W', '', city.lower()) + k, t, maxkm=26 if city in ('Wilmington, NC', 'Dillon, CO') else 9, poi=poi)
if __name__ == '__main__':
    if 'LINES' in sys.argv: lines()
    points(); places()
    print('points', len(pts), 'bad', len(bad)); [print('  -', x) for x in bad]
    if 'ADD' in sys.argv: print('added, dup', add_pts.add(pts, 8))
