"""30 Dec 2026: Diboll TX Old Orchard Park bicycle route (map by the Lufkin visitors bureau sent by the city), Salem SD trail phases 1-2 (built), Thompson's Station TN greenway.
    python3 tool/maps_dec30d.py <folder of linked_layers> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30b.py')).read().split("\nif __name__ ==")[0]
exec(_h)
import geopandas as gpd
t = gpd.read_file("/home/claude/att2/ts/commondata/thompson's_station_mp.gdb", layer='Greenway').to_crs(4326); R = []
for _, r in t.iterrows():
    for g in getattr(r.geometry, 'geoms', [r.geometry]): R.append(("Thompson's Station " + r['Name'].replace('Trail North', 'Trail, North').replace('Trail Schools', 'Trail, Schools').replace('Trail Mars', 'Trail, Mars'), MU, [(c[0], c[1]) for c in g.coords]))
go('thompsons_station_tn', "Town of Thompson's Station TN greenway GIS", R)
f = fitmap((-97.41, 43.71, -97.37, 43.74), [((238, 884), '%Main St', '%Washington Ave'), ((390, 878), '%Peck St', '%Washington Ave'), ((238, 966), '%Main St', '%Vermont Ave'), ((198, 967), '%Nebraska St', '%Vermont Ave'), ((240, 1070), '%Main St', '%Drake Ave'), ((318, 1000), '%Minnesota St', '%Norton Ave'), ((390, 1000), '%Peck St', '%Norton Ave')], 25)
P = [[(240, 925), (242, 1165), (279, 1167), (275, 925), (240, 925)], [(242, 1110), (278, 1112)], [(242, 1004), (276, 1004)], [(275, 923), (317, 923), (317, 881), (390, 878), (451, 877)], [(390, 817), (390, 878)]]
go('salem_sd', 'City of Salem SD trail map (phases 1 and 2, built)', [('Salem city trail', MU, [f(*p) for p in l]) for l in P])
f = fitmap((-94.81, 31.17, -94.75, 31.21), [((750, 1337), '%Arrington', '%Stubblefield'), ((985, 1178), '%Arrington', '%Birdsong'), ((1038, 1150), '%Arrington', '%Westchester'), ((930, 1215), '%Arrington', '%Wells'), ((415, 588), '%Harris', '%Dev%'), ((408, 805), '%Farrington', '%Dev%')], 25)
from PIL import Image
im = np.array(Image.open('/home/claude/att2/p/dibh-2.png').convert('RGB'))
go('diboll_tx', 'City of Diboll TX records reply, Old Orchard Park bicycle route map', [('Old Orchard Park Bicycle Route', RT, ll(f, l)) for l in trace(im, (255, 50, 15), 60, [(190, 1360, 390, 1700), (1100, 1420, 1445, 1870)], 40)])
