import sys; sys.path.insert(0, 'tool')
from replies_dec17 import *
import replies_dec17 as R
D = '/tmp/d18/'
def dec18():
    S = 'Town of Brunswick ME public records response, Dec 2026'
    g = gpd.read_file(D + 'Existing_Bike_Lanes/Existing_Bike_Lanes.shp').to_crs(4326)
    dump('brunswick_me_bikelanes.json', 'brunswickme_bl', [(str(r.Existing_B) if isinstance(r.Existing_B, str) and r.Existing_B.strip() else 'Brunswick bike lane', 'Bike lane', r.geometry) for _, r in g.iterrows()], S)
    t = gpd.read_file(D + 'Trails8/Trails.shp').to_crs(4326)
    t = t[~t.Status.fillna('').str.contains('Propos|Planned', case=False)]
    dump('brunswick_me_trails.json', 'brunswickme_tr', [(r.Property if isinstance(r.Property, str) and r.Property.strip() else 'Brunswick trail', 'Trail', r.geometry) for _, r in t.iterrows()], S)
    b = gpd.read_file(D + 'Bike_Ped_System_Items/Bike-Ped_System_Items.shp')
    b = b[b.Item_Type.str.contains('Bike Rack|Regular Bike', na=False) & ~b.Status.str.contains('Removed', na=False)]
    ptsof(b, 'brunswickme', lambda r: dict(rack(S, 'Bike rack' + (f" - {r.Comments}" if isinstance(r.Comments, str) and r.Comments.strip() and len(r.Comments) < 60 else '')), **({'capacity': str(int(r.Quantity))} if r.Quantity and r.Quantity == r.Quantity and r.Quantity > 0 else {})))
    S2 = 'City of Medina MN data request, trail map GIS (Trails 2025-01-28), Dec 2026'
    m = gpd.read_file(D + 'Trails-2025-01-28.shp').set_crs('ESRI:103734').to_crs(4326)
    lab = {'City Trail': 'Multi-use trail', 'Existing Regional Trail': 'Regional trail', 'Existing County Trail': 'County trail'}
    m = m[m.Type.isin(list(lab))]
    dump('medina_mn_trails.json', 'medinamn', [('Medina ' + lab[r.Type].lower(), lab[r.Type], r.geometry) for _, r in m.iterrows()], S2)
    S3 = 'City of Wamego KS records response (email), Dec 2026'
    for a in ['500 Ash St', '599 6th St', '431 Lincoln Ave']:
        geo(a, 'Wamego, KS', 'wamegoks', rack(S3, 'Bike rack - ' + a))
if __name__ == '__main__' and len(sys.argv) == 1:
    pts.clear(); run(dec18); print('points', len(pts), 'bad', bad); print('added, dup', add_pts.add(pts, 12)); print(R.STAT)

def boise():
    import pandas as pd
    from pyproj import Transformer
    T = Transformer.from_crs(3857, 4326, always_xy=True)
    B = '/tmp/d18/boise/2026-4096/Parks and Recreation/'
    S = 'City of Boise ID public records request 2026-4096 (Parks & Recreation), Dec 2026'
    x = pd.read_excel(B + 'Bike Racks.xlsx')
    for _, r in x[x.Status.fillna('') == 'Active'].iterrows():
        lo, la = T.transform(r.x, r.y)
        t = rack(S, 'Bike rack' + (f' - {r.Park}' if isinstance(r.Park, str) else ''))
        if isinstance(r.Style, str) and 'U' in r.Style: t['bicycle_parking'] = 'stands'
        P('boiseid', f'rack{r.FID}', la, lo, t)
    c = pd.read_csv(B + 'Corral Locations.csv')
    for _, r in c[c.Installed.fillna('') == 'Yes'].iterrows():
        lo, la = T.transform(r.x, r.y)
        P('boiseid', f'corral{r.FID}', la, lo, {'amenity': 'small_electric_vehicle_parking', 'name': f'Scooter / micromobility corral ({r.CorralType})', 'source': S})
