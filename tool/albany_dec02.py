"""Albany CA ATP package (records reply, Dec 2026): Bike_Parking_Inventory_2024 -> data/user_official.json
    python3 -I tool/albany_dec02.py <path to albany_atp_final_package.gdb>
"""
import sys, json, hashlib, warnings
warnings.filterwarnings('ignore')
import geopandas as gpd
sys.path.insert(0, '/home/claude'); import add_pts
g = gpd.read_file(sys.argv[1], layer='Bike_Parking_Inventory_2024').to_crs(4326)
TY = {'U-Rack': 'stands', 'Standard': 'stands', 'Bike Shape': 'stands', 'Circle': 'stands', 'Bike Locker': 'lockers'}
pts = []
for i, r in g.iterrows():
    if str(r.Public_or_).strip() in ('Not Publicly Accessible', 'Private'): continue
    nm = str(r.Business_N or '').strip()
    t = {'amenity': 'bicycle_parking', 'source': 'City data: Albany CA (public records reply, Dec 2026)'}
    if nm and nm.lower() not in ('n/a', 'na'): t['name'] = nm
    if TY.get(r.Type_of_Ro): t['bicycle_parking'] = TY[r.Type_of_Ro]
    if str(r.Number_of_).strip().isdigit(): t['capacity'] = str(r.Number_of_).strip()
    if r.Address and str(r.Address).strip(): t['addr:full'] = f'{str(r.Address).strip()}, Albany, CA'
    pts.append(['usr/' + hashlib.sha1(f'albany|{i}|{r.geometry.y:.6f}|{r.geometry.x:.6f}'.encode()).hexdigest()[:10], round(r.geometry.y, 6), round(r.geometry.x, 6), t])
print('Albany racks', len(pts), 'added/dup', add_pts.add(pts, maxd=12))
