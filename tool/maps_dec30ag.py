"""30 Dec 2026: City of Anna TX hike and bike trails (records release W008913-120926).   python3 tool/maps_dec30ag.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nR_ = lambda n, op")[0]
exec(_h)
X = []
for r in gpd.read_file('/home/claude/gq/anna/Anna Hike & Bike Trails/AnnaHikeBikeTrails.gdb', layer='AnnaHikeBikeTrails_20261210').to_crs(4326).itertuples():
    if s_(r.name) in ('', 'None', 'nan') or r.status != 'Open' or r.geometry is None: continue
    X += [(r.name.replace(' Walking Trail', ' Trail'), MU, [(c[0], c[1]) for c in l.coords]) for l in getattr(r.geometry, 'geoms', [r.geometry])]
go('anna_tx', 'City of Anna TX hike and bike trails GIS (records release W008913-120926), Dec 2026', X)
S = 'City of Anna TX records reply (W008913-120926), Dec 2026'   # Greer Park (1701 W Rosamond Pkwy, two racks) has no certain position yet
R_ = lambda n, **k: {'amenity': 'bicycle_parking', 'bicycle_parking': 'stands', 'name': n, 'operator': 'City of Anna', 'access': 'yes', 'source': S, **k}
point(33.36123, -96.55342, R_('Bike rack, Slayter Creek Park tennis courts'))
point(33.34815, -96.54933, R_('Bike racks, Anna Community Library', description='Two racks, one on each side of the building'))
addpts()
