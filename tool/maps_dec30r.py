"""30 Dec 2026, files released through the offices' records portals (NextRequest links sent by email): Wasatch County UT trails, Southern Pines NC greenways, Humboldt County CA
(Humboldt Bay Trail, Hammond Trail and its racks), Mission TX hike and bike trail, St. Louis County MO greenways, Okanogan County WA shared trails, Henry County GA park paths.
Left out: planned, private and motorized trails, and trails with no word on bikes.   python3 tool/maps_dec30r.py <folder of the unpacked files> [write]"""
import sys, os
os.environ['SHAPE_RESTORE_SHX'] = 'YES'
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30n.py')).read().split("\nd_ =")[0]
exec(_h)
import geopandas as gpd
R_ = lambda p, crs=None: (lambda d: (d.set_crs(crs) if d.crs is None else d).to_crs(4326).fillna(''))(gpd.read_file(G + 'nr2/' + p))
def L_(d, fn):
    o = []
    for _, r in d.iterrows():
        t = fn(r)
        if not t or r.geometry is None or r.geometry.is_empty: continue
        for l in ([r.geometry] if r.geometry.geom_type == 'LineString' else r.geometry.geoms): o.append((t[0], t[1], [(c[0], c[1]) for c in l.coords]))
    return o
Y = lambda v: str(v).strip().upper() in ('YES', 'Y', 'OPEN')
d = R_('MultiuseAndBackcountryTrails_zip/MultiuseAndBackcountryTrails.shp'); nk = 'PrimaryNam'
def was(r):
    n = TT(str(r[nk]).strip()); own = str(r['OwnerStewa'])
    if not n or re.fullmatch(r'(?i)((fs|fr|cr)\s*)?[\d. ]+', n) or 'Private' in own or Y(r['Planned']) or Y(r['MotorCycle']) or Y(r['ATV']) or Y(r['MtrVehicle']) or re.search(r'(?i)planned|proposed|future', str(r['Comments'])): return None
    if r['TrailType'] == 'Improved Multi-use' or Y(r['RoadCycle']): return n, MU
    return (n, MTB) if Y(r['MtbCycle']) else None
print(d[nk].value_counts().head(12).to_dict())
go('wasatch_county_ut', 'Wasatch County UT multiuse and backcountry trails (records release 26-35), Dec 2026', L_(d, was))
d = R_('Trials_zip/Trials/Trails.shp')
go('southern_pines_nc', 'Town of Southern Pines NC trails (records release 26-228), Dec 2026', L_(d, lambda r: (TT(str(r['TRL_NAME']).title()), MU) if 'GREENWAY' in str(r['TRL_NAME']) and r['Proposed'] == 'No' else None))
H = 'HBT_2025_Shapefiles_zip/HBT 2025 Shapefiles/'; X = []
for f_, n in (('HBT_South', 'Humboldt Bay Trail South'), ('HBT_North', 'Humboldt Bay Trail North'), ('HBT_Target_to_Myrtle', 'Humboldt Bay Trail'), ('Waterfront_Trail', 'Eureka Waterfront Trail')): X += L_(R_(H + f_ + '.shp'), lambda r: (n, MU))
go('humboldt_county_ca', 'Humboldt County CA Humboldt Bay Trail 2025 (records release 26-2002), Dec 2026', X)
q = R_('200421HammondTrail_Inventory_sp_zip/200421HammondTrail_Inventory_sp.shp')
for _, r in q[q['Bike_Rack'] == 'RCK'].iterrows(): point(r.geometry.y, r.geometry.x, {'amenity': 'bicycle_parking', 'bicycle_parking': 'stands', 'name': 'Bike rack, Hammond Trail', 'operator': 'Humboldt County', 'access': 'yes', 'source': 'Humboldt County CA Hammond Trail inventory, April 2020 (records release 26-2002), Dec 2026'})
addpts()
go('mission_tx', 'City of Mission TX hike and bike trail (records release 26-1550), Dec 2026', L_(R_('PIR_26_1550_zip/hike_bike_trail/hike_bike_trail/hike_bike_trail.shp'), lambda r: ('Mission Hike and Bike Trail', MU)))
go('st_louis_county_mo', 'St. Louis County MO park trails (records release 26-22168), Dec 2026', L_(R_('STLCO_ParkTrails_zip/ParkTrails_Web.shp'), lambda r: (r['Trail_Name'].replace('Meremac', 'Meramec'), MU) if re.search(r"Greenway|Grant's Trail|Al Foster|Rock Hollow|Ted Jones|Maline Creek", str(r['Trail_Name'])) else None))
OK_ = {'MCT': 'Methow Community Trail', 'Susie Stephens Trail': 'Susie Stephens Trail', 'Similkameen Trail': 'Similkameen Trail', 'Whistler Canyon': 'Whistler Canyon Trail'}
go('okanogan_county_wa', 'Okanogan County WA county trails (records release 26-1975), Dec 2026', L_(R_('County_Trails_Nad38_ft_zip/County_Trails_Nad38_ft.shp'), lambda r: (OK_[r['Name_Trail']], MU) if r['Name_Trail'] in OK_ else None))
go('henry_county_ga', 'Henry County GA trails (records release 26-17348), Dec 2026', L_(R_('co/ReevesCreekTrail.shp', 4326), lambda r: ('Reeves Creek Trail', MU)) + L_(R_('co/PanolaTrail.shp', 4326), lambda r: ('Panola Mountain Trail', MU)))
