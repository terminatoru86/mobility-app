"""30 Dec 2026: records releases downloaded from the city portals: Campbell CA (bikeways, 31 downtown racks), Redmond WA (trails open to bicycles, bike lanes), Edinburg TX (hike and bike trails, bike lanes).
Left out: proposed, private, unnamed, and pieces outside a road.   python3 tool/maps_dec30ab.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nR_ = lambda n, op")[0]
exec(_h)
G = '/home/claude/gq/p5/'; BL = 'Bike lane'
def rd(f):
    for r in gpd.read_file(G + f).to_crs(4326).itertuples():
        g = r.geometry
        if g is None or g.is_empty: continue
        for l in ([g] if g.geom_type == 'LineString' else g.geoms): yield r, [(c[0], c[1]) for c in l.coords]
S = 'City of Campbell CA GIS files (records release C000352-120126), Dec 2026'
for r in gpd.read_file(G + 'Bike_Parking_Downtown.shp').to_crs(4326).itertuples():
    point(r.geometry.y, r.geometry.x, {'amenity': 'bicycle_parking', 'bicycle_parking': 'stands' if 'U' in r.RackShape else 'wave' if 'Wave' in r.RackShape else 'stands', 'name': 'Bike rack, Downtown Campbell', 'operator': 'City of Campbell', 'access': 'yes', 'source': S, 'capacity': str(int(r.Capacity))})
addpts()
A = [(r, l) for r, l in rd('Bikeways.shp') if r.Status == 'Active']
go('campbell_ca', S, [(s_(r.TrailName) + ' Trail', MU, l) for r, l in A if s_(r.TrailName) not in ('', 'nan', 'None')])
go('campbell_ca_streets', S, [('', RT if 'III' in r.BikewayCla else BL if 'II' in r.BikewayCla else MU, l) for r, l in A if s_(r.TrailName) in ('', 'nan', 'None') and r.BikewayCla != 'Class I Bikeway'], True)
D = json.load(open(G + 'dom.json')); S = 'City of Redmond WA GIS files (records release W040011-121526), Dec 2026'
def red():
    for r, l in rd('40011_Trail/Trail.shp'):
        n = D['Trail|d_TrailName'].get(s_(r.d_TrailNam), '')
        if r.d_TrailSta != 'EXD' or s_(r.d_Bicycle) != '1' or r.d_Owner == 'PVT' or r.d_SurfaceT in ('STR', 'WTR') or not n or re.search(r'(?i)unknown|unnamed|n/?a$|private|proposed', n): continue
        yield n if re.search(r'(?i)trail|path|connector|loop|way|greenway', n) else n if n == 'Par Course' else n + ' Trail', MU if r.d_SurfaceT == 'PVD' else 'Unpaved trail', l
go('redmond_wa_city', S, list(red()))
FC = {'1': BL, '2': RT, '5': 'Protected bike lane', '6': 'Neighborhood greenway', '9': MU, '10': 'Paved shoulder'}
go('redmond_wa_lanes', S, [('', FC[a], l) for r, l in rd('40011_BicycleFacility/BicycleFacility.shp') for a in [next((x for x in (s_(r.d_Existing), s_(r.d_Existi_1)) if x in FC), None)] if a], True)
S = 'City of Edinburg TX GIS files (records release R000239-120326), Dec 2026'
def edi(r):
    n = TT(re.sub(r'(?i)\s*(\d-WAY|(WEST|EAST|NORTH|SOUTH) BOUND.*)$', '', s_(r.NAME)).replace('PEÃA', 'PEÑA').title()).replace('Utrgv', 'UTRGV').replace('Mcintyre', 'McIntyre').replace('Mcallen', 'McAllen')
    if r.PHASE == 'BIKE LANE': return n, BL
    if r.PHASE == 'EXISTING': return n if re.search('Promenade|Connector', n) else n + ' Hike and Bike Trail', MU
go('edinburg_tx_city', S, [(*t, l) for r, l in rd('EDINBURG_HIKE_N_BIKE_TRAILS_261210__1_.shp') for t in [edi(r)] if t])
