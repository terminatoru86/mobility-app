"""30 Dec 2026: other public bike layers of the same offices whose maps were linked in the replies (their ArcGIS accounts): the layers often
cover whole states or regions, not only the town that answered. Existing and bicycle-legal only.
    python3 tool/linked_orgs_dec30.py <folder with org1.json and gj/> [write]"""
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'linked_layers_dec30.py')).read().split("if __name__ == '__main__'")[0])
_L = json.load(open(IN + 'org1.json'))
SHL = 'Shared lane (sharrows)'
def streets(b):
    """Census street names, only for the tiles that the received lines pass through."""
    st = .03; g = Grid(); T_ = {(int(p[0] // st), int(p[1] // st)) for q in _ROWS if not q[0] for p in sample(q[2], 200)}
    from concurrent.futures import ThreadPoolExecutor
    def get(t):
        o = []
        for lay in (2, 4, 6, 8):
            q = dict(geometry=f'{t[0]*st},{t[1]*st},{(t[0]+1)*st},{(t[1]+1)*st}', geometryType='esriGeometryEnvelope', inSR=4326, outSR=4326, outFields='NAME', geometryPrecision=6, f='json')
            for k in range(4):
                try: r = json.load(urllib.request.urlopen('https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Transportation/MapServer/%d/query?' % lay + urllib.parse.urlencode(q), timeout=60)); break
                except Exception: r = {}
            o += [([tuple(p) for p in pt], z['attributes'].get('NAME')) for z in r.get('features', []) if z['attributes'].get('NAME') for pt in z['geometry']['paths'] if len(pt) > 1]
        return o
    near = {(int(x / .002) + i, int(y / .002) + j) for q in _ROWS if not q[0] for x, y in sample(q[2], 100) for i in (-1, 0, 1) for j in (-1, 0, 1)}
    print('   street tiles', len(T_), flush=True)
    with ThreadPoolExecutor(12) as ex:
        for o in ex.map(get, sorted(T_)):
            for c, n in o:
                for p, q in zip(c, c[1:]):
                    if any((int(z[0] / .002), int(z[1] / .002)) in near for z in sample([p, q], 150)): g.add([p, q], n)
    return g
NCF = {'Bike Lane': BL, 'Paved Shoulder': SH, 'Multi-use Path': MU, 'Signed Stanly County Bike Rte': 'Signed bike route', 'Buffered Bike Lane': BUF, 'Separated Bike Lane': CT}
NCN = lambda v: '' if V(v) in ('<Null>', 'None') or re.fullmatch(r'(paved shoulder|bike lane|shared use path|sidepath)s?', V(v), re.I) else V(v)
nn = lambda v: V(v) in ('', '<Null>', 'None')
def P2(i, f, src):
    for a, g in F(i):
        if g.get('x') in (None, 'NaN') or not g.get('y'): continue
        r = f(a)
        if not r: continue
        t = {'amenity': r[0]}
        if r[0] == 'bicycle_parking': t['bicycle_parking'] = 'stands'
        t.update({k: v for k, v in dict(name=r[1], operator=r[2], access='yes', capacity=str(r[3]) if r[3] else None).items() if v}); t['source'] = src + ' (public map linked in a records reply), Dec 2026'; point(g['y'], g['x'], t)
if __name__ == '__main__':
    go('nc_statewide_bike', 'NCDOT Pedestrian and Bicycle Infrastructure Network NC', lines(0, lambda a: (N({'q': NCN(a['Street_Name'])}, 'q') or N({'q': NCN(a['Existing_Facility_Name'])}, 'q'), next((v for k, v in NCF.items() if V(a['Existing_Facility']).startswith(k[:28])), None)) if nn(a['Proposed_Facility']) else None), True)
    go('nc_statewide_paths', 'NCDOT Pedestrian and Bicycle Infrastructure Network NC', lines(1, lambda a: (N({'q': NCN(a['Existing_Facility_Name'])}, 'q') or N({'q': NCN(a['Street_Name'])}, 'q'), {'Shared Use Path': MU, 'Shared-Use Path': MU, 'Sidepath': 'Side path'}.get(V(a['Existing_Facility']))) if nn(a['Proposed_Facility']) and 'Sidewalk' not in V(a['Existing_Facility_Name']) else None), True)
    go('nc_cape_fear_rides', 'NCDOT Division 3 local bike routes NC', lines(3, lambda a: (N(a, 'Name'), RT)))
    go('nc_lenoir_county', 'NCDOT, Bicycling Lenoir County NC', lines(4, lambda a: (N(a, 'RTE_NAME1', 'RTE_NAME2'), RT)))
    go('nc_east_coast_greenway', 'East Coast Greenway Route NC (2025), NCDOT', lines(6, lambda a: ('East Coast Greenway', {'On-road Routing': RT, 'Trail': MU, 'Trail, unpaved': 'Unpaved trail'}.get(V(a['line_type'])))))
    go('utah_trails', 'Utah Trails and Pathways (state layer)', lines(7, lambda a: (N(a, 'PrimaryNam') if V(a['PrimaryNam']).lower() not in ('trail', 'ohv road', 'road', 'path', 'multi-use path', 'bike path', 'connector') else '', {'2': 'Trail open to bicycles', '3': MU, '5': MTB}.get(V(a['CartoCode'])[:1])) if V(a['Status']).upper() == 'EXISTING' and V(a['MotorizedA'])[:1].upper() != 'Y' and 'Known Private' not in V(a['OtherRestr']) and not re.search(r'paiute|snow|ohv|atv|\broad\b|connect snow|jeep|\bdrive\b|\b4x4', V(a['PrimaryNam']), re.I) else None))
    go('fairfield_ca_lanes', 'City of Fairfield CA', lines(10, lambda a: (N(a, 'FullStreet'), {'Class II': BL, 'Class III': RT, 'Class I': MU}.get(V(a['Class_Type'])))))
    go('englewood_co', 'City of Englewood CO', lines(11, lambda a: (N(a, 'NAME', 'Street_nam'), {'Not Striped': RT, 'Striped': BL, 'Sharrows': SHL, 'Regional': MU}.get(V(a['Type']))) if a['STATUS'] == 'Existing' else None))
    go('harford_md', 'Lower Susquehanna Heritage Greenway MD', lines(20, lambda a: (N(a, 'NAME'), MU) if a['TAG'] == 'Existing Bike Trail' else None))
    go('lakewood_co', 'City of Lakewood CO', lines(30, lambda a: (N(a, 'TrailName', 'ParkName'), MU if a['Surface'] == 'Hard' else 'Trail open to bicycles') if a.get('Bike', 'Recommended') == 'Recommended' and V(a['TrailStatus']) != 'Closed' else None))
    go('tallahassee_fl_mtb', 'City of Tallahassee / Leon County FL', lines(32, lambda a: (N(a, 'name'), MTB) if a['mtbcycle'] == 'Yes' and V(a['status']) in ('Existing', 'Open', 'open') else None))
    go('boulder_co_regional', 'City of Boulder CO regional trails', lines(35, lambda a: (N(a, 'TRAILNAME'), 'Trail open to bicycles') if a['BIKE'] == 'Yes' else None))
    go('boulder_county_co', 'Boulder County CO', lines(36, lambda a: (N(a, 'TRAILNAME'), 'Trail open to bicycles') if a['BIKES'] == 'Yes' else None))
    go('iowa_statewide', 'Iowa DOT statewide trail system IA', lines(37, lambda a: (N(a, 'FACILITY_NAME'), {'Shoulder': SH, 'Path': MU, 'Lane': BL, 'Separated Bike Lane': CT, 'Bicycle Boulevard': BB}.get(V(a['FAC_DESC']))) if V(a['OWNER_DESC']) != 'Private' else None))
    go('houston_tx', 'City of Houston TX', lines(45, lambda a: (N(a, 'Full_Name') if 'CORRIDOR' not in V(a['Full_Name']) else '', {'Dedicated On-Street - HC': CT, 'Off-Street': MU, 'Shared On-Street - HC': BB}.get(V(a['HC_Class']))) if a['HC_Status'] == 'Existing' else None))
    go('dane_county_wi_shoulders', 'Dane County Bicycle Map WI', lines(54, lambda a: (N(a, 'fullStreetName'), SH) if V(a['BIKERANK'])[:1] in 'GH' else None))
    go('madison_devils_lake_wi', 'McHenry County IL state trail map', lines(67, lambda a: ("Madison to Devil's Lake", RT)))
    go('elroy_sparta_wi', 'McHenry County IL state trail map', lines(69, lambda a: ('Elroy-Sparta State Trail', MU)))
    go('warren_county_ny', 'Warren County NY', lines(80, lambda a: (N(a, 'Name'), RT)) + lines(78, lambda a: (N(a, 'Trail_Name'), RT if 'oad' in V(a['Type']) else MTB if 'track' in V(a['Type']) else MU)))
    go('ohio_bike_routes', 'Ohio DOT state and US bike routes OH', lines(82, lambda a: (N(a, 'NAME', 'NAME2') or (('State' if a['BIKE_ROU_1'] == 'SBR' else 'US') + ' Bike Route ' + V(a['BIKE_ROUTE']) if V(a['BIKE_ROUTE']) else ''), {'SUP': MU, 'BL': BL, 'PS': SH, 'BBL': BUF, 'SBL': CT}.get(V(a['FACILITY_T']), 'Signed bike route'))))
    go('sandusky_oh', 'City of Sandusky OH', lines(84, lambda a: ('Sandusky Bay Pathway', MU) if a['Status'] == 'Completed' else None))
    go('detroit_mi', 'City of Detroit MI', lines(87, lambda a: (N(a, 'TRAIL_NAME', 'NAME'), {'Bike Lane': BL, 'Shared Lane Marking': SHL, 'Protected Bike Lane': CT, 'Buffered Bike Lane': BUF, 'Two Way Protected Bike Lane': CT}.get(V(a['OnRoad'])))))
    go('high_country_nc', 'High Country Council of Governments NC', lines(88, lambda a: (N(a, 'Trail_Name'), MTB) if 'MTB' in V(a['Use_']) and 'Existing' in V(a['Trail_Stat']) else None))
    go('wilkes_nc_rides', 'Wilkes County NC cycling routes', lines(92, lambda a: (N(a, 'Route_Name'), RT)))
    go('genesee_mi_lanes', 'Genesee County MI', lines(93, lambda a: (N(a, 'NAMELOCAL'), {'Bike Lane': BL, 'Bike/Walk Path': MU, 'Shared Lane Marking': SHL}.get(V(a['TRAILTYPE']))) if a['TIERCURR'] == 'Existing' and not re.search("don't think|not marked|really", V(a['COMMENT'])) else None))
    go('san_miguel_co_cotrex', 'San Miguel County CO (COTREX)', lines(98, lambda a: (N(a, 'name'), 'Trail open to bicycles') if a['bike'] == 'yes' and a['type'] == 'Trail' and V(a['surface']) != 'snow' and 'winter' not in V(a['seasonalit']) and V(a['access']) != 'no' else None))
    go('central_ohio', 'Central Ohio Bikeways, City of Columbus and MORPC OH', lines(102, lambda a: (N(a, 'FACILITYNAME', 'STREETNAME'), {'Multi-use Path': MU, 'Shared Lane Markings': SHL, 'Protected Bicycle Lane': CT, 'Bicycle Boulevard': BB, 'Signed Bicycle Route': 'Signed bike route', 'Bicycle Lane': BL, 'Buffered Bicycle Lane': BUF, 'Paved Shoulder': SH}.get(V(a['FACILITYTYPE']))) if a['FACILITYSTATUS'] == 'Existing' else None))
    go('bellevue_wa', 'City of Bellevue WA', lines(107, lambda a: (N(a, 'TRAIL_NAME'), 'Trail open to bicycles' if V(a['SURFACE_TY']) not in ('Asphalt', 'Concrete') else MU) if 'B' in V(a['P_B_CLASS']) and V(a['STATUS']).upper() == 'COMPLETE' else None))
    go('waukesha_wi', 'Waukesha County WI', lines(109, lambda a: (N(a, 'Name'), {'Off-Road': MU, 'On-Road w/ Bike Lane': BL, 'On-Road': RT}.get(V(a['Access_Type']))) if a['Status'] == 'ACT' and a['Bikes_Allowed'] == 'Yes' and V(a['Surface']) not in ('Mowed', 'Sidewalk') else None))
    go('west_allis_wi', 'City of West Allis WI', lines(110, lambda a: (N(a, 'Name'), {'Bike Lane': BL, 'Bike Lane (protected)': CT, 'Trail (off-street)': MU}.get(V(a['Type'])))))
    go('glynn_ga', 'Glynn County GA', lines(120, lambda a: (N(a, 'LOCATION', 'ADJACENT_ROAD') if V(a['LOCATION']) not in ('GLYNN', 'ST.SIMONS', 'JEKYLL ISLAND') else N(a, 'ADJACENT_ROAD'), RT if a['TYPE'] == 'SHARED ROADWAY' else MU) if a['USE_'] in ('BICYCLE', 'MULTIPURPOSE') and a['OWNERSHIP'] == 'PUBLIC' and '95' not in V(a['ADJACENT_ROAD']) + V(a['LOCATION']) else None))
    go('santiam_rail_trail_or', 'Marion County OR', lines(123, lambda a: ('Santiam Rail Trail', 'Trail open to bicycles') if V(a['Name']) == 'Santiam Rail Trail' else None))
    go('cedar_rapids_ia_open', 'Linn County IA', lines(122, lambda a: (N(a, 'FACILITY_N'), {'Paved Multi-use Trail': MU, 'Sidepath': 'Side path', 'Bike Lane': BL, 'Bicycle Boulevard': BB, 'Paved Shoulder': SH, 'Mountain Bike Trail': MTB}.get(V(a['TYPE_FACIL']))) if V(a['STATUS']) == 'Open' else None))
    BP = 'bicycle_parking'; num = lambda v: int(v) if isinstance(v, (int, float)) and v and v > 0 else None
    P2(22, lambda a: (BP, 'Bike rack - ' + (V(a['LOCATION']) or 'Villa Park'), 'Village of Villa Park, IL', num(a['CAPACITY'])) if V(a['DETAILS']) != 'New Installation' else None, 'Village of Villa Park IL')
    P2(25, lambda a: (BP, 'Bike rack - Lakewood', None, num(a['Capacity'])) if 'Locker' not in V(a['Type']) else None, 'City of Lakewood CO bike parking')
    P2(103, lambda a: (BP, 'Bike rack - ' + (TT(V(a['Street'])) or 'Columbus') + (' at ' + TT(V(a['CrossStreet'])) if V(a['CrossStreet']) and V(a['CrossStreet']) != 'ALY' else ''), 'City of Columbus, OH' if a['Owner'] == 'CoC' else None, num(a['Capacity']) or (int(a['Capacity']) if V(a['Capacity']).isdigit() else None)) if a['Status'] == 'Active' and a['Type'] != 'Locker' else None, 'City of Columbus OH bike parking')
    P2(111, lambda a: (BP, 'Bike rack - ' + (V(a['Location_Name']) or 'West Allis'), 'City of West Allis, WI', None), 'City of West Allis WI')
    addpts()
