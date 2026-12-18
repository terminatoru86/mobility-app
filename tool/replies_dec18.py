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
