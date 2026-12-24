"""23 Dec 2026: places named in the replies received on 22-23 December (racks, repair stations, motorcycle spaces)."""
import sys, re, json, math, subprocess
X = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
sys.path.insert(0, '/home/claude/mob2/tool')
import replies_dec21 as D
from replies_dec21 import *
from replies_dec22 import rack, rep, add_pts
pts.clear(); bad.clear()
DL = '/mnt/user-data/uploads/Downloads/'
T = {
 'Cavendish, VT': [('r', 'Proctorsville Green', 'Depot Street & Main Street, Proctorsville')],
 'Princeton, IL': [('p', 'Zearing Park', 'Zearing Park', 1)],
 'Darien, IL': [('r', 'Smart Oaks Park (8 spaces)', '1500 North Frontage Road'), ('r', 'Lindenwood Park (8 spaces)', '7901 Cass Avenue'), ('r', 'Westwood Park (6 spaces)', '1900 75th Street'), ('r', 'Darien Park District Community Center (4 spaces)', '7301 Fairview Avenue')],
 'Quogue, NY': [('r', 'Quogue Village Beach', '172 Dune Road')],
 'Prior Lake, MN': [('r', n, n, 1) for n in ('Sand Point Beach', 'Lakefront Park', 'Summit Ridge Park', 'Trillium Cove Park', 'Green Oaks Park', 'Oakland Beach Park', 'Memorial Park', 'Willows Park', 'Cardinal Ridge Park')],
 'Colby, WI': [('r', '505 W Spence Street (2 racks, 20 spaces)', '505 W Spence Street')],
 'Moab, UT': [('r', 'Arches National Park Visitor Center', 'Arches National Park Visitor Center', 1)],
 'Mosier, OR': [],
 'Montevideo, MN': [('r', 'Windom Park swimming pool (3 joined racks)', 'Windom Park', 1)],
 'Buchanan, NY': [('r', '218 Westchester Avenue', '218 Westchester Avenue'), ('r', '200 Westchester Avenue', '200 Westchester Avenue')],
 'Barnet, VT': [('p', 'Barnet Public Library', '147 Church Street')],
 'Carson City, MI': [('r', 'Haradine Park (2 or 3 racks)', 'Haradine Park', 1)],
 'Central Point, OR': [('r', 'City Hall', '140 S 3rd Street')],
 'Mountain View, MO': [],
 'Sycamore, IL': [('r', 'Sycamore Community Center (4 racks)', 'Sycamore Park District Community Center', 1)],
 'Traverse City, MI': [('r', n, n, 1) for n in ('Natural Education Reserve', 'Medalie Park', 'Beitner Park', 'Camp Greilick')],
 'Otsego, MN': [('r', 'Prairie Park', '8899 Nashua Ave NE'), ('r', 'Friedrich Park', "7675 O'Brian Ave NE"), ('r', "Carrick's Landing", "Carrick's Landing", 1)],
 'Round Rock, TX': [('r', 'Bob Bennett Service Center (1 rack, holds 12)', '3400 Sunrise Road'), ('r', 'Griffith Building (2 racks, hold 12)', '216 E Main Street'), ('r', 'Intermodal Ticket Booth (3 racks, hold 6)', '300 W Bagdad Avenue'), ('r', 'Library Parking Garage (2 racks, hold 20)', '200 E Liberty Street'),
   ('r', 'Allen R. Baca Center', '301 W Bagdad Avenue'), ('r', 'Bradford Park', '2615 Andres Way'), ('r', 'Clay Madsen Recreation Center', '1600 Gattis School Road'), ('r', 'Frontier Park', '1804 Frontier Trail'), ('r', 'High Country Park', '2910 Flower Hill Drive'), ('r', 'Lake Creek Pool', '800 Deerfoot Drive'), ('r', 'Meadow Lake Park', '2901 Settlement Drive'), ('r', 'Micki Krebsbach Pool', '301 Deep Wood Drive'),
   ('r', 'Old Settlers Park, Cy Young Complex', '3300 Aten Loop'), ('r', 'Old Settlers Park, Gold Glove Complex', '3440 Aten Loop'), ('r', 'Old Settlers Park, Hall of Fame Complex', '3449 Aten Loop'), ('r', 'Old Settlers Park, Silver Slugger Complex', '2101 Harrell Parkway'), ('r', 'Rabb Park', '151 N A W Grimes Boulevard'), ('r', 'Round Rock West Park', '500 Round Rock West Drive'), ('r', 'Stella Park', '803 Nancy Drive')],
 'Franklin Park, IL': [('r', 'Birch Park (7 bikes)', 'Birch Park', 1), ('r', 'Maple Park (3 racks, 6 bikes)', 'Maple Park', 1), ('r', 'Championship Park', 'Championship Park', 1), ('r', 'Ice Arena (3 racks)', 'Franklin Park Ice Arena', 1), ('r', 'James Park (7 bikes)', 'James Park', 1)],
 'Plymouth, MI': [('r', 'Penniman & Harvey (4 spaces)', 'Penniman Ave & N Harvey St'), ('r', 'Ann Arbor Trail & Harvey (2 spaces)', 'W Ann Arbor Trail & S Harvey St'), ('r', 'Wing & Harvey (11 spaces)', 'Wing St & S Harvey St'), ('r', 'Wing & Forest (12 spaces)', 'Wing St & Forest Ave'), ('r', 'Ann Arbor Trail & Main (southwest and northeast corners, 10 spaces)', 'W Ann Arbor Trail & S Main St'), ('r', 'Ann Arbor Trail & Deer', 'W Ann Arbor Trail & Deer St'), ('r', 'The Gathering (11 spaces)', '316 S Main Street'), ('r', 'Penniman & Union', 'Penniman Ave & Union St'), ('r', 'Plymouth District Library (18 spaces)', '223 S Main Street'), ('r', 'City Hall porch (10 spaces)', '201 S Main Street')],
}
def run():
    for city, rows in T.items():
        for x in rows:
            k, nm, q = x[:3]; poi = len(x) > 3
            S = f'{city} records reply (' + ('place named in email, located by name' if poi else 'address given by email') + '), Dec 2026'
            t = rack(S, 'Bike rack - ' + nm) if k == 'r' else rep(S, 'Bike repair station - ' + nm)
            geo2(q, city, 'd23' + re.sub(r'\W', '', city.lower()) + k, t, maxkm=16 if city in ('Moab, UT', 'Traverse City, MI', 'Cavendish, VT', 'Barnet, VT') else 9, poi=poi)
    S = 'Rockland, ME records reply (coordinates given by email), Dec 2026'
    for i, (a, b) in enumerate([(44.105773, -69.109421), (44.105776, -69.109298), (44.106236, -69.109514), (44.106260, -69.109404)]):
        P('d23rocklandmc', str(i), a, b, {'amenity': 'motorcycle_parking', 'name': 'On-street motorcycle parking', 'capacity': '1', 'source': S})
    for c, k, n, y, x in [('Quogue, NY', 'r', 'Village Green', 40.8163473, -72.6084851), ('Mosier, OR', 'r', 'Totem Park', 45.6836751, -121.3981132), ('Mosier, OR', 'r', "Brenna's Mosier Market", 45.6833137, -121.3979982), ('Traverse City, MI', 'r', 'Civic Center', 44.7614076, -85.5911868), ('Traverse City, MI', 'p', 'Civic Center', 44.7614076, -85.5911868), ('Mountain View, MO', 'r', 'Library', 36.9941516, -91.7018302), ('Franklin Park, IL', 'r', 'North Park (4 racks, 28 bikes)', 41.9454815, -87.8768711), ('Plymouth, MI', 'r', 'Central Parking Deck (4 spaces)', 42.370655, -83.4703678)]:
        S = f'{c} records reply (place named in email, located by name), Dec 2026'
        P('d23n' + re.sub(r'\W', '', c.lower()) + k, n, y, x, rack(S, 'Bike rack - ' + n) if k == 'r' else rep(S, 'Bike repair station - ' + n))
    tucson()