if __name__ == '__main__' and 'BOISE' in sys.argv:
    pts.clear(); run(boise); print('points', len(pts), 'bad', len(bad)); print('added, dup', add_pts.add(pts, 12))

def audit18():
    X = '/tmp/d18/x/'
    # Vero Beach FL
    S = 'City of Vero Beach FL public records reply (Bikes.gdb), Dec 2026'
    g = gpd.read_file(X + 'Bikes/Bikes.gdb', layer='ParkPoints2025')
    ptsof(g, 'verobeachfl', lambda r: rep(S, 'Bike repair station - ' + str(r.Park_Name)) if 'Repair' in str(r.Amenity) else rack(S, f'{r.Amenity} - {r.Park_Name}'))
    # Holland MI
    S = 'City of Holland MI public records reply (CoH GIS data), Dec 2026'
    g = gpd.read_file(X + 'CoH_GIS_Data/Bicycle_Parking.shp')
    ptsof(g, 'hollandmi', lambda r: {k: v for k, v in dict(rack(S, r['name'] if isinstance(r['name'], str) and r['name'] else 'Bike rack'), capacity=(str(int(r.capacity)) if r.capacity == r.capacity and r.capacity else None), covered=(r.covered if isinstance(r.covered, str) else None)).items() if v})
    n = gpd.read_file(X + 'CoH_GIS_Data/Non_Motorized_Network.shp').to_crs(4326)
    dump('holland_mi_bike.json', 'hollandmi', [('Holland ' + r.Type.replace('Existing ', '').lower(), r.Type.replace('Existing ', ''), r.geometry) for _, r in n.iterrows()], S)
    # Napoleon OH
    S = 'City of Napoleon OH public records reply (trails GIS), Dec 2026'
    n = gpd.read_file(X + 'Napoleon_Trails/Trails_Merge.shp').to_crs(4326)
    dump('napoleon_oh_trails.json', 'napoleonoh', [('Napoleon trail', 'Trail', r.geometry) for _, r in n.iterrows() if r.Trail_Type != 'Utility Road'], S)
    # Clay County MO (Trails9)
    S = 'Clay County MO Sunshine request reply (trails GIS), Dec 2026'
    n = gpd.read_file(X + 'Trails9/Trails.shp').to_crs(4326)
    lab = {'SUP': 'Shared-use path', 'MBT': 'Mountain bike trail', 'ET': 'Equestrian trail', 'PHT': 'Hiking trail'}
    dump('clay_county_mo_trails.json', 'claycomo', [(r.Facility_N if isinstance(r.Facility_N, str) else 'Clay County trail', lab.get(r.Design_Typ, 'Trail'), r.geometry) for _, r in n.iterrows() if r.Design_Typ in ('SUP', 'MBT')], S)
    # Brazoria County TX park trails
    S = 'Brazoria County TX public records reply #26-4311 (park trails GIS), Dec 2026'
    n = gpd.read_file(X + 'ParkTrails/ParkTrails.shp').to_crs(4326)
    dump('brazoria_county_tx_trails.json', 'brazoriatx', [(r.Trail_Name if isinstance(r.Trail_Name, str) else 'Brazoria County park trail', 'Park trail', r.geometry) for _, r in n.iterrows()], S)
    # San Juan County UT
    S = 'San Juan County UT records reply (SJC bike lanes/racks), Dec 2026'
    n = gpd.read_file(X + 'SJC_Data_1Dec2026/SJC_BikeLanes.shp').to_crs(4326)
    n = n[~n.Type.isin(['Loop Walk', 'Pedestrian Trail', 'Equestrian Trail', 'Pedestrian'])]
    dump('san_juan_county_ut_bike.json', 'sjcut', [(f'{r.Feature}' if isinstance(r.Feature, str) and r.Feature else r.Type, r.Type, r.geometry) for _, r in n.iterrows()], S)
    for f in ['SJC_BikeRacks', 'SJC_BikeRacks_Other']:
        ptsof(gpd.read_file(X + f'SJC_Data_1Dec2026/{f}.shp'), 'sjcut', lambda r: rack(S, 'Bike rack' + (f" - {r.get('Location') or r.get('Address')}" if (r.get('Location') or r.get('Address')) else '')), namef=lambda r, i: f'{f}{i}')
    # Southbury CT addresses
    S = 'Town of Southbury CT records reply (bike rack list), Dec 2026'
    for pl, ad in [('Ballantine Park', '611 Old Field Rd'), ('Settlers Park', '280 Crook Horn Rd'), ('Ewald Park', '234 Poverty Rd'), ('Community Park', '200 Community House Rd'), ('Parks and Recreation building', '561 Main Street South'), ('Southbury Library', '100 Poverty Rd')]:
        geo(ad, 'Southbury, CT', 'southburyct', rack(S, 'Bike rack - ' + pl))
