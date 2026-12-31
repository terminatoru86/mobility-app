"""30 Dec 2026: City of San Angelo TX GIS files (records release R007541-120326): existing bike lanes, bike trails, state park routes and the paved river trails. Left out: proposed lines, unnamed walks, park walks of 5 ft or less, trails open to motor vehicles.
python3 tool/maps_dec30aa.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nR_ = lambda n, op")[0]
exec(_h)
G = '/home/claude/gq/sa/'
def rd(f):
    d = gpd.read_file(G + f).to_crs(4326)
    for r in d.itertuples():
        g = r.geometry
        if g is None or g.is_empty: continue
        for l in ([g] if g.geom_type == 'LineString' else g.geoms): yield r, [(c[0], c[1]) for c in l.coords]
SRC = 'City of San Angelo TX GIS files (records release R007541-120326), Dec 2026. Copyright 1988-2026 City of San Angelo'
N = {'Red Arroyo': 'Red Arroyo Trail', 'river': 'Rio Concho River Trail', 'Rio Concho Trail': 'Rio Concho River Trail', 'Rio Concho River Trail': 'Rio Concho River Trail', 'Meadowcreek Park Trail': 'Meadowcreek Park Trail', 'Park Heights Trail': 'Park Heights Trail'}
X = [(N[r.NAME], MU, l) for r, l in rd('2026_1207_Iulian_Albis/Trails_and_Paths.shp') if r.NAME in N]
for r, l in rd('Bike_Ped_ShpFile/Bike_Ped ShpFile/GIS.shp'):
    t = r.BIKETYPE
    if t.startswith('EXISTING'): print(t, 'from', l[0], 'to', l[-1])
    if t == 'EXISTING ON STREET ROUTE STATE PARK': X.append(('San Angelo State Park bike route', RT, l))
    if t == 'EXISTING MOUTAIN BIKE TRAIL': X.append(('San Angelo State Park mountain bike trail', MTB, l))
go('san_angelo_tx', SRC, X)
go('san_angelo_tx_lanes', SRC, [('', 'Bike lane', l) for r, l in rd('2026_1207_Iulian_Albis/BikeLanes.shp')], True)
