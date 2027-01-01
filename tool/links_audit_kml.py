"""31 Dec 2026, audit of every link the offices put in their replies: Google My Maps made by towns, trail groups and visitor bureaus.   python3 tool/links_audit_kml.py <folder> <folder with .kml> write"""
import sys, os, html
D_ = sys.argv[2]
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec31h.py')).read(); exec(_s[_s.index('import sys, os'):_s.index("NP = 'Position")])
def K(i, folder='.'):
    for f in re.split('<Folder>', open(f'{D_}/{i}.kml', encoding='utf-8').read())[1:]:
        fn = html.unescape(re.sub(r'<!\[CDATA\[|\]\]>', '', re.search('<name>(.*?)</name>', f, re.S).group(1)))
        if not re.search(folder, fn): continue
        for p in re.findall(r'<Placemark>(.*?)</Placemark>', f, re.S):
            n = re.search('<name>(.*?)</name>', p, re.S); n = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<!\[CDATA\[|\]\]>', '', n.group(1) if n else ''))).strip()
            ds = re.search('<description>(.*?)</description>', p, re.S); ds = ds.group(1) if ds else ''
            for c in re.findall(r'<coordinates>(.*?)</coordinates>', p, re.S):
                yield fn, n, ds, [tuple(map(float, q.split(',')[:2])) for q in c.split()], '<LineString>' in p
