"""30 Dec 2026: public map layers behind the links that records offices sent in their replies (Nov-Dec 2026). The whole layer is kept,
neighbouring towns included. Existing, public, bicycle-legal only; only what the app does not have yet is added.
    python3 tool/linked_layers_dec30.py <folder with layers.json and gj/> [write]"""
import sys, os
sys.path.insert(0, sys.argv[1])
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'replies_dec30.py')).read().split('# --- Cape May')[0]
exec(_s)
_L = json.load(open(IN + 'layers.json'))
def F(i, L=None):
    u = (L or _L)[i]['url']; d = json.load(open(IN + 'gj/' + hashlib.sha1(u.encode()).hexdigest()[:12] + '.json')); D = d.get('domains') or {}
    for x in d['features']:
        g = x.get('geometry') or {}; a = {k.split('.')[-1] if k.startswith('TRANS.BikeF') else k: (D[k].get(v, v) if k in D and not isinstance(v, (list, dict)) else v) for k, v in x['attributes'].items() if not k.startswith('TRANS.BPR')}
        yield a, g
def TT(s): return re.sub(r'\b(Us|Cth|Sth|Ny|Mm|Il|Sr|Cr|Ebcp|Nc|Nw|Ne|Sw|Se|Bmx|Ecg|Hwy (?=\d))\b', lambda m: m[1].upper() if 'Hwy' not in m[1] else m[1], T(s))
def lines(i, f, L=None):
    """f(attributes) -> (name, label) or None"""
    o = []
    for a, g in F(i, L):
        r = f(a)
        if r and r[1]:
            for p in g.get('paths', []):
                c = [(q[0], q[1]) for q in p]
                if len(c) > 1: o.append((TT(V(r[0])), r[1], c))
    return o
MU, SH, BB, RT, BUF, CT = 'Shared-use path', 'Paved shoulder', 'Bicycle boulevard', 'Bike route', 'Buffered bike lane', 'Separated bikeway'
import numpy as np
_A = None; _ROWS = []
def existing(b, skip):
    """Only the app lines in the 1 km cells that the received lines pass through (a national layer would not fit in memory)."""
    global _A
    if _A is None:
        _A = []
        for f in glob.glob(ROOT + '/data/trails/trails*.json.gz') + [ROOT + '/data/trails/paths.json.gz'] + glob.glob(OUT + '*.json'):
            o = gzip.open(f) if f.endswith('.gz') else open(f); tag = '' if f.endswith('.gz') else os.path.basename(f)
            for r in json.load(o):
                for l in r['lines']:
                    if len(l) >= 4: a = np.array(l, 'f8').reshape(-1, 2); _A.append((a[:, 1].min(), a[:, 0].min(), a[:, 1].max(), a[:, 0].max(), a, tag))
        _A.append(np.array([q[:4] for q in _A]))
    C = .01; cells = {(int(x / C) + i, int(y / C) + j) for q in _ROWS for x, y in sample(q[2], 300) for i in (-1, 0, 1) for j in (-1, 0, 1)}
    B = _A[-1]; g = Grid(); n = 0
    for k in np.nonzero((B[:, 2] >= b[0] - .002) & (B[:, 0] <= b[2] + .002) & (B[:, 3] >= b[1] - .002) & (B[:, 1] <= b[3] + .002))[0]:
        x0, y0, x1, y1, a, tag = _A[k]
        if tag == skip: continue
        if (int(x1 / C) - int(x0 / C) + 1) * (int(y1 / C) - int(y0 / C) + 1) < 400 and not any((i, j) in cells for i in range(int(x0 / C), int(x1 / C) + 1) for j in range(int(y0 / C), int(y1 / C) + 1)): continue
        hit = False
        for p, q in zip(a[:-1], a[1:]):
            if (int(p[1] / C), int(p[0] / C)) in cells or (int(q[1] / C), int(q[0] / C)) in cells: g.add([(float(p[1]), float(p[0])), (float(q[1]), float(q[0]))]); hit = True
        n += hit
    return g, n
