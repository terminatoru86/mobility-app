"""31 Dec 2026, files released on the offices' records portals: Merced, Roseville and Arcata CA; Coral Springs, Ormond Beach and Miramar FL; North Myrtle Beach SC; Enumclaw, Federal Way, Battle Ground and Lynden WA; Grays Harbor County WA;
Chapel Hill and Charlotte NC; Gresham OR; Tempe AZ; Midlothian and Seabrook TX; San Marcos CA. Left out: proposed and future lines, sidewalks, walking-only trails, apartment racks, the Coral Springs street layer (no word on which streets have lanes).
python3 tool/maps_dec31h.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nS = 'City of Dublin")[0]
exec(_h)
_m = open('tool/replies_dec30_maps.py').read(); exec('from shapely.geometry import LineString, box\n' + _m[_m.index('def roads'):_m.index('# --- St. Joseph')])
BL = 'Bike lane'; X = '/home/claude/p31/x/'
def G(p, crs=None, **k):
    d = gpd.read_file(X + p, **k); d = d.set_crs(crs, allow_override=True) if crs else d
    return [(r, l) for r in d.to_crs(4326).to_dict('records') if r['geometry'] is not None and not r['geometry'].is_empty for l in ([r['geometry']] if r['geometry'].geom_type in ('LineString', 'Point') else r['geometry'].geoms)]
C = lambda l: [(c[0], c[1]) for c in l.coords]
z_ = lambda v: '' if v is None or str(v) in ('nan', 'None', 'NaT', '<NA>') else str(v).strip()
def street(n):
    n = TT(n.title())
    for p, q in ((r'\bAv\b', 'Ave'), (r'\bBl\b', 'Blvd'), (r'\bPky\b', 'Pkwy'), (r'\bWy\b', 'Way')): n = re.sub(p, q, n)
    return n
def P(a, b, kind, n, src, cap=None, **x):
    t = R_(n, None, src, str(cap) if cap else None) if kind == 'rack' else F_(n, None, src) if kind == 'fix' else {'amenity': kind, 'name': n, 'access': 'yes', 'source': src}
    t.update(x); point(round(a, 6), round(b, 6), t)
def cen(ad):
    import urllib.request, urllib.parse
    try: m = json.load(urllib.request.urlopen('https://geocoding.geo.census.gov/geocoder/locations/onelineaddress?' + urllib.parse.urlencode(dict(address=ad, benchmark=4, format='json')), timeout=60))['result']['addressMatches']
    except Exception as e: m = []
    return (m[0]['coordinates']['y'], m[0]['coordinates']['x']) if m else print('  no address', ad)
NP = 'Position from the address or the place name, not surveyed'
# points
S = 'City of Roseville CA GIS (records release PRR-2026-1673), Dec 2026'; n = 0
for r, g in G('Bike_Racks_Roseville_2/Bike_Racks_Roseville_20261202.shp'):
    nt = z_(r['Notes']); lk = z_(r['Rack_Type']) == 'locker'
    if re.search(r'(?i)\bapt|apartment|condo|clubhouse|resident', nt): continue
    nm = nt if nt and len(nt) < 40 and not re.search(r"(?i)should|image|view|possib|can't|cant|count|behind|clear|maybe|looks|rack|street", nt) else street(z_(r['Address']))
    t = R_(('Bike lockers, ' if lk else 'Bike rack, ') + nm, 'BikeLink' if z_(r['Owner']) == 'bikelink' else None, S, str(int(r['Capacity'])) if z_(r['Capacity']) and r['Capacity'] > 0 else None, 'lockers' if lk else 'stands')
    if z_(r['Owner']) == 'private': t['access'] = 'customers'
    point(round(g.y, 6), round(g.x, 6), t)
P(38.735, -121.29039, 'fix', 'Bike repair station with air pump, Dry Creek Greenway East Trailhead (opening soon, spring 2027)', S, note=NP)
S = 'Town of Chapel Hill NC bicycle parking inventory (records release PRR-2026-321), Dec 2026'
for r, g in G('PRR-2026-321/PRR-2026-321/Places.shp', encoding='latin1'):
    if z_(r['ResourceTy']) not in ('0', '') or z_(r['LandUse']) in ('Mid residential', 'High residential', 'Low residential'): continue
    c = r['Capacity']; t = R_('Bike rack, Chapel Hill' + {'Institutional': ' (institutional building)', 'Town center': ' town center', 'Park': ' park'}.get(z_(r['LandUse']), ''), None, S, str(int(c)) if c and c > 0 else None)
    if z_(r['WxProtect']) == 'Yes': t['covered'] = 'yes'
    point(round(g.y, 6), round(g.x, 6), t)
S = 'Town of Chapel Hill NC records reply PRR-2026-321, Dec 2026'
for a, b, n in ((35.91356, -79.05425, 'East Franklin Street bus stop at Carolina Coffee Shop'), (35.90975, -79.0697, 'Libba Cotten Bikeway entrance by the ArtsCenter'), (35.891497, -79.057845, 'Morgan Creek trailhead'), (35.91067, -79.0477, 'between the Student Union and Davis Library')): P(a, b, 'fix', 'Bike repair station, ' + n, S, note=NP)
c = cen('7300 Millhouse Rd, Chapel Hill, NC 27516') or (35.973105, -79.075998); P(*c, 'fix', 'Bike repair station, Chapel Hill Police Department', S, note=NP)
for a, b, n in ((35.914743, -79.054762, '125 East Rosemary Deck'), (35.9146, -79.054137, 'Wallace Deck'), (35.912938, -79.058227, '140 West Garage'), (35.91063, -79.06175, '415 West Franklin Lot')):
    P(a, b, 'rack', 'Bike rack, ' + n, S, note=NP); P(a, b, 'motorcycle_parking', 'Motorcycle parking, ' + n, S, note=NP)
S = 'City of Gresham OR GIS (records release 2026-457), Dec 2026'
for r, g in G('Bike_Racks2/Bike Racks/BikeRacks_20250521.shp'):
    ad = re.sub(r'\s*-\s*\d+\b|\s*/WI\b', '', z_(r['LOCATION'])); c = int(r['NUM_BIKES'] or 0) if z_(r['NUM_BIKES']) else 0
    P(g.y, g.x, 'rack', 'Bike rack, ' + (street(ad).replace('Nw ', 'NW ').replace('Ne ', 'NE ').replace('Se ', 'SE ').replace('Sw ', 'SW ') if re.match(r'[1-9]\d* ', ad) else 'Gresham'), S, c or None, **({} if z_(r['OWNER']) == 'P' else {'access': 'customers'}))
S = 'City of Arcata CA GIS (records release 101-PRR-2026), Dec 2026'; K = 'GIS_101-PRR-2026/101-PRR-2026.gdb'
for r, g in G(K, layer='BikeRacks'):
    if z_(r['FieldStatus']) == 'Proposed': continue
    P(g.y, g.x, 'rack', 'Bike rack, ' + ('Cal Poly Humboldt' if 'Poly' in z_(r['Owner']) else 'Arcata'), S)
for r, g in G(K, layer='BikeShareLocations'):
    if r['STATUS'] == 'EXISTING': P(g.y, g.x, 'bicycle_rental', 'Bike share station, Arcata', S)
S = 'City of Tempe AZ bus stop bike loops (records release GEN-2026-1072), Dec 2026'
import subprocess
tx = subprocess.run(['pdftotext', '-layout', '/mnt/user-data/uploads/Downloads/TransitBikeLoops.pdf', '-'], capture_output=True, text=True).stdout; k = 0
for m in re.finditer(r'^\s*\d+\s+(.+?)\s{2,}(33\.\d+), ?(-111\.\d+)\s+(\d+)\s*$', tx, re.M):
    P(float(m[2]), float(m[3]), 'rack', 'Bike loop, bus stop ' + re.sub(r'\s*&\s*(FS|NS|MB)\s+', ' at ', re.sub(r'^([NSEW])B ', '', m[1])).replace(' Av', ' Ave').replace('Avee', 'Ave'), S, int(m[4]) * 2); k += 1
print('Tempe loops', k)
q = cross((-111.93, 33.335, -111.88, 33.352), '%Citation', '%Kenwood') or cross((-111.93, 33.335, -111.88, 33.352), '%Secretariat', '%Kenwood'); print('Tempe station near', q)
P(33.3461, -111.9021, 'fix', 'Bike repair station, Country Club Way path north of Citation Lane', 'City of Tempe AZ (map in records release GEN-2026-1072), Dec 2026', note='Position read from the map picture the city sent')
S = 'City of Merced CA (records release: municipal code list of on-street motorcycle spaces), Dec 2026'; bb = (-120.50, 37.29, -120.46, 37.32)
for a, b, dy, dx, sd in (('%Canal St', '%18th', -25, 1, 'Canal and 18th'), ('%Canal St', '%Main', 25, -1, 'Canal and Main'), ('%M St', '%Main', -25, 1, 'M and Main'), ('%N St', '%16th', 138, 1, 'N and 16th'), ('%N St', '%18th', -127, 1, 'N and 18th (east side)'), ('%N St', '%18th', -177, -1, 'N and 18th (west side)'), ('%N St', '%Main', 10, -1, 'N and Main')):
    c = cross(bb, a, b)
    if c: P(c[1] + dy * .3048 / 111000 * .86, c[0] + dy * .3048 / 89000 * .5 + dx * 6 / 89000, 'motorcycle_parking', 'Motorcycle parking, ' + sd + ' Streets', S, note='Position measured from the corner named in the code')
    else: print('  no corner', sd)
S = 'City of Charlotte NC Bicycle Program installations (records release PRR-10994-2026), Dec 2026'
import openpyxl
for r in list(openpyxl.load_workbook('/mnt/user-data/uploads/Downloads/Bike_Parking_Tracking_Pre2022.xlsx', data_only=True).active.iter_rows(values_only=True))[1:]:
    loc, ad, nr, sp = z_(r[2]), z_(r[3]), z_(r[4]), z_(r[5])
    if not re.match(r'\d+(-\d+)? ', ad): ad = re.sub(r'^Corner of ', '', ad)
    c = cen(re.sub(r'^(\d+)-\d+', r'\1', ad).replace('Charlotte, NC 28209', '') + ', Charlotte, NC') if re.match(r'\d', ad) else None
    if c and not re.search(r'(?i)condomin|apartment', loc): P(*c, 'rack', 'Bike rack, ' + loc.replace('Propserity', 'Prosperity').replace(' placemeking', '').replace(' placemaking', ''), S, sp or None, note=NP)
S = 'City of Battle Ground WA records reply CPR2026-414, Dec 2026'
for a, b, n in ((45.779738, -122.53911, 'City Hall'), (45.781212, -122.52729, 'Event Center'), (45.781407, -122.53197, 'Central Park, East Main Street'), (45.776879, -122.54111, 'Kiwanis Park')): P(a, b, 'rack', 'Bike rack, ' + n, S, note=NP)
for ad in ('611 E Main St', '802 E Main St'):
    c = cen(ad + ', Battle Ground, WA 98604')
    if c: P(*c, 'rack', 'Bike rack, ' + ad, S, note=NP)
c = cross((-122.54, 45.775, -122.525, 45.785), '%Main', '%2nd Ave')
if c: P(c[1] - .0001, c[0] - .0001, 'rack', 'Bike rack, East Main Street and SE 2nd Avenue', S, note=NP)
c = cen('400 Front St, Lynden, WA 98264')
if c: P(*c, 'fix', 'Bike repair station with air pump, 4th and Front Streets plaza', 'City of Lynden WA records release, Dec 2026', **{'service:bicycle:pump': 'yes', 'note': NP})
P(33.137339, -117.20149, 'fix', 'Bike repair station, Bradley Park bike park', 'City of San Marcos CA records release PRA-2026-1152, Dec 2026', note=NP)
c = cen('104 W Avenue E, Midlothian, TX 76065')
if c: P(*c, 'rack', 'Bike racks (2), Midlothian City Hall', 'City of Midlothian TX records reply 2026-1010, Dec 2026', note=NP)
lg = [l for n, k, l in LN('midl_tr', lambda p: (p['Park'], MU)) if n == 'Lake Grove Trail']
if lg: m = lg[0][len(lg[0]) // 2]; P(m[1], m[0], 'fix', 'Bike repair station, Lake Grove Trail', 'City of Midlothian TX records reply 2026-1010, Dec 2026', note='On the trail; the exact spot was not given')
addpts()
go('midlothian_tx', 'City of Midlothian TX trails layer (named in the records reply 2026-1010), Dec 2026', LN('midl_tr', lambda p: (p['Park'] + ('' if 'Trail' in p['Park'] else ' trail'), MU)))
# lines
go('merced_ca_dec31', 'City of Merced CA GIS (records release), Dec 2026', [('Merced bike path' if r['BIKECLASS'] == 1 else '', {1: MU, 2: BL}.get(r['BIKECLASS'], RT), C(l)) for r, l in G('merced_e.shp') if z_(r['STATUS'])], True)
go('coral_springs_fl', 'City of Coral Springs FL GIS (records release), Dec 2026', [('', MU, C(l)) for r, l in G('coral_paths.shp', 2881) if z_(r['Exist_Prop']) in ('Existing Bikepath', 'Complete', 'Existing')], True)
go('ormond_beach_fl', 'City of Ormond Beach FL GIS (records release, given as is), Dec 2026', [('', MU, C(l)) for r, l in G('ormond.shp')], True)
go('miramar_fl', 'City of Miramar FL GIS (records release), Dec 2026', [(street(z_(r['d_STREETNA'])), BL, C(l)) for r, l in G('MiramarBikeLanes_2026/MiramarBikeLanes_2026.shp')])
go('north_myrtle_beach_sc', 'City of North Myrtle Beach SC bike routes 2020 (records release FOIA-2026-654), Dec 2026', [('', RT, C(l)) for r, l in G('nmb.shp')], True)
go('enumclaw_wa', 'City of Enumclaw WA GIS (records release PRR-2026-289), Dec 2026', [('Enumclaw trail', MU, C(l)) for r, l in G('enumclaw.shp') if z_(r['Layer']) == 'Trail-Existing'])
go('roseville_ca', 'City of Roseville CA GIS (records release PRR-2026-1673), Dec 2026', [(TT(z_(r['BIKEROUTEN']).title()), MU if re.search(r'(?i)trail|path|greenway', z_(r['BIKEROUTEN'])) else BL if re.search(r'(?i)lane', z_(r['BIKEROUTEN'])) else RT, C(l)) for r, l in G('BikeRoutes_Roseville_2/BikeRoutes_Roseville_20261202.shp') if r['STATUS'] == 'EXISTING' and z_(r['BIKEROUTEN'])])
ft = {'Bike Lane': BL, 'Paved Greenway': MU, 'Unpaved Greenway': 'Unpaved greenway', 'Sharrows': RT}
go('chapel_hill_nc', 'Town of Chapel Hill NC GIS, Aug 2026 (records release PRR-2026-321), Dec 2026', [(z_(r['Label']).replace('TM THE', 'The').title() if z_(r['Label']).isupper() else z_(r['Label']), ft[r['FeatureTyp']], C(l)) for r, l in G('PRR-2026-321/PRR-2026-321/August_2026_TOCH_Bike_Facilities.shp')], True)
gt = {'Lane': BL, 'Multi': MU, 'SR_LV': RT, 'SR_MV': RT}
go('gresham_or', 'City of Gresham OR GIS (records release 2026-457), Dec 2026', [(re.sub(r'\b([NS][EW]) ', lambda m: m[1].upper() + ' ', street(z_(r['STREETNAME'])), flags=re.I), gt[r['PublicDesg']], C(l)) for r, l in G('Gresham_Bike_Routes/Gresham Bike Routes/Gresham Bike Routes.shp') if z_(r['PublicDesg']) in gt], True)
go('grays_harbor_wa', 'Grays Harbor County WA bicycle routes GIS (records release 2026-1839), Dec 2026', [(z_(r['Name']), MU if 'path' in z_(r['BikingFaci']) else BL if 'lane' in z_(r['BikingFaci']) else RT, C(l)) for r, l in G('Bicycle_Routes/Bicycle_Routes.shp') if z_(r['Name']) and z_(r['SeparatePa']) != 'sidewalk' and z_(r['BikingFaci']) != 'State Hwy' and not re.match(r'(U\.S\.|S\.R\.|US|SR) ?\d+$', z_(r['Name']))])
go('arcata_ca', 'City of Arcata CA GIS (records release 101-PRR-2026), Dec 2026', [(TT(z_(r['TRAIL_LOC']).title()).replace('Amws', 'Arcata Marsh and Wildlife Sanctuary').replace('Uihs', 'United Indian Health Services') + ('' if re.search('TRAIL|PATH', z_(r['TRAIL_LOC'])) else ' trail'), MTB if 'Soft' in z_(r['Surface2023']) else MU, C(l)) for r, l in G(K, layer='CityTrails') if 'Bi' in z_(r['Type2023']) and 'Existing' in z_(r['Type2023']) and z_(r['TRAIL_LOC'])] + [('', {'CLASS 1': MU, 'CLASS 2': BL}.get(z_(r['CLASS']), RT), C(l)) for r, l in G(K, layer='BikewayNetwork')], True)
go('federal_way_wa', 'City of Federal Way WA greenway bikes GIS (records release C-2026-664), Dec 2026', [('' if re.match(r'Line \d', z_(r['Name'])) else z_(r['Name']), {'Bike Lanes': BL, 'Trails': MU}.get(r['Type'], 'Neighborhood greenway'), C(l)) for r, l in G('fw.gdb', layer='Polylines') if 'Planned' not in r['Type']], True)
if os.path.exists(W + 'seab_ped.geojson'): go('seabrook_tx', 'City of Seabrook TX trails app (linked in the records reply PIA2026-1354), Dec 2026', LN('seab_ped', lambda p: ('?', {'Bike Lane': BL}.get(p['FType'], MU)) if p['FType'] in ('Trail', 'Bike Lane', 'Public Cart Path') else None) and [('', k, l) for n, k, l in LN('seab_ped', lambda p: ('?', {'Bike Lane': BL}.get(p['FType'], MU)) if p['FType'] in ('Trail', 'Bike Lane', 'Public Cart Path') else None)], True)