MU, BL, RT, MT = 'Shared-use path', 'Bike lane', 'Bike route', 'Mountain bike trail'
sg = lambda n: re.sub(r'\s*\([^)]*\)', '', n).strip()
go('riverside_mo', 'City of Riverside MO', [({'Linear': 'Linear Park Trail', 'Horizons Pkwy': 'Horizons Parkway Trail', 'Vivion Rd Trail': 'Vivion Road Trail', 'Trail Extension': 'Vivion Road Trail', 'Missouri Riverfront': 'Missouri Riverfront Trail', 'MRT to Trailhead': 'Missouri Riverfront Trail', 'MRT to EHY': 'Missouri Riverfront Trail', '0.8onMRTtoEHY': 'Missouri Riverfront Trail', '152HwyTrail': 'Highway 152 Trail', 'SouthernPlattePass': 'Southern Platte Pass Trail', 'PlatteLandingPark': 'Platte Landing Park Trail', 'EnglishLandingS': 'English Landing Park Trail', 'EnglishLandingN': 'English Landing Park Trail', 'RennerBrennerPark': 'Renner Brenner Park trail', 'RennerBrenner2': 'Renner Brenner Park trail'}.get(sg(n), 'E.H. Young Park trail' if 'EHYoung' in n else sg(n)), MU, c) for f, n, d, c, L in K('1mdxL-q4_fVqRzdOMA7syVpwZm481yIKd') if L and 'Sidewalk' not in n and 'KCK' not in n])
SB = {'67': 'GA 67', 'Zetterower': 'Zetterower Avenue', 'Georgia Ave.': 'Georgia Avenue', 'Brampton/Bermuda Run': 'Brampton Avenue / Bermuda Run Road', 'E. Main St.': 'East Main Street', 'Brannen St. Ext': 'Brannen Street Extension', 'Beasley Rd.': 'Beasley Road', 'Chandler Dr.': 'Chandler Drive', 'Old Register': 'Old Register Road', 'S&S': 'S&S Greenway'}
go('statesboro_ga', 'City of Statesboro GA bike map', [(SB.get(n.strip(), n.strip()) + (' (planned)' if 'Capital' in f else ''), {'Sharrows': 'Shared lane markings'}.get(f, BL), c) for f, n, d, c, L in K('1RgkIDfPyh6vv2Ats8rWSpwj_9jTgr_I', 'Established|Capital|Sharrow') if L and n != 'Line 4'])
CT_ = {'Bike Lane': BL, 'Paved Shoulder': 'Paved shoulder', 'SUP': MU, 'Sharrow': 'Shared lane markings', 'Greenway': MU, 'Bike Lane/SUP': MU, 'Sidewalk/Bike Lane': BL, 'Sidewalk/Paved Shoulder': 'Paved shoulder', 'Paved Shoulder/SUP': MU}
go('collier_county_fl_mpo', 'Collier MPO FL bicycle and pedestrian master plan map', [('', CT_[n], c) for f, n, d, c, L in K('1wxr44WtN36eB7L2pyADkJ0gyryDpOR4', 'Existing') if L and n in CT_], True)
go('collier_county_fl_planned', 'Collier MPO FL funded projects', [(street(re.search(r'Major_Road (.*?) ?<br>', d).group(1)) + ' (planned)', MU if 'SUP' in n else BL if 'Bike Lane' in n else 'Paved shoulder', c) for f, n, d, c, L in K('1wxr44WtN36eB7L2pyADkJ0gyryDpOR4', 'Programmed') if L and re.search('SUP|Bike|Shoulder', n) and re.search(r'Major_Road \S', d)])
go('madison_wi_loops', 'Destination Madison WI, Madison by Bike', [(re.sub(' Route$', '', n), RT, c) for f, n, d, c, L in K('1UhRi4xdh2kLRXz5opFmqbCzYJBI_vzQ') if L])
go('hanover_nh_loops', 'Hanover NH Bike-Walk Committee', [({'There': 'Wheelock Street bikeway ride', 'MEDIU': 'Wheelock and Greensboro Road loop', 'LONG ': 'Wheelock, Greensboro and Dogford Road loop'}[n[:5]], RT, c) for f, n, d, c, L in K('1MqJN6gEgISz9TzaYze_sW9p-pASIhT4') if L])
go('east_grand_rapids_mi', 'City of East Grand Rapids MI trails map', [(n if 'rail' in n else 'Reeds Lake Trail', MU, c) for f, n, d, c, L in K('1Bba0LpsgnpcyLouY2d5aSmS6GK-x5lQv', 'Reeds Lake Trail') if L])
for a, nm in (('1WgOJfFmZ-GTvHCInmaXFJ8b9F6Q0zX0C', 'Neal Smith Trail'), ('1crpqvkF9mwqbRtLhvEToqu2DagxN1lwM', 'Waveland Trail'), ('1WZiORMF03qbnRBm_TmeowT6UEU6sEAKt', 'John Pat Dorrian Trail')): go('des_moines_' + nm.split()[0].lower(), 'City of Des Moines IA', [(nm, MU, c) for f, n, d, c, L in K(a) if L])
B_ = {'Off Road Trail': MU, 'Sidepath': 'Side path', 'Local Road Route': RT, 'Local Road Bike Route': RT, 'Busy Road Route': RT}
go('bridge_to_bay_mi', 'Bridge to Bay Trail MI', [('Bridge to Bay Trail', B_[n.replace('Alternate - ', '').strip()], c) for f, n, d, c, L in K('1vcprF0MswPNrjuGpxHGP1fgZRPDclVl6', 'Bikeways') if L and n.strip() in B_])
def pt(i, folder, kind, name, src):
    for f, n, d, c, L in K(i, folder):
        if not L: P(c[0][1], c[0][0], kind(f, n), name(f, n), src + ' (map linked in a records reply), Dec 2026')
pt('1d1NI_xfTFgcw-S4_Z4HPNwxOIkjT3Co', '.', lambda f, n: 'fix', lambda f, n: 'Bike repair station, ' + n.replace('Rd.', 'Road').replace('Blvd.', 'Boulevard'), 'City of Agoura Hills CA')
pt('1L1BMz0LOA8DxBP41C4DgUV9PnmqpIL0l', '.', lambda f, n: 'fix', lambda f, n: 'Bike repair station, Libertyville', 'Village of Libertyville IL')
pt('1q7HIVzXwxP3zERDPQegCXnyfEZHOqQE', 'Bike Racks', lambda f, n: 'fix' if 'repair' in n else 'rack', lambda f, n: n.replace('Bike Racks - Corner', 'Bike racks, corner').replace('Bike Rack - ', 'Bike rack, '), 'Village of Scarsdale NY')
addpts()