def go(fn, src, rows, st=False):
    global _ROWS
    _ROWS = [q for q in rows if q[0] or st]; one(fn, src, _ROWS, st)
    if W and _A and os.path.exists(OUT + fn + '_links.json'):   # the next layer must see what this one added
        for r in json.load(open(OUT + fn + '_links.json')):
            for l in r['lines']: a = np.array(l, 'f8').reshape(-1, 2); _A.insert(-1, (a[:, 1].min(), a[:, 0].min(), a[:, 1].max(), a[:, 0].max(), a, fn + '_links.json'))
        _A[-1] = np.array([q[:4] for q in _A[:-1]])
def one(fn, src, rows, st=False): imp(fn + '_links.json', fn + '_links', src + ' (public map linked in a records reply), Dec 2026', rows, '', st)
bad = lambda n: re.search(r'sidewalk|paddl|kayak|canoe|water trail|\bunknown\b|\bproposed\b|\bfuture\b|walking (trail|path)|nature trail|^no ?name|^n/?a$|^unnamed|private|homeowner|\bhoa\b|golf', n or '', re.I)
N = lambda a, *k: next((V(a[q]) for q in k if V(a.get(q)) and not bad(V(a.get(q)))), '')
if __name__ == '__main__' and 'org' not in sys.argv:
    go('gurnee_il', 'Village of Gurnee IL', lines(0, lambda a: (N(a, 'NAME'), MTB if a['MTBCYCLE'] == 'Yes' and a['ROADCYCLE'] != 'Yes' else MU) if 'Yes' in (a['ROADCYCLE'], a['MTBCYCLE']) and a['SURFTYPE'] != 'Grass' else None))
    go('blm_mtb', 'Bureau of Land Management, Top 20 mountain bike trails', lines(2, lambda a: (N(a, 'ROUTE_PRMRY_NM', 'UNIT_NAME'), MTB)))
    go('montrose_co', 'City of Montrose CO bike routes', lines(3, lambda a: (N(a, 'Route_Name'), RT)))
    go('san_miguel_co', 'San Miguel County CO', lines(11, lambda a: (N(a, 'NAME', 'TRAIL_NAME'), MTB) if 'Bicycling' in V(a['USES']) and a['STATUS'] == 'Existing' and not re.search('Private|Homeowner', V(a['MANAGER'])) and 'Vacated' not in V(a['NAME']) else None))
    go('brevard_nc', 'City of Brevard NC', lines(14, lambda a: ('Estatoe Trail', MU) if a['Status'] == 'Completed' and a['Existing'] == 'Yes' else None))
    go('grants_pass_or_lanes', 'City of Grants Pass OR', lines(16, lambda a: ('', {'Striped Bike Path': BL, 'Bike Boulevard': BB, 'Shared Lanes': 'Shared lane markings'}.get(V(a['TYPE']), SH) if 'Paved Shoulder' in V(a['TYPE']) or V(a['TYPE']) in ('Striped Bike Path', 'Bike Boulevard', 'Shared Lanes') else None) if 'Path' not in V(a['NOTES']) else None), True)
    go('grants_pass_or_trails', 'City of Grants Pass OR', lines(18, lambda a: (N(a, 'NAME'), MU if 'Paved' in V(a['NOTES']) or V(a['SURFTYPE']) in ('Paved', 'Asphalt') else 'Unpaved trail') if a['OpenToPublic'] == 'Yes' and a['CurrentlyOpen'] == 'Yes' and 'Bike' in V(a['TrailTypeUse']) and a['AssetOwner2019'] != 'Private' else None))
    go('fairfield_ca', 'Solano County / City of Fairfield CA', lines(22, lambda a: (N(a, 'fullname', 'corridor'), {'Class II Bicycle Lane': BL, 'Class II Buffered Bicycle Lane': BUF, 'Class I Multi-Use Path': MU, 'Class III Bicycle Boulevard': BB, 'Class III Bicycle Route': RT, 'Class IV Separated Bikeway': CT}.get(V(a['existing'])))))
    go('rockville_hills_ca', 'City of Fairfield CA, Rockville Hills Regional Park', lines(23, lambda a: ((lambda n: n if 'Rockville' in n else 'Rockville Hills - ' + n)(N(a, 'Name')) if N(a, 'Name') else '', MTB) if 'Social' not in V(a.get('UseType')) else None))
    go('salina_ks', 'City of Salina KS', lines(51, lambda a: ('', RT) if a['Type'] == 'Current' and 'Marking Complete' in V(a['Status']) else None), True)
    IA = {'Multi-Use Trail': MU, 'Bike Lane': BL, 'Signed Bike Route': RT}
    go('central_iowa', 'Des Moines Area MPO, Central Iowa Trails', lines(53, lambda a: (N(a, 'Name', 'RegionalName'), IA.get(V(a['FacilitySubtype']))) if a['Status'] == 'Existing' and V(a['SurfaceType']) not in ('Mowed',) else None))
    go('capital_ny_lanes', 'Capital Region Transportation Council NY', lines(62, lambda a: (N(a, 'Road', 'Route'), {'Bike Lane': BL, 'Buffered Bike Lane': BUF, 'Signed Shoulder': SH, 'Bike Lane/Signed Shoulder': BL}.get(V(a['Facility_T'])))))
    go('capital_ny_paths', 'Capital Region Transportation Council NY', lines(64, lambda a: (N(a, 'Trail_Name', 'Alt_Name'), 'Paved trail') if a['Bike'] == 'Yes' else None))
    go('empire_state_trail_road', 'Capital Region Transportation Council NY, Empire State Trail on road', lines(61, lambda a: (N(a, 'Name', 'Alt_Name'), RT)))
    go('mchenry_il', 'McHenry County IL', lines(73, lambda a: (N(a, 'FACNAME', 'STNAME'), MU) if a['FACTYPE'] == 'Bike Trail' else None))
    go('heber_ut', 'Heber City UT', lines(86, lambda a: (N(a, 'NAME'), MU if V(a['TRAILTYPE'])[:3].upper() in ('PVD', 'PAV') else MTB if 'MTB' in V(a.get('TrailNotes')) else None) if V(a['STATUS']) in ('ACT', 'Active') and V(a['Ownership']) != 'Private' else None))
    go('scott_carver_mn', 'City of Victoria MN, neighbouring city trails', lines(106, lambda a: (N(a, 'TrailName', 'SystemName'), MU) if a['Status'] == 'Open' and V(a['TrlSurface']) in ('Asphalt', 'Concrete') else None))
    go('iron_belle_mi', 'Michigan DNR Iron Belle Trail', lines(109, lambda a: (N(a, 'seg_name'), MU if 'Off-road' in V(a['descriptio']) else RT) if V(a['type'])[:1] in '23' and V(a['status'])[:1] == '1' else None))
    go('big_shoals_fl', 'White Springs FL', lines(136, lambda a: ('Big Shoals Bike Trail', MTB)))
    go('riverside_county_ca', 'Riverside County Parks CA', lines(142, lambda a: (N(a, 'Trail_Name'), MU if a['Surface_Ty'] == 'Paved' else MTB) if V(a['bicycles']).upper() == 'YES' and V(a['closed']).upper() != 'YES' else None))
    go('genesee_mi', 'Genesee County MI Legacy Trail map', lines(144, lambda a: (N(a, 'NAMELOCAL', 'LegTrail'), {'Multi-Use Facility': MU, 'Mountain Bike': MTB, 'Bike Lane': BL}.get(V(a['TRAILTYP']))) if a['STATUS'] == 'Existing' else None))
    go('bay_circuit_ma', 'Bay Circuit Trail MA, biking route', lines(146, lambda a: ('Bay Circuit Trail', RT if 'road' in V(a['Bike_Route']) and 'off' not in V(a['Bike_Route']) else 'Unpaved trail') if V(a['Cycle']) == 'allowed' and V(a['TRAIL_DESI']) != 'Temporary' and 'not allowed' not in V(a['Bike_Route']) else None))
    go('berthoud_co', 'Town of Berthoud CO', lines(149, lambda a: (N(a, 'Name'), MU) if a['Type'] == 'Existing' and a['Accessible'] == 'Open' and a['Surface'] == 'Paved' else None))
    go('fitchburg_wi', 'City of Fitchburg WI', lines(170, lambda a: (N(a, 'FacilityLocation'), {'Paved Shoulder': SH, 'Bike Lanes': BL, 'Path': MU, 'Cycle Track': CT}.get(V(a['FacilityType'])))))
    go('loveland_co', 'City of Loveland CO', lines(176, lambda a: (N(a, 'NAME'), MU if a['MAIN_TYPE'] == 'Paved Trails' else 'Unpaved trail') if a['MTBCYCLE'] == 'Yes' else None))
    go('ny_state_bike_routes', 'New York State bicycle routes', lines(191, lambda a: (N(a, 'FullName'), RT)))
    go('arlington_heights_il', 'Village of Arlington Heights IL', lines(193, lambda a: (N(a, 'ANNO_NAME'), RT) if V(a['Descriptio']) == 'Existing Bikeways' else None) + lines(194, lambda a: (N(a, 'FACNAME', 'STNAME'), {'Path': MU, 'Bike Route': RT, 'Bike Lane': BL}.get(V(a['FACTYPE']))) if a['STATUS'] == 'Existing' else None))
    go('cedar_rapids_ia', 'City of Cedar Rapids IA', lines(204, lambda a: (N(a, 'Trail_Name'), {'Bike Lane': BL, 'Buffered Bike Lane': BUF, 'Mountain Bike Trail': MTB, 'Sidepath': 'Side path', 'Paved Multi-use Trail': MU, 'Unpaved Multi-use Trail': 'Unpaved trail'}.get(V(a['Trail_Type']))) if V(a['Status']) == 'Open' and a['Owner'] != 'Private' else None))
    go('madison_wi_lanes', 'City of Madison WI', lines(220, lambda a: (N(a, 'fullStreetName'), {'BL': BL, 'BLB': BUF}.get(V(a['On_Type']), None))))
    go('boulder_co_street', 'City of Boulder CO', lines(230, lambda a: (N(a, 'STREETNAME'), {'Bikeable Shoulder': SH, 'Designated Bike Route': RT, 'On-Street Bike Lane': BUF if a['BUFFERED'] == 'Yes' else BL}.get(V(a['FACILITYTYPE']))) if a['LIFECYCLE'] == 'Active' and a['OWNEDBY'] != 'Private' else None))
    go('boulder_co_osmp', 'City of Boulder CO Open Space and Mountain Parks', lines(233, lambda a: (N(a, 'TRAILNAME'), MTB) if a['BICYCLES'] == 'Yes' and a['TRAILSTATUS'] == 'Open' else None))
    go('boulder_co_paths', 'City of Boulder CO', lines(226, lambda a: (N(a, 'NAME', 'STREETNAME') if V(a.get('STREETNAME')) != 'Not Applicable' else N(a, 'NAME'), MU) if a['FACILITYTYPE'] == 'Multi-Use Path' and a['LIFECYCLE'] == 'Active' and a['BICYCLES'] == 'Yes' and a['OWNEDBY'] != 'Private' else None))
    # points
    def P(i, f, src, L=None):
        for a, g in F(i, L):
            if g.get('x') in (None, 'NaN') or not g.get('y'): continue
            r = f(a)
            if not r: continue
            kind, name, op, cap, extra = (list(r) + [None] * 5)[:5]
            t = {'amenity': kind}
            if kind == 'bicycle_parking': t['bicycle_parking'] = 'stands'
            t.update({k: v for k, v in dict(name=name or None, operator=op, access='yes', capacity=str(cap) if cap else None, description=extra or None).items() if v}); t['source'] = src + ' (public map linked in a records reply), Dec 2026'
            point(g['y'], g['x'], t)
    BP, RP = 'bicycle_parking', 'bicycle_repair_station'
    num = lambda v: int(v) if isinstance(v, (int, float)) and v and v > 0 else None
    P(6, lambda a: (BP, 'Bike rack - Montrose', a['Responsible_Party']) if a['Responsible_Party'] != 'Private' and not a['Retire_Date'] and not re.search('propos|private', V(a['Comments']), re.I) else None, 'City of Montrose CO')
    P(40, lambda a: (BP, 'Bike rack - ' + V(a['establishm']), None, num(a['parking_sp']), V(a['notes'])) if a['Ownership'] == 'Public' and V(a['establishm']) else None, 'Park City UT bicycle parking inventory')
    P(47, lambda a: (BP, 'Bike rack - Geneva', 'City of Geneva, IL') if a['Fixture'] == 'Bike Rack' else None, 'City of Geneva IL')
    P(112, lambda a: (BP, 'Bike rack - ' + next(q for q in (V(a['ParkName']), V(a['NearBusiness']) if V(a['NearBusiness']) != 'N/A' else '', V(a['OnStreet']), 'Saint Paul') if q), a['Ownership'], num(a['MaxSpaces'])) if a['Status'] != 'Proposed' else None, 'City of Saint Paul MN bike racks')
    P(116, lambda a: (RP if re.search('repair|fix', V(a['Description']) + V(a['Name']), re.I) else BP if re.search('rack|parking|locker|garden', V(a['Description']) + V(a['Name']), re.I) and not re.search('locker', V(a['Description']), re.I) else None, V(a['Name']), None, num(a['Bike_Spaces_Count']), V(a['Details'])) if V(a['Name']) and re.search('rack|parking|garden|repair|fix', V(a['Description']) + V(a['Name']), re.I) and not re.search('locker', V(a['Description']), re.I) else None, 'City of Tallahassee / Leon County FL bike parking')
    P(165, lambda a: (RP, 'Bike repair station - ' + V(a['General_Location']), 'Town of Natick, MA'), 'Town of Natick MA')
    P(166, lambda a: (BP, 'Bike rack - ' + V(a['General_Lo']), 'Town of Natick, MA', num(int(a['Approximat'])) if V(a['Approximat']).isdigit() else None), 'Town of Natick MA')
    P(195, lambda a: (BP, 'Bike rack - ' + V(a['NoName']), None, num(a['Approx_Num'])) if V(a['NoName']) else None, 'Village of Arlington Heights IL')
    P(216, lambda a: (RP, 'Bike repair station' + (' - ' + V(a['Description']) if V(a['Description']) else ''), V(a['Owner'])) if 'Restricted' not in V(a['Description']) else None, 'City of Madison WI bike repair stations')
    P(225, lambda a: (RP if 'Repair' in V(a['FACILITYTYPE']) else BP, ('Bike repair station - ' if 'Repair' in V(a['FACILITYTYPE']) else 'Bike rack - ') + (V(a['PROPNAME']) or 'Boulder'), 'City of Boulder, CO') if a['LIFECYCLE'] == 'Active' else None, 'City of Boulder CO bike furniture')
    P(236, lambda a: (RP if 'Repair' in V(a['Category']) else BP, ('Bike repair station - ' if 'Repair' in V(a['Category']) else 'Bike rack - ') + (V(a['PropName']) or 'Boulder'), V(a['OwnedBy']) + ' of Boulder' if V(a['OwnedBy']) == 'City' else None, None, V(a['Type'])) if a['LifeCycle'] == 'Active' and V(a['OwnedBy']) != 'Private' and V(a['Category']) else None, 'City of Boulder CO bike furniture')
    addpts()
