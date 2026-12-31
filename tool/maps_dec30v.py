"""30 Dec 2026: City of Rexburg ID bike lanes and trails (shapefile sent by the city).   python3 tool/maps_dec30v.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30n.py')).read().split("\nd_ =")[0]
exec(_h)
import geopandas as gpd
def L_(d, fn):
    o = []
    for _, r in d.iterrows():
        t = fn(r)
        if not t or r.geometry is None or r.geometry.is_empty: continue
        for l in ([r.geometry] if r.geometry.geom_type == 'LineString' else r.geometry.geoms): o.append((t[0], t[1], [(c[0], c[1]) for c in l.coords]))
    return o
P_ = '/home/claude/at4/rex/BridgeTrailSidewalk Shapefile/'
t = gpd.read_file(P_ + 'DBO_Trails.shp').to_crs(4326).fillna('')
def tr(r):
    n = str(r['Name']).strip() or str(r['SubName']).strip()
    n = str(r['SubName']).strip() if n == '<Null>' else n
    n = n.replace('Univeristy', 'University')
    if n == 'Smith Park': n = 'Smith Park Path'
    if not n: return None
    return n, MU
go('rexburg_id', 'City of Rexburg ID trails (shapefile sent by the city), Dec 2026', L_(t, tr))
if 'lanes' in sys.argv: go('rexburg_id_lanes', 'City of Rexburg ID bike lanes (shapefile sent by the city), Dec 2026', L_(gpd.read_file(P_ + 'DBO_BikeLanes.shp').to_crs(4326).fillna(''), lambda r: ('', 'Bike lane')), True)
