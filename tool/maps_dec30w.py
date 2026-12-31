"""30 Dec 2026, public GIS layers linked in replies: Dublin OH (racks, bikeways), Cape Cod Commission 2025 rack inventory and repair stations (link sent by Chatham MA), Plainfield IL
downtown racks, Glynn County GA park racks, Metro East IL rack, Aurora CO bike lanes and routes, Bloomington IN bikeways, sidepaths, greenways, park paths; Rexburg ID bike lanes.
Left out: private, proposed, street crossings, pedestrian-only and unnamed lines.   python3 tool/maps_dec30w.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30n.py')).read().split("\nd_ =")[0]
exec(_h)
import geopandas as gpd
W = '/home/claude/gis/'; L = lambda n: [x for x in json.load(open(W + n + '.geojson'))['features'] if x.get('geometry')]
s_ = lambda v: '' if v is None else str(v).strip()
def LN(n, fn):
    o = []
    for x in L(n):
        t = fn(x['properties']); g = x['geometry']
        if t and t[0]:
            for l in ([g['coordinates']] if g['type'] == 'LineString' else g['coordinates']): o.append((t[0], t[1], [(c[0], c[1]) for c in l]))
    return o
R_ = lambda n, op, src, cap=None, ty='stands': {k: v for k, v in {'amenity': 'bicycle_parking', 'bicycle_parking': ty, 'name': n, 'operator': op, 'access': 'yes', 'source': src, 'capacity': cap}.items() if v}
F_ = lambda n, op, src: {'amenity': 'bicycle_repair_station', 'name': n, 'operator': op, 'service:bicycle:tools': 'yes', 'access': 'yes', 'source': src}
S = 'City of Dublin OH public GIS, linked in the records reply, Dec 2026'
for x in L('dublin_racks'):
    p = x['properties']; o, a = x['geometry']['coordinates'][:2]; n = s_(p['Location'])
    if s_(p['PublicPrivate']) == 'Private': continue
    if 'Fix' in s_(p['Type']): point(a, o, F_('Bike repair station' + (', ' + n if n else ', Dublin'), 'City of Dublin', S))
    else: point(a, o, R_('Bike rack' + (', ' + n if n else ', Dublin'), 'City of Dublin', S, s_(p['NumberBikes']) if s_(p['NumberBikes']) not in ('', '0') else None))
S = 'Cape Cod Commission MA 2025 public bike rack inventory (map linked in the Chatham records reply), Dec 2026'
for x in L('cape_racks'):
    p = x['properties']; o, a = x['geometry']['coordinates'][:2]; n = re.split(r'[,.;(]', s_(p['Location']))[0].strip()[:60]
    point(a, o, R_('Bike rack, ' + (n + ', ' if n else '') + p['Town'], 'Town of ' + p['Town'], S, s_(p['NumberSpaces'])))
for x in L('cape_fix'):
    p = x['properties']; o, a = x['geometry']['coordinates'][:2]
    if 'to be insta' in s_(p['Installed_by_']): print('not yet installed:', p['Bike_Repair_Station_Location']); continue
    point(a, o, F_('Bike repair station, ' + s_(p['Bike_Repair_Station_Location'])[:70], 'Cape Cod Commission', S.replace('rack inventory', 'repair stations')))
for x in L('plain_racks'):
    o, a = x['geometry']['coordinates'][:2]; point(a, o, R_('Bike rack, downtown Plainfield', 'Village of Plainfield', 'Village of Plainfield IL downtown parking map, linked in the records reply, Dec 2026'))
for x in L('glynn_am'):
    p = x['properties']
    if p['Ammenity'] == 'Bicycle Parking': o, a = x['geometry']['coordinates'][:2]; point(a, o, R_('Bike rack, ' + p['Park'], 'Glynn County', 'Glynn County GA open data (park amenities), linked in the records reply, Dec 2026'))
for x in L('mer_am'):
    p = x['properties']
    if p['Name'] == 'Bike Rack': o, a = x['geometry']['coordinates'][:2]; point(a, o, R_('Bike rack, ' + (s_(p['ParkName']) or 'Metro East'), s_(p['ParkOwner']) or 'Metro East Park and Recreation District', 'Metro East Park and Recreation District map, linked in the O\'Fallon IL records reply, Dec 2026'))
addpts()
BL = 'Bike lane'
def dub(p):
    n = TT(s_(p['Location']).title()); t = p['Path_Type']
    if p['Ownership'] == 'Private' or t not in ('Bikepath', 'Sharrow', 'Bike Lane', 'Bike / Mobility Boulevard') or s_(p['PavementType']) == '': return None
    if t == 'Bikepath': return (n + ' bike path' if n else 'Dublin bike path', MU)
    return (n + (' bike lane' if t == 'Bike Lane' else ' bike route'), BL if t == 'Bike Lane' else RT) if n else None
go('dublin_oh', 'City of Dublin OH bikeways public GIS (linked in the records reply), Dec 2026', LN('dublin_bw', dub))
A_ = 'City of Aurora CO open data (linked in the records reply), Dec 2026'
go('aurora_co', A_, LN('aurora_bl', lambda p: (s_(p['STREET_NAME']), {'Buffered': 'Buffered bike lane', 'Separated': 'Protected bike lane'}.get(p['TYPE'], BL)) if s_(p['STATUS']).lower() == 'existing' else None))
B_ = 'City of Bloomington IN open data (linked in the records reply), Dec 2026'
X = LN('blm_7xga-b2w7', lambda p: (TT(s_(p['geodb_sde_roadcenterlines_fullname']).title()), {'Bike Lane': 'Protected bike lane' if 'Barrier' in s_(p['geodb_sde_bikeways_separation_type']) else 'Buffered bike lane' if 'Buffer' in s_(p['geodb_sde_bikeways_separation_type']) else BL, 'Shared Lane': 'Shared lane markings', 'Signed Bike Route': RT}[p['geodb_sde_bikeways_type']]) if p['geodb_sde_roadcenterlines_maincust'] != 'Private' else None)
X += LN('blm_dwr9-4gq9', lambda p: (s_(p['name']), MU)) + LN('blm_rfjb-wwxv', lambda p: (s_(p['gw_name']), 'Neighborhood greenway'))
X += LN('blm_s3cs-my2d', lambda p: (s_(p['maplabel']), MU) if p['asset_type'] == '6' and p.get('maplabel') else (s_(p['maplabel']), MTB) if p['asset_type'] == '5' and p.get('maplabel') else None)
go('bloomington_in', B_, X)
