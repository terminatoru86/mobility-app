"""30 Dec 2026, portal releases: Corona CA (C001514-113026 bike routes and paths), Kirkland WA (P060959-112326 racks, motorcycle spaces, bike lanes, corridor), Las Vegas NV (W110011-111926 links: city Bike Streets layer, RTC work
stations), Cheyenne WY (R000721-111926 greenway, shared-use trails, on-street routes, fix-it stations), Peru IN bike lanes (words of the clerk). Left out: proposed, private, 3-6 ft walking paths, hiking-only list.
python3 tool/maps_dec30am.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nS = 'City of Dublin")[0]
exec(_h)
BL = 'Bike lane'; Q = '/home/claude/gq/'
def G(p, **k): return [(r, l) for r in gpd.read_file(Q + p, **k).to_crs(4326).to_dict('records') if r['geometry'] is not None for l in ([r['geometry']] if r['geometry'].geom_type in ('LineString', 'Point') else r['geometry'].geoms)]
C = lambda l: [(c[0], c[1]) for c in l.coords]
z_ = lambda v: '' if v is None or str(v) in ('nan', 'None', 'NaT') else str(v).strip()
def street(n):
    n = 'Corona bike path' if n.upper() == 'BIKE PATH' else TT(n.title())
    for p, q in ((r'\bAv\b', 'Ave'), (r'\bBl\b', 'Blvd'), (r'\bPy\b', 'Pkwy'), (r'\bWy\b', 'Way')): n = re.sub(p, q, n)
    return n
S = 'City of Kirkland WA GIS (records release P060959-112326), Dec 2026'; K = 'kirk/CoK_Bicycle_GIS_Data/commondata/sde_published.gdb'
for r, g in G(K, layer='NMT_Bike_Parking'):
    n = re.sub(r'\s+', ' ', z_(r['LOCATION_NAME'])).rstrip(')').replace('Gurage', 'Garage')
    if 'Privet' in n or 'broken' in z_(r['COMMENTS']): continue
    c = z_(r['CAPACITY']); point(round(g.y, 6), round(g.x, 6), R_('Bike rack, ' + (n or 'Kirkland'), None, S, str(int(float(c))) if c and float(c) > 0 else None))
for r, g in G(K, layer='TRN_RegulatedStreetParking'):
    if str(r['MCYCL_PKNG'])[0] != '1' or z_(r['EXISTING_PROPOSED'])[:1] == '2': continue
    c = g.interpolate(.5, normalized=True); print('moto', round(c.y, 5), round(c.x, 5), {k: r[k] for k in ('CAPACITY', 'EXISTING_PROPOSED', 'NOTES')})
    t = {'amenity': 'motorcycle_parking', 'name': 'Motorcycle parking, Kirkland', 'operator': 'City of Kirkland', 'access': 'yes', 'source': S}
    if z_(r['CAPACITY']): t['capacity'] = str(int(float(r['CAPACITY'])))
    point(round(c.y, 6), round(c.x, 6), t)
SC = 'City of Cheyenne WY GIS (records release R000721-111926), Dec 2026'
for r, g in G('chey/TrailAmenities/TrailAmenities.shp'):
    if 'Fix-it' in z_(r['Amenity']): point(round(g.y, 6), round(g.x, 6), F_('Bike repair station, Greater Cheyenne Greenway', 'City of Cheyenne', SC))
SL = 'RTC of Southern Nevada bike map (linked by the City of Las Vegas, records reply W110011-111926), Dec 2026'
for x in L('lv_ws') if os.path.exists(W + 'lv_ws.geojson') else []:
    o, a = x['geometry']['coordinates'][:2]; n = re.sub(r'(?i)^bike work station at ', '', s_(x['properties']['NAME'])); point(round(a, 6), round(o, 6), F_('Bike repair station, ' + n, None, SL))
addpts()
ty = {'ClassII': BL, 'ClassIII': RT, 'Class I': MU, 'ClassI': MU, 'BikeRoute': RT}
go('corona_ca', 'City of Corona CA GIS (records release C001514-113026), Dec 2026', [(street(z_(r['FULLNAME'])), ty[r['BikeRouteC']], C(l)) for r, l in G('cor/BikeRoutesandPaths.shp') if r['BikeRouteC'] in ty and z_(r['FULLNAME'])])
X = [('Cross Kirkland Corridor', MU, C(l)) for r, l in G(K, layer='TRN_CrossKirklandCorridor')]
kt = {'Buffered': 'Buffered bike lane', 'Protected': 'Protected bike lane', 'Sharrow': RT, 'Shared': RT, 'Guide': RT, 'Greenway': 'Neighborhood greenway'}
X += [('', kt.get(r['TYPE'], BL), C(l)) for r, l in G(K, layer='NMT_Bike_SharedUse_Inven') if z_(r['OWNERSHIP']) != 'PRIV']
go('kirkland_wa', S, X, True)
lt = {1: BL, 2: RT, 3: 'Protected bike lane', 4: BL, 5: MU, 6: 'Buffered bike lane', 7: RT}
go('las_vegas_nv', 'City of Las Vegas NV Bike Streets GIS (linked in records reply W110011-111926), Dec 2026', [(n.strip('?'), k, l) for n, k, l in LN('lv_st', lambda p: (street(s_(p['STRNAME'])) if re.search(r'(?i)(st|ave?|blvd|dr|rd|way|pkwy|ln|trail|path)$', s_(p['STRNAME'])) else '?', lt.get(p['TYPE'], BL)) if p['STATUS'] == 1 and p['CONDITION'] != 0 else None)], True)
Y = [((z_(r['project']) + ' Greenway' if ' -- ' not in z_(r['project']) else z_(r['project']).split(' -- ')[0] + ' Greenway') if z_(r['project']) else '', MU, C(l)) for r, l in G('chey/CurrentGreenway/CurrentGreenway.shp')]
Y += [((z_(r['project']) + (' path' if 'ark' in z_(r['project']) else ' shared-use path')).replace('. shared', ' shared'), MU, C(l)) for r, l in G('chey/SharedUseTrail/SharedUseTrail.shp') if z_(r['project']) and re.match(r'(8|9|10)', z_(r['class']))]
Y += [(street(z_(r['str_name'])), BL if 'Lane' in r['type'] else RT, C(l)) for r, l in G('chey/OnStreetBikeRoute/OnStreetBikeRoute.shp') if z_(r['str_name'])]
go('cheyenne_wy', SC, Y)
_m = open('tool/replies_dec30_maps.py').read(); exec('from shapely.geometry import LineString, box\n' + _m[_m.index('def roads'):_m.index('# --- St. Joseph')])
b = (-86.085, 40.735, -86.055, 40.765); c1, c2, c3 = cross(b, '%River', '%Broadway'), cross(b, '%Main', '%Broadway'), cross(b, '%Main', '%Benton'); print('Peru', c1, c2, c3)
if c1 and c2 and c3:
    from shapely.ops import unary_union
    P = []
    for nm, bx in (('Broadway', box(min(c1[0], c2[0]) - .002, c1[1], max(c1[0], c2[0]) + .002, c2[1])), ('Main', box(min(c2[0], c3[0]), min(c2[1], c3[1]) - .0015, max(c2[0], c3[0]), max(c2[1], c3[1]) + .0015))):
        u = unary_union([r.intersection(bx) for r in roads(b, '%' + nm)]); P += [('Broadway' if nm == 'Broadway' else 'East Main Street', BL, C(l)) for l in (u.geoms if hasattr(u, 'geoms') else [u]) if l.geom_type == 'LineString']
    go('peru_in', 'City of Peru IN records reply (bike lanes described by the clerk treasurer), Dec 2026', P)
