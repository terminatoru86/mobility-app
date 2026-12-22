"""22 Dec 2026 (night): City of South Haven MI shapefiles (racks, bike paths, lanes, signed routes)."""
import sys
if len(sys.argv) < 2: sys.argv.append('x')
from replies_dec22 import *
from replies_dec21 import P, pts, bad
import geopandas as gpd
S = 'City of South Haven MI records reply (GIS shapefiles), Dec 2026'; B = '/tmp/mf/sh/Shapefiles/'
rd = lambda f: gpd.read_file(B + f + '.shp').to_crs(4326)
if __name__ == '__main__':
    rows = []
    for f, l in (('Bike_Lanes', 'Bike lane'), ('Bike_Paths_City_Owned', 'Shared-use path'), ('Bike_Paths_Not_City_Owned', 'Shared-use path'), ('Kal-Haven_to_Van_Buren_Bike_Route', 'Signed bike route'), ('USBR_35', 'Signed bike route')):
        for _, r in rd(f).iterrows():
            if r.geometry is None: continue
            n = {'USBR_35': 'US Bicycle Route 35', 'Kal-Haven_to_Van_Buren_Bike_Route': 'Kal-Haven to Van Buren Bike Route'}.get(f) or str(r['Road'])
            if f.startswith('Bike_P') and 'Trail' not in n: n += ' bike path'
            for g in (r.geometry.geoms if r.geometry.geom_type.startswith('Multi') else [r.geometry]): rows.append((n, l, g))
    if 'LINES' in sys.argv: dump('south_haven_mi.json', 'southhavenmi', rows, S)
    for i, r in rd('Bike_Racks').iterrows():
        t = str(r['Type']); lab = 'Bike rack' + (f' ({t.lower()})' if 'Decor' in t else '')
        P('southhavenmi', str(i), r.geometry.y, r.geometry.x, rack(S, lab + (' - ' + r['Owner'] if 'Schools' in str(r['Owner']) else '')))
    print('points', len(pts), 'bad', bad)
    if 'ADD' in sys.argv: print('added, dup', add_pts.add(pts, 8))