def tucson():
    """Racks the City gave out (PRR 17433): name, address, type, number."""
    import csv, io, os
    t = subprocess.run(['pdftotext', '-layout', DL + 'Master Bike Rack Distribution Tracking Form Total.pdf', '-'], capture_output=True, text=True).stdout
    rows = {}
    for l in t.split('\n'):
        m = re.match(r'^(\S.*?)\s{2,}(\d+ .*?)(?:,? +Tucson.*?|\s{2,}.*?)?\s+(U Rack|Corral)?\s*(\d{1,2})$', l)
        if not m or 'Oro Valley' in l: continue
        ad = re.sub(r'(#|Ste|Suite).*', '', m[2]).split(',')[0].strip(); z = re.search(r'AZ (857\d\d)', l)
        r = rows.setdefault(ad.lower(), [m[1].strip(), ad, z[1] if z else '', 0, m[3] or '']); r[3] += int(m[4])
    rows = list(rows.values()); print('Tucson rows', len(rows))
    f = '/tmp/ml/w/tuc.csv'; csv.writer(open(f, 'w')).writerows([[i, r[1], 'Tucson', 'AZ', r[2]] for i, r in enumerate(rows)])
    o = subprocess.run(['curl', '-s', '-m', '280', '--form', 'addressFile=@' + f, '--form', 'benchmark=Public_AR_Current', 'https://geocoding.geo.census.gov/geocoder/locations/addressbatch'], capture_output=True, text=True).stdout
    n = 0
    for r in csv.reader(io.StringIO(o)):
        if len(r) > 5 and r[2] == 'Match':
            x, y = map(float, r[5].split(',')); q = rows[int(r[0])]; n += 1
            P('d23tucson', q[1], y, x, rack('City of Tucson AZ records reply PRR 17433 (racks given out by the city, address), Dec 2026', f'Bike rack - {q[0]} ({q[3]} {"corral units" if q[4] == "Corral" else "racks"})' if q[3] > 1 else 'Bike rack - ' + q[0]))
    print('Tucson located', n)
def near(m=60):
    R = json.load(open('../data/user_official.json')); G = {}
    for r in R: G.setdefault((round(r[1], 2), round(r[2], 2)), []).append(r)
    keep = []; dup = []
    for p in pts:
        a = p[3].get('amenity'); h = None
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for r in G.get((round(round(p[1], 2) + i * .01, 2), round(round(p[2], 2) + j * .01, 2)), []):
                    if r[3].get('amenity') == a and math.hypot((r[1] - p[1]) * 111000, (r[2] - p[2]) * 111000 * math.cos(math.radians(p[1]))) < m: h = r
        (dup if h else keep).append((p, h))
    return keep, dup
if __name__ == '__main__':
    import os; os.chdir('/home/claude/mob2/tool')
    run(); print(len(pts), pts[0]); print('BAD'); [print(' ', b) for b in bad]
    k, d = near(); print('new', len(k), 'near an existing one', len(d))
    for p, h in d: print('  dup', p[3].get('name'), '|', h[3].get('name'), '|', h[3].get('source'))
    if 'ADD' in X: print(add_pts.add([p for p, _ in k], 8))
