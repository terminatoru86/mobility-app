"""30 Dec 2026, afternoon replies: Los Alamos NM trails and motorcycle spaces, North Salt Lake UT 2025 trails, Maple Valley WA racks, lanes and
bike trails, Moab UT bike network. Only what the app does not have is added.
    python3 tool/maps_dec30f.py <folder of linked_layers> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30b.py')).read().split("\nif __name__ ==")[0]
exec(_h)
import pyogrio, subprocess, warnings; warnings.filterwarnings('ignore')
D3 = '/home/claude/att3/'; bike = lambda s: bool(s)
def rows(f, layer=None, crs=None):
    d = pyogrio.read_dataframe(D3 + f, layer=layer) if layer else pyogrio.read_dataframe(D3 + f)
    if d.crs is None: d = d.set_crs(crs)
    for _, r in d.to_crs(4326).iterrows():
        a = {k: ('' if v is None or v != v else str(v).strip()) for k, v in r.items() if k != 'geometry'}
        for g in getattr(r.geometry, 'geoms', [r.geometry]) if r.geometry is not None else []: yield a, g
xy = lambda g: [(c[0], c[1]) for c in g.coords]
MV = 'mv/Albis #2026-248/'
for a, g in rows('la/mobility.gdb', 'parking_lots'):
    if a['Motorcycle'] not in ('', '0') and 'PUBLIC' in a['TYPE']:
        c = g.representative_point(); n = a['name'].replace(' lot', '').strip()
        n = {'PCS Bldg 1 North': 'Pajarito Cliffs Site building 1', 'PCS Bldg 4 East': 'Pajarito Cliffs Site building 4', 'PCS Bldg 5 North': 'Pajarito Cliffs Site building 5', 'White Rock Pinon - Library': 'White Rock library'}.get(n, n)
        point(c.y, c.x, {'amenity': 'motorcycle_parking', 'name': 'Motorcycle spaces, ' + n, 'operator': {'LAC': 'Los Alamos County', 'LAP': 'Los Alamos Public Schools', 'NPS': 'National Park Service', 'LAN': 'Los Alamos National Laboratory'}[a['TYPE'][:3]], 'capacity': a['Motorcycle'], 'access': 'yes', 'source': 'Los Alamos County NM records reply (parking lot layer), Dec 2026', 'note': 'Middle of the parking lot'})
for a, g in rows(MV + 'Park_BikeRack.shp'):
    rack(g.y, g.x, 'Bike rack, ' + a['Park'].replace('Legacy Site', 'Legacy Site (Farmers Market)').replace('Lake Wilderness', 'Lake Wilderness Park'), 'City of Maple Valley', 'City of Maple Valley WA records reply, Dec 2026')
addpts()
LAT = {'PAVED PATHWAY': MU, 'PAVED TRAIL': MU, 'PRIMARY TRAIL': 'Unpaved trail', 'SECONDARY TRAIL': 'Unpaved trail'}
nm = lambda s: re.sub(r'\s+', ' ', s)
go('los_alamos_nm', 'Los Alamos County NM', [(TT(nm(a['Name'])), LAT[a['Type']], xy(g)) for a, g in rows('la/mobility.gdb', 'Trails') if a['Bike'] == 'Y' and a['PUBLIC_'] in ('Y', '1') and a['Type'] in LAT and a['Name'] and not bad(a['Name']) and not re.search('PRIV|PVT|HOA|BIA', a['OWNER'])])
go('los_alamos_nm_lanes', 'Los Alamos County NM', [('', BL, xy(g)) for a, g in rows('la/mobility.gdb', 'bike_lanes', 2258)], True)
NS = {'Shared Paved Path': MU, 'Bike Lane': BL, 'Shared Trail Path': 'Unpaved trail', 'Downhill Mountain Biking Path': MTB}
go('north_salt_lake_ut', 'City of North Salt Lake UT (2025 trails)', [(a['TrailName'].replace('Ashpalt', 'Asphalt'), NS[a['TypeofPath']], xy(g)) for a, g in rows('nsl/NSL_Trails_2025/NSL_Trails_2025.shp') if a['TypeofPath'] in NS and a['TrailName'] and not bad(a['TrailName'])])
go('maple_valley_wa', 'City of Maple Valley WA', [(a['TrailName'], MTB if 'Mountain' in a['TrailType'] else MU, xy(g)) for a, g in rows(MV + 'Transportation_AllTrail.shp') if a['LifecycelS'] == 'Act' and a['OwnerType'] != 'Private' and a['TrailName'] and not bad(a['TrailName']) and ('Mountain' in a['TrailType'] or re.search('Cedar River Trail|Cedar Rivers Trail', a['TrailName']) and 'Paved' in a['SurfType'] + a['TrailSur_1'])])
go('maple_valley_wa_lanes', 'City of Maple Valley WA', [('', {'LANE': BL, 'PATH': MU, 'SHUP': MU}[a['FacilityTy']], xy(g)) for a, g in rows(MV + 'Transportation_BicycleRoute.shp', None, 2926) if a['Status'] == 'Existing' and a['FacilityTy'] != 'UNMK'], True)
k = subprocess.run(['unzip', '-p', D3 + 'moab/Bike Infrastructure.kmz', '*.kml'], capture_output=True, text=True).stdout; R, L = [], []
for m in re.findall(r'<Placemark.*?</Placemark>', k, re.S):
    n = re.search(r'<name>(.*?)</name>', m)[1]; t = re.search(r">Type</td> <td class='td-value'>(.*?)</td>", re.sub(r'\s+', ' ', m))[1]
    for c in re.findall(r'<coordinates>(.*?)</coordinates>', m, re.S):
        l = [tuple(map(float, q.split(',')[:2])) for q in c.split()]
        if len(l) < 2: continue
        if t == 'Shared Use Path' and n in ('Mill Creek Parkway', 'Moab to Lions Park Pathway'): R.append((n, MU, l))
        else: L.append(('', MU if 'Path' in t else BL if t == 'Bike Lane' else RT, l))
go('moab_ut', 'City of Moab UT', R); go('moab_ut_lanes', 'City of Moab UT', L, True)
