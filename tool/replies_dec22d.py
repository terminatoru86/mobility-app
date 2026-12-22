"""Second reading of every reply from 19 Nov to 22 Dec 2026: racks and repair stations named in the text of emails and not on the map yet."""
import sys, re, math
if len(sys.argv) < 2: sys.argv.append('x')
from replies_dec22 import *
from replies_dec21 import geo2, P, pts, bad
DEC = ', Dec 2026'
Q = {
 'Fitzgerald, GA': [('r', '400 block West Central Avenue', '400 W Central Ave'), ('r', '100 block South Main Street', '100 S Main St'), ('r', '201 East Central Avenue', '201 E Central Ave')],
 'Oregon, IL': [('r', 'Nash Recreation Center', 'Nash Recreation Center', 1), ('r', 'Park East', 'Oregon Park East', 1), ('r', 'Fairgrounds Park', 'Fairgrounds Park', 1), ('p', 'Ogle County Courthouse Square', 'Ogle County Courthouse', 1), ('p', 'Oregon Park West', 'Oregon Park West', 1)],
 'Berwyn, IL': [('r', 'Smirz Park', 'Smirz Park', 1), ('r', 'Freedom Park', 'Freedom Park', 1), ('r', 'Proksa Park', 'Proksa Park', 1), ('r', 'Sunshine Park', 'Sunshine Park', 1), ('p', 'Proksa Park', 'Proksa Park', 1)],
 'Avon, OH': [('r', 'Little League Park', '36744 Detroit Road'), ('r', 'Heritage Square Gazebo', '37001 Detroit Road'), ('r', "Every Child's Playground", '36265 Detroit Road'), ('r', 'Traxler Family Arboretum', '3075 Stoney Ridge Road'), ('r', 'Schwartz Road Park', 'Schwartz Road Park', 1), ('r', 'Veterans Memorial Park', 'Veterans Memorial Park', 1), ('r', 'Avon Aquatic Facility', 'Avon Aquatic Facility', 1), ('r', 'Eagle Point Park', 'Eagle Point Park', 1)],
 'Freetown, MA': [('r', 'Hathaway Park', 'Hathaway Park', 1), ('r', 'James White Memorial (Hathaway) Library', 'Hathaway Library', 1)],
 'Rochelle Park, NJ': [('r', 'Municipal Building', '151 W Passaic Street'), ('r', 'Carlock Field', 'Carlock Field', 1)],
 'Adel, IA': [('p', 'Rotary Plaza, Raccoon River Valley Trail', 'Rotary Plaza', 1)],
 'Seal Beach, CA': [('r', 'Eisenhower Park, by the pier', 'Eisenhower Park', 1), ('r', 'Fire Station 48', '3131 N Gate Rd', 2), ('r', 'Marina Park, by the basketball court', 'Marina Park', 1)],
 'Indian River Shores, FL': [('r', 'Beachcomber Lane beach access (4 bikes)', 'Beachcomber Lane & Highway A1A')],
 'Auburn, MA': [('r', 'Pappas Recreational Complex (3 racks)', '203A Pakachoag Street')],
 'Taneytown, MD': [('r', 'Memorial Park (2 racks)', 'Taneytown Memorial Park', 1), ('p', 'Memorial Park (with air pump)', 'Taneytown Memorial Park', 1), ('r', 'Roberts Mill Park', 'Roberts Mill Park', 1), ('p', 'Roberts Mill Park (with air pump)', 'Roberts Mill Park', 1)],
 'Whiteville, NC': [('r', 'Whiteville Recreation Center', '155 Rec Center Drive')],
 'Rolesville, NC': [('r', 'Main Street Park', '200 S Main St'), ('r', 'Town Hall', '502 Southtown Cir'), ('r', 'Mill Bridge Nature Park', '425 Nature Park Dr'), ('r', 'Carlton Pointe Greenway', '250 Virginia Water Dr')],
 'Winder, GA': [('r', 'Jackson Plaza', 'Jackson Plaza', 1), ('r', 'Jones Park', 'Jones Park', 1), ('p', 'Fort Yargo State Park (with air pump)', 'Fort Yargo State Park', 1)],
 'Topeka, KS': [('r', n, n) for n in ('926 NE Chester Ave', '801 NE Poplar St', '1600 NE Quincy St', '120 NW Clay St', '935 NW Western Ave', '943 NW Western Ave', '1800 SE 21st St', '2815 SE 25th St', '3320 SE Dock Dr', '300 SE Lawrence St', '432 SE Norwood St', '4400 SW 10th Ave', '1534 SW Clay St', '1300 SW Jewell Ave', '6715 SW Westview Rd')],
 'Villa Park, CA': [('r', 'City Hall', '17855 Santiago Blvd', 2)],
 'Egg Harbor Township, NJ': [('r', 'Tony Canale Park', 'Tony Canale Park', 1), ('r', 'MK Betterment Park', 'MK Betterment Park', 1)],
 'Fairlee, VT': [('r', 'Town Hall', '75 Town Common Rd', 2), ('r', 'Fairlee Public Library', 'Fairlee Public Library', 1)],
 'Princeton, MA': [('r', 'Thomas Prince School', 'Thomas Prince School', 1)],
 'Saint Anthony, ID': [('r', 'City Hall', '420 N Bridge St'), ('r', "Mayor's Park", '200 W 4th N')],
 'Mentor-on-the-Lake, OH': [('r', 'City Hall', '5860 Andrews Rd', 2), ('r', 'Overlook Beach Park', 'Overlook Beach Park', 1)],
 'Diamondville, WY': [('r', 'Diamondville Park', 'Diamondville Park', 1)],
 'Tobaccoville, NC': [('r', 'Tobaccoville Village Park, by the playground', 'Tobaccoville Village Park', 1)],
 'Tallmadge, OH': [('r', 'Maca Park', '183 Maca Drive')],
 'Bolivar, WV': [('r', 'Bolivar-Harpers Ferry Public Library', 'Bolivar-Harpers Ferry Public Library', 1), ('r', "Children's Park", "Bolivar Children's Park", 1)],
 'Wilber, NE': [('r', 'Saline County Courthouse', '204 S High Street')],
 'Littleton, NC': [('r', 'Post Office', 'Littleton Post Office', 1)],
 'Boxborough, MA': [('r', 'Town Hall', '29 Middle Road', 2), ('r', 'Sargent Memorial Library', '427 Massachusetts Ave', 2)],
 'Leslie, MI': [('r', 'Leslie Library', 'Leslie Library', 1)],
 'Perry, MI': [('r', 'City Hall (2 racks)', '203 W Polly St', 2), ('r', 'Shiawassee District Library - Perry', 'Perry Library', 1)],
 'Dover, OH': [('r', 'Pickleball courts (4 bikes)', '2421 N Wooster Ave'), ('r', 'Ballpark concession stand (4 bikes)', '2300 N Wooster Ave'), ('r', 'Dover Municipal Pool (8 bikes)', '3000 N Tremont Ave'), ('r', 'Memorial Hall (10 bikes)', '410 N Wooster Ave'), ('r', 'City Square corral (4 bikes)', 'N Wooster Ave & W 3rd St'), ('r', 'Walnut and W 3rd corrals (8 bikes)', 'N Walnut St & W 3rd St'), ('r', 'Tuscarawas and W 3rd corral (4 bikes)', 'N Tuscarawas Ave & W 3rd St'), ('r', 'Canal Dover Park entrance (4 bikes)', 'S Wooster Ave & E Front St')],
 'Broadview Heights, OH': [('r', 'City campus', '9543 Broadview Road', 2)],
 'Brook Park, OH': [('r', 'Recreation Center', '17400 Holland Road', 2), ('r', 'MacGovern Park', 'MacGovern Park', 1)],
 'Burbank, CA': [('l', 'Burbank Airport North Metrolink Station (6 lockers)', '3600 N San Fernando Blvd'), ('l', 'Downtown Burbank Station (bike room)', '201 N Front Street')],
 'Harriman, NY': [('p', 'Heritage Trail Harriman trailhead (with air pump)', 'N Main St & River Rd')],
 'Goshen, NY': [('s', 'Orange County Snowboards, Ski & Bike Shop', '1778 Route 17M')],
 'Ashland, MO': [('r', 'Ashland Community Park', '399 N College Street')],
 'Dexter, MI': [('s', 'Destination Cyclery', '3219 Broad St')],
 'Aztec, NM': [('r', 'Aztec Ruins National Monument visitor center', '725 Ruins Road')],
 'Bayfield, WI': [('r', 'Meyers Beach, Apostle Islands National Lakeshore', 'Meyers Beach', 1), ('r', 'Little Sand Bay visitor center', 'Little Sand Bay', 1)],
 'Torrey, UT': [('r', 'Capitol Reef National Park visitor center', 'Capitol Reef National Park Visitor Center', 1), ('r', 'Capitol Gorge trailhead', 'Capitol Gorge Trailhead', 1)],
 'Pawtucket, RI': [('r', 'Old Slater Mill National Historic Landmark', '67 Roosevelt Ave')],
 'San Diego, CA': [('r', 'Cabrillo National Monument (2 racks)', '1800 Cabrillo Memorial Dr', 2)],
 'Montebello, NY': [], 'Shelburne Falls, MA': [],
 'Los Alamos, NM': [('r', 'Mesa Public Library', '2400 Central Ave', 2)],
 'Bainbridge Island, WA': [], 'Elkhart, IA': [],
}
own = [(x[1], x[2], x[3].get('amenity')) for x in json.load(open(add_pts.F))]
for city, rows in Q.items():
    for x in rows:
        k, nm, q = x[:3]; poi = len(x) > 3 and x[3] == 1
        S = f'{city} records reply' + (' (place named in the email, located by name)' if poi else ' (building named in the email, located by its street address)' if len(x) > 3 else ' (address given by the office)') + DEC
        t = {'r': lambda: rack(S, 'Bike rack - ' + nm), 'p': lambda: rep(S, 'Bike repair station - ' + nm), 's': lambda: {'shop': 'bicycle', 'amenity': 'bicycle_shop', 'name': nm, 'source': S}, 'l': lambda: {'amenity': 'bicycle_parking', 'bicycle_parking': 'lockers', 'name': nm, 'source': S}}[k]()
        geo2(q, city, 'd22d' + re.sub(r'\W', '', city.lower()) + k, t, maxkm=35 if city in ('Torrey, UT', 'Bayfield, WI', 'San Diego, CA') else 9, poi=poi)
for n, la, lo in (('Arms Library, Bridge Street and Main Street', 42.604, -72.738), ('Cowell Gymnasium, Maple Street', 42.607, -72.733)): P('shelburnema', n, la, lo, rack('Town of Shelburne MA records reply (coordinates given by email)' + DEC, 'Bike rack - ' + n))
keep = []
for p in pts:
    n = [math.hypot((p[1] - a) * 111, (p[2] - b) * 111 * math.cos(math.radians(a))) for a, b, k in own if k == p[3]['amenity'] and abs(a - p[1]) < .003 and abs(b - p[2]) < .003]
    if n and min(n) < .12: print('  have', p[3].get('name'), p[3]['source'][:30], round(min(n) * 1000), 'm')
    else: keep.append(p)
print('points', len(pts), 'new', len(keep)); [print('  -', x) for x in bad]
if 'ADD' in sys.argv: print('added, dup', add_pts.add(keep, 8))