if __name__ == '__main__' and 'AUD' in sys.argv:
    pts.clear(); run(audit18); print('points', len(pts), 'bad', bad); print('added, dup', add_pts.add(pts, 12)); print(R.STAT)

def gisaudit():
    G = '/tmp/d18/gis/'
    from shapely.geometry import shape
    def F(fn): return [(f['properties'], shape(f['geometry'])) for f in json.load(open(G + fn))['features'] if f.get('geometry')]
    def pt(g): return g if g.geom_type == 'Point' else g.centroid
    # Natick MA
    S = 'Town of Natick MA records reply (ArcGIS bike map linked in reply), Dec 2026'
    for i, (p, g) in enumerate(F('a9a486973c.geojson')):
        q = pt(g); t = rack(S, 'Bike rack' + (f" - {p.get('General_Lo')}" if p.get('General_Lo') else ''))
        if p.get('Number_of_'): t['capacity'] = str(p['Number_of_'])
        P('natickma', f'r{i}', q.y, q.x, t)
    dump('natick_ma_bikelanes.json', 'natickma_bl', [(p.get('St_Name') or 'Natick bike lane', p.get('Fac_Type') or 'Bike lane', g) for p, g in F('c48dc4808f.geojson')], S)
    # Pinellas County FL (Dunedin reply)
    S = 'City of Dunedin FL records reply - Pinellas County bicycle facilities (ArcGIS), Dec 2026'
    lab = {'BIKELANE': 'Bike lane', 'TRAIL': 'Multi-use trail', 'SHARROW': 'Shared lane', 'SHOULDER': 'Paved shoulder', 'CYCLETRACK': 'Cycle track'}
    dump('pinellas_fl_bike.json', 'pinellasfl', [(p.get('LOCALNAME') or p.get('NAME') or 'Pinellas bikeway', lab[p['FACSUBCATEGORY']], g) for p, g in F('9b7c841c4d.geojson') if p.get('FACSUBCATEGORY') in lab], S)
    # Burlington VT racks
    S = 'City of Burlington VT records reply (bike parking ArcGIS map), Dec 2026'
    for i, (p, g) in enumerate(F('45d478a2d4.geojson')):
        if 'BUILDING' in str(p.get('STYLE')) or not p.get('STYLE') or not str(p.get('STYLE')).strip(): continue
        q = pt(g); t = rack(S, 'Bike rack')
        if p.get('CAPACITY') and str(p['CAPACITY']).strip() not in ('', '0'): t['capacity'] = str(p['CAPACITY']).strip()
        if p.get('COVERED') == 'YES': t['covered'] = 'yes'
        P('burlingtonvt', f'r{i}', q.y, q.x, t)
    # Asbury IA
    S = 'City of Asbury IA records reply (parks & trails ArcGIS map), Dec 2026'
    dump('asbury_ia_trails.json', 'asburyia', [(p.get('LOCAL_NAME') or 'Asbury route', p['TYPE'], g) for p, g in F('35eb1fc69f.geojson') if p.get('TYPE') in ('Mountain Bike Trail', 'Multi-Use Trail', 'Signed On-Road Route', 'Bike Lane') and p.get('STATUS') != 'Proposed'], S)
    # Charlotte County FL bike trails
    S = 'Charlotte County FL records reply (county GIS trails), Dec 2026'
    dump('charlotte_county_fl_bike.json', 'charlottefl', [(p.get('NAME') or 'Charlotte County bike trail', 'Bike trail', g) for p, g in F('37394bdcc3.geojson') if p.get('TYPE') == 'BIKE' and p.get('COMPLETE') != 'NO'], S)
    # Vilas County WI hike/bike
    S = 'Town of Plum Lake WI records reply - Vilas County recreation trails GIS, Dec 2026'
    dump('vilas_county_wi_bike.json', 'vilaswi', [(p.get('name') or 'Vilas County bike trail', 'Bike trail' if (p.get('roadcycle') in ('P', 'Yes', 'I')) else 'Mountain bike trail', g) for p, g in F('1c8c4ee6bf.geojson') if p.get('type1') == 'Hike/Bike' and (p.get('roadcycle') in ('P', 'Yes', 'I') or p.get('mtbcycle') in ('S', 'A', 'W'))], S)
    # Adams County CO
    S = 'Adams County CO records reply (open data trails), Dec 2026'
    dump('adams_county_co_trails.json', 'adamsco', [(p.get('NAME') or 'Adams County trail', 'Multi-use trail' if p.get('USE_') == 'Multi-Use' else 'Bike path', g) for p, g in F('7f3d20af51.geojson') if p.get('USE_') in ('Multi-Use', 'Bike') and p.get('PUB_ACCESS') != 'No'], S)
    # Fishers IN
    S = 'City of Fishers IN records reply (paths GIS), Dec 2026'
    dump('fishers_in_paths.json', 'fishersin', [(p.get('TRAIL_NAME') or 'Fishers multi-use trail', 'Multi-use trail', g) for p, g in F('637d4a2d89.geojson') if p.get('TYPE_') == 'MUL_USE_TR' and str(p.get('TRAIL_OWNE')).lower() != 'private'], S)
    # Kane County IL existing
    S = 'Kane County IL records reply (KKCOM bike implementation, existing only), Dec 2026'
    dump('kane_county_il_bike.json', 'kaneil', [(p.get('FACNAME') or p.get('STNAME') or 'Kane County bikeway', p.get('FACTYPE') or 'Bikeway', g) for p, g in F('f77ec148fc.geojson') if p.get('STATUS') == 'Existing'], S)
    # Amherst NY / GBNRTC
    S = 'Town of Amherst NY records reply - GBNRTC regional bike network (ArcGIS), Dec 2026'
    for i, (p, g) in enumerate(F('878588f739.geojson')):
        q = pt(g)
        t = rep(S) if 'Fix-It' in str(p.get('Category')) else rack(S)
        if p.get('USER_NumRacks') and int(p['USER_NumRacks']) > 1 and t['amenity'] == 'bicycle_parking': t['name'] = f"Bike racks ({p['USER_NumRacks']})"
        P('gbnrtcny', f'r{i}', q.y, q.x, t)
    for i, (p, g) in enumerate(F('60f08d65f7.geojson')):
        q = pt(g); P('gbnrtcny', f'bs{i}', q.y, q.x, {'amenity': 'bicycle_rental', 'name': 'Reddy Bikeshare - ' + str(p.get('Name') or 'station'), 'network': 'Reddy Bikeshare', 'source': S})
    dump('gbnrtc_ny_greenways.json', 'gbnrtc_g', [(p.get('Name') or 'Greenway trail', 'Multi-use trail', g) for p, g in F('7d1cdfb3d3.geojson')], S)
    dump('gbnrtc_ny_onroad.json', 'gbnrtc_o', [(p.get('Road_Name') or p.get('Name') or 'Bike facility', (p.get('Facility') or 'On road').replace('On Road - ', ''), g) for p, g in F('85de767843.geojson')], S)
if __name__ == '__main__' and 'GIS' in sys.argv:
    pts.clear(); run(gisaudit); print('points', len(pts), 'bad', len(bad)); print('added, dup', add_pts.add(pts, 12)); print(R.STAT)
