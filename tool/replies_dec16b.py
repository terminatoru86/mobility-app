"""Second pass 16 Dec 2026: data found by re-reading all project mail since 19 Nov (Inbox, Spam, mobility).
 - Statesville NC Greenway.shp (NextRequest #26-2306), Claremont CA Dropbox 'Bike Data', Fairfield CT FOI 26-1065,
   Northglenn CO CORA 255 OneDrive folder, Mariposa County CA ATP gdb (existing only).
 - ArcGIS web maps linked in replies: Blair NE, Fife WA, West Columbia SC, Ellensburg WA, Carver County MN (Victoria),
   NCDOT state bike routes (Sanford NC), Genesee County MI Legacy Trail (Mundy Twp), Riverton UT, Elkins WV.
Existing facilities only; proposed/planned/future, sidewalks and walking-only trails skipped.
    python3 -I tool/replies_dec16b.py
"""
import sys, json, math, hashlib, collections, re, traceback
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool'); sys.path.insert(0, '/home/claude/geomap/tool')
import add_pts, gref, geopandas as gpd, pyogrio, pandas as pd
pyogrio.set_gdal_config_options({'SHAPE_RESTORE_SHX': 'YES'})
D = '/home/claude/d16c/'; OUT = '/home/claude/mob2/data/trails_user/'
def km(ln): return sum(math.hypot((b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1])), (b[1] - a[1]) * 110.54) for a, b in zip(ln, ln[1:]))
def parts(g):
    if g.geom_type == 'LineString': return [list(g.coords)]
    if g.geom_type == 'MultiLineString': return [list(p.coords) for p in g.geoms]
    if g.geom_type == 'GeometryCollection': return [c for p in g.geoms for c in parts(p)]
    return []
STAT = []
def dump(fn, key, rows, src, kind='bicycle'):
    grp = collections.defaultdict(list)
    for nm, lab, g in rows:
        if g is not None and not g.is_empty: grp[(str(nm), lab)] += parts(g)
    out = []
    for (n, l), ls in sorted(grp.items()):
        ls = [[c[:2] for c in x] for x in ls]
        out.append({'id': 'a/' + hashlib.sha1(f'{key}|{n}|{l}'.encode()).hexdigest()[:12], 'name': n, 'ref': None, 'kind': kind, 'network': None, 'operator': None,
                    'km': round(sum(km(x) for x in ls), 2), 'tags': {'bike_facility': l}, 'source': src, 'url': None,
                    'lines': [[v for c in x for v in (round(c[1], 5), round(c[0], 5))] for x in ls if len(x) > 1]})
    json.dump(out, open(OUT + fn, 'w'), separators=(',', ':')); STAT.append((fn, len(out), round(sum(x['km'] for x in out), 1))); print(STAT[-1])
pts, bad = [], []
def P(key, name, la, lo, tags):
    if not (17 < la < 72 and -180 < lo < -60): bad.append((key, name, la, lo)); return
    pts.append([add_pts.hid(key, name, round(la, 6), round(lo, 6)), round(la, 6), round(lo, 6), tags])
CEN = {}
def geo(q, city, key, tags, maxkm=8):
    if city not in CEN:
        c = gref.geocode(city); CEN[city] = (c[1], c[0]) if c else None
    c0 = CEN[city]; g = gref.geocode(f'{q}, {city}')
    if not c0 or not g or g[2] < 85 or math.hypot((g[0] - c0[1]) * 84, (g[1] - c0[0]) * 111) > maxkm: bad.append((city, q, g)); return
    P(key, q, g[1], g[0], dict(tags, name=tags.get('name') or q))
def rack(src, n=None, **k): return dict({'amenity': 'bicycle_parking', 'name': n or 'Bike rack', 'source': src}, **k)
def rep(src, n=None, **k): return dict({'amenity': 'bicycle_repair_station', 'name': n or 'Bike repair station', 'source': src}, **k)
def ptsof(df, key, tagf, namef=lambda r, i: str(i)):
    df = df.to_crs(4326)
    for i, (_, r) in enumerate(df.iterrows()):
        g = r.geometry
        if g is None or g.is_empty: continue
        if g.geom_type != 'Point': g = g.centroid if g.geom_type != 'MultiPoint' else g.geoms[0]
        P(key, namef(r, i), g.y, g.x, tagf(r))
def run(f):
    try: f()
    except Exception: print('FAILED', f.__name__); traceback.print_exc()


from shapely.geometry import shape
W = json.load(open(D + 'webmaps_dec16.json'))
def wl(city, layer): return [f for L in W[city] if L['layer'] == layer for f in L['features'] if f.get('geometry')]
def G(f): return shape(f['geometry'])
def statesville():
    g = gpd.read_file(D + 'Greenway.shp').set_crs(2264, allow_override=True).to_crs(4326)
    dump('statesville_nc.json', 'statesville', [('Statesville Greenway', 'Greenway (shared-use path)', x) for x in g.geometry], 'City of Statesville NC records reply #26-2306 (Greenway.shp), Dec 2026')
def claremont():
    S = 'City of Claremont CA records reply (Dropbox Bike Data), Dec 2026'; p = D + 'Bike Data/'
    r = gpd.read_file(p + 'Claremont_BikeRoutes.shp').to_crs(4326); r = r[~r.TRAIL_TYPE.fillna('PROPOSED').str.upper().str.startswith('PROPOSED')]
    lab = lambda t: {'CLASS I BIKE ROUTE': 'Bike path (Class I)', 'CLASS II BIKE ROUTE': 'Bike lane (Class II)', 'CLASS III BIKE ROUTE': 'Bike route (Class III)', 'Regional Bikeway': 'Regional bikeway'}.get(t, 'Trail')
    t = gpd.read_file(p + 'Trail_BikePath.shp').to_crs(4326)
    t = t[t.Name.fillna('').str.contains('Class I|Class II|Mt. Bike|Thompson Creek') & ~t.Name.fillna('').str.startswith('Proposed')]
    dump('claremont_ca.json', 'claremont', [('Claremont bikeway', lab(x.TRAIL_TYPE), x.geometry) for _, x in r.iterrows()] + [(x.Name if 'Thompson' in x.Name else 'Claremont bikeway', 'Mountain bike trail' if 'Mt. Bike' in x.Name else 'Bike path (Class I)' if 'Class I ' in x.Name + ' ' or 'Thompson' in x.Name else 'Bike lane (Class II)', x.geometry) for _, x in t.iterrows()], S)
    ptsof(gpd.read_file(p + 'BikeLockers.shp'), 'claremont', lambda x: rack(S, 'Bike lockers', bicycle_parking='lockers'), lambda r, i: 'lock' + str(i))
    ptsof(gpd.read_file(p + 'BikeParking.shp'), 'claremont', lambda x: rack(S, 'Bike parking'), lambda r, i: 'park' + str(i))
def fairfield_ct():
    b = gpd.read_file(D + 'FOI 26-1065 Bike/20261207_Bike/Fairfield_BikeRoutes.shp').to_crs(4326)
    lab = {'sharedRoadway': 'Shared roadway (signed route)', 'bikeLane': 'Bike lane', 'sharedUsePaths': 'Shared-use path'}
    dump('fairfield_ct.json', 'fairfieldct', [('Fairfield bikeway', lab.get(x.Type, 'Bikeway'), x.geometry) for _, x in b.iterrows()], 'Town of Fairfield CT records reply FOI 26-1065 (bike routes GIS), Dec 2026')
def northglenn():
    S = 'City of Northglenn CO records reply CORA 255 (GIS), Dec 2026'; p = D + 'OneDrive_2026-12-16/CORA 255 Data/'
    t = gpd.read_file(p + 'Northglenn_Trails.shp').to_crs(4326); t = t[(t.USE_ == 'Multi-Use') & (t.OTHER != 'Sidewalk')]
    n = gpd.read_file(p + 'Bike_Network_Improvements.shp').to_crs(4326); n = n[(n.Status == 'Existing') & ~n.Descriptio.str.contains('Sidewalk')]
    dump('northglenn_co.json', 'northglenn', [(x.NAME if isinstance(x.NAME, str) and x.NAME.strip() else 'Northglenn trail', 'Multi-use trail', x.geometry) for _, x in t.iterrows()] +
         [('Northglenn bikeway', x.Descriptio, x.geometry) for _, x in n.iterrows()], S)
    def tg(x):
        ty = str(x.TYPE)
        if 'Repair' in ty: return rep(S)
        if 'Locker' in ty: return rack(S, 'E-bike locker with charging', bicycle_parking='lockers', charging='yes')
        if 'E-Bike' in ty: return rack(S, 'E-bike rack with charging', charging='yes')
        return rack(S, 'Bike & skateboard rack' + (f' - {x.PARK_NAME}' if isinstance(x.PARK_NAME, str) else ''))
    ptsof(gpd.read_file(p + 'Bike_Assets.shp'), 'northglenn', tg)
def mariposa():
    g = D + '7 - Mariposa_County_ATP_Data_Export.gdb/Mariposa_County_ATP_Data_Export.gdb'
    e = gpd.read_file(g, layer='Existing_Bike_Facilities').to_crs(4326)
    dump('mariposa_county_ca.json', 'mariposa', [('Mariposa shared-use path', str(x.Class), x.geometry) for _, x in e.iterrows()], 'Mariposa County CA records reply (ATP data, existing only), Dec 2026')
    b = gpd.read_file(g, layer='Bicycle_Parking'); b = b[~b.Existing_Proposed.fillna('').str.startswith('Proposed')]
    if len(b): ptsof(b, 'mariposa', lambda x: rack('Mariposa County CA records reply (ATP data), Dec 2026', f'Bike rack - {x.Note}' if isinstance(x.Note, str) else None))
def webmaps():
    S = lambda c: f'{c} records reply (city ArcGIS web map linked in the reply), Dec 2026'
    f = wl('Blair NE', 'Trail System'); seen = set(); rows = []
    for x in f:
        p = x['properties']
        if p.get('status') != 'existing' or p.get('Class') in ('Walking Trail', None, 'None', 'NA') or p.get('OBJECTID') in seen: continue
        seen.add(p.get('OBJECTID')); rows.append(('Blair trail system', {'Class I': 'Shared-use path (Class I)', 'Class II': 'Bike lane (Class II)', 'Share-the-Road': 'Share-the-road route'}.get(p['Class'], 'Bikeway'), G(x)))
    dump('blair_ne.json', 'blair', rows, S('City of Blair NE'))
    dump('fife_wa.json', 'fife', [('Fife trail', 'Paved trail' if 'Paved' in str(x['properties'].get('Status')) else 'Earthen trail', G(x)) for x in wl('Fife WA', 'Fife Trails')], S('City of Fife WA'))
    seen = set(); rows = []
    for x in wl('West Columbia SC', 'Bikeways'):
        k = x['properties'].get('OBJECTID')
        if k in seen: continue
        seen.add(k); n = x['properties'].get('Name') or ''
        rows.append((n if 'River' in n or 'Riverwalk' in n else 'Riverwalk trail', 'Bike lane' if x['properties'].get('TYPE') == 'Bike Lane' else 'Riverwalk / greenway trail', G(x)))
    dump('west_columbia_sc.json', 'westcolumbia', rows, S('City of West Columbia SC'))
    rows = [('Ellensburg bikeway', {'Bike Lane': 'Bike lane', 'Bike Blvd': 'Bike boulevard', 'Shared Use': 'Shared-use path'}[x['properties']['Type']], G(x)) for x in wl('Ellensburg WA', 'Bike Routes') if x['properties'].get('Type') in ('Bike Lane', 'Bike Blvd', 'Shared Use')]
    rows += [('Ellensburg shared-use path', 'Shared-use path', G(x)) for x in wl('Ellensburg WA', 'Shared Use Path')]
    dump('ellensburg_wa.json', 'ellensburg', rows, S('City of Ellensburg WA'))
    seen = set(); rows = []
    for L in W['Victoria MN (Carver Co)']:
        if L['layer'] != 'Recreation Trails': continue
        for x in L['features']:
            p = x['properties']; k = p.get('OBJECTID') or p.get('FID')
            if k in seen or not x.get('geometry'): continue
            seen.add(k)
            if p.get('Status') == 'Open' and p.get('SystemType') in ('Regional', 'State', 'County'):
                rows.append((p.get('TrailName') or p.get('Name') or f"{p.get('SystemType')} trail", f"{p.get('SystemType')} trail (open)", G(x)))
    dump('carver_scott_mn_trails.json', 'carvermn', rows, S('City of Victoria MN') + ' - Carver/Scott County regional, state and county trails (open)')
    dump('nc_state_bike_routes.json', 'ncdot', [(x['properties'].get('RouteName') or x['properties'].get('ROUTE_NAME') or 'NC state bike route', 'NC state bicycle route (signed)', G(x)) for x in wl('Sanford NC', 'NC_State_Bike_Routes_2024updates')], S('City of Sanford NC') + ' - NCDOT statewide bicycle routes')
    rows = [(x['properties'].get('LegTrail') or 'Genesee County trail', 'Mountain bike trail' if x['properties'].get('TRAILTYP') == 'Mountain Bike' else 'Bike lane' if x['properties'].get('TRAILTYP') == 'Bike Lane' else 'Multi-use trail',
             G(x)) for x in wl('Mundy Twp MI (Genesee Co)', 'Major Trail Segments') if x['properties'].get('STATUS') == 'Existing' and 'Sidewalk' not in str(x['properties'].get('TRAILTYP'))]
    dump('genesee_county_mi_legacy_trail.json', 'genesee', rows, S('Charter Township of Mundy MI') + ' - Genesee County Legacy Trail')
    rows = [('Riverton canal trail', 'Canal trail', G(x)) for x in wl('Riverton UT', 'Canal_Trails_Shape')]
    rows += [(str(x['properties'].get('NAME')).title(), 'Creek trail (existing)', G(x)) for x in wl('Riverton UT', 'Proposed Creek Trail Ownership') if x['properties'].get('TRAIL_TYPE') == 'EXISTING']
    rows += [('Herriman-Riverton trail', 'Multi-use trail', G(x)) for x in wl('Riverton UT', 'HerrimanRivertonTrail')]
    dump('riverton_ut.json', 'riverton', rows, S('Riverton City UT'))
    dump('elkins_wv.json', 'elkins', [(x['properties'].get('trailName') or x['properties'].get('name') or 'Elkins trail', f"Trail ({x['properties'].get('trailSurface')})", G(x)) for x in wl('Elkins WV', 'Elkins_Trails') if x['properties'].get('bike') == 'Yes'],
         S('City of Elkins WV') + ' (bike=Yes only)', kind='mtb')
if not set(sys.argv) & {'EXTRA','TEXT','BUR','HH','HRF'}:
  for f in [statesville, claremont, fairfield_ct, northglenn, mariposa, webmaps]:
    run(f)
if not set(sys.argv) & {'EXTRA','TEXT','BUR','HH','HRF'}:
  print('points', len(pts), collections.Counter(p[3]['amenity'] for p in pts))
  print('added, dup', add_pts.add(pts, 12))
  json.dump({'lines': STAT, 'points': len(pts)}, open('/home/claude/d16c/dec16b_stats.json', 'w'))

# --- added after second mail pass (attachments downloaded from Yahoo)
def effingham_greenville():
    D2 = '/home/claude/d16d/'
    e = gpd.read_file(D2 + 'eff/Bikepaths.shp').to_crs(4326)
    dump('effingham_county_il.json', 'effinghamil', [(x.Trail_Name if isinstance(x.Trail_Name, str) else 'Effingham TREC trail', 'Trail (TREC)', x.geometry) for _, x in e.iterrows()],
         'Effingham County IL records reply (Bikepaths shapefile, TREC trails), Dec 2026')
    m = gpd.read_file(D2 + 'gv/moto/MOTORCYCLE_PARKING/MOTORCYCLE_PARKING_FACILITIES.shp')
    ptsof(m, 'greenvilleil', lambda x: {'amenity': 'motorcycle_parking', 'name': f'Motorcycle parking ({x.TYPE2})', 'source': 'City of Greenville IL records reply (MOTORCYCLE_PARKING), Dec 2026'}, lambda r, i: 'moto' + str(i))
if __name__ == '__main__' and 'EXTRA' in sys.argv:
    pts.clear(); run(effingham_greenville); print(add_pts.add(pts, 12))
def text_more():
    for q, city, key, t in [('Edythe L Dyer Community Library, 269 Main Rd N', 'Hampden, ME', 'hampdenme', rack('Town of Hampden ME FOAA 2026-35 reply, Dec 2026', 'Bike rack - Edythe Dyer Community Library')),
                            ('Kades Playground', 'Herculaneum, MO', 'herculaneum', rack('City of Herculaneum MO records reply, Dec 2026', 'Bike rack - Kades Playground')),
                            ('Hayes Township Hall, 2051 W Townline Lake Rd', 'Harrison, MI', 'hayestwp', rack('Hayes Township (Clare Co) MI records reply, Dec 2026', 'Bike racks - township playground')),
                            ('Hayes Township Hall, 2051 W Townline Lake Rd', 'Harrison, MI', 'hayestwp', rep('Hayes Township (Clare Co) MI records reply, Dec 2026', 'Bike repair station - township playground'))]:
        geo(q, city, key, t, 15)
if __name__ == '__main__' and 'TEXT' in sys.argv:
    pts.clear(); run(text_more); print(add_pts.add(pts, 12), bad)
def burbank_indianwells():
    D3 = '/home/claude/d16e/'; S = 'City of Burbank CA records reply (cloud share: bikeways + bicycle racks), Dec 2026'
    b = gpd.read_file(D3 + 'bur/Bikes etc 12-2026/bikeways.shp').to_crs(4326)
    lab = {'Class I': 'Bike path (Class I)', 'Class II': 'Bike lane (Class II)', 'Class III': 'Bike route (Class III)', 'Class IV': 'Separated bikeway (Class IV)'}
    dump('burbank_ca.json', 'burbank', [(x.Name if isinstance(x.Name, str) and x.Name else 'Burbank bikeway', lab.get(x.Class, 'Bikeway'), x.geometry) for _, x in b.iterrows()], S)
    ptsof(gpd.read_file(D3 + 'bur/Bikes etc 12-2026/bicycleracks.shp'), 'burbank', lambda x: rack(S, f'Bike rack - {x.Descript}' if isinstance(x.Descript, str) and x.Descript.strip() else None))
    w = gpd.read_file(D3 + 'iw/Bikeways.gdb', layer='Indian_Wells_Bikeway').to_crs(4326); w = w[w.Class_E.astype(float) > 0]
    dump('indian_wells_ca.json', 'indianwells', [(x.Name if isinstance(x.Name, str) and x.Name else 'Indian Wells bikeway', 'Bike lane (Class II)' if float(x.Class_E) == 2 else 'Bike route (Class III)', x.geometry) for _, x in w.iterrows()],
         'City of Indian Wells CA records reply (ShareFile Bikeways.gdb, existing classes), Dec 2026')
if __name__ == '__main__' and 'BUR' in sys.argv:
    pts.clear(); run(burbank_indianwells); print(add_pts.add(pts, 12))
def howard_herriman():
    D4 = '/home/claude/d16f/'
    S = 'Howard County MD PIA0003859 reply (2026 Existing Bike Facilities, signed routes), Dec 2026'
    h = gpd.read_file(D4 + 'hc/2026 Existing Bike Facilities.shp').to_crs(4326)
    rows = [('Columbia pathway' if x.Owner == 'Columbia Association' else 'Howard County bikeway', str(x.BMC_FACI_1), x.geometry) for _, x in h.iterrows()]
    for f, n in [('MD 32 Signed Bike Route.shp', 'MD 32 signed bike route'), ('Indigo Route.shp', 'Indigo Route')]:
        rows += [(n, 'Signed bike route', g) for g in gpd.read_file(D4 + 'hc/' + f).to_crs(4326).geometry]
    dump('howard_county_md.json', 'howardmd', rows, S)
    S2 = 'Herriman City UT GRAMA reply (OneDrive: bike lanes, trails/paths, racks), Dec 2026'
    l = gpd.read_file(D4 + 'her/BikeLane.shp').to_crs(4326)
    t = gpd.read_file(D4 + 'her/BikeTrailsPaths.shp').to_crs(4326); t = t[t.DIFFICULIT.fillna('') != 'HIKING ONLY']
    dump('herriman_ut.json', 'herriman', [('Herriman bike lane', 'Bike lane', g) for g in l.geometry] +
         [(x.NAME if isinstance(x.NAME, str) and x.NAME.strip() else 'Herriman trail', f'{x.Type} trail', x.geometry) for _, x in t[t.Type.isin(['Paved', 'Dual'])].iterrows()], S2)
    dump('herriman_ut_mtb.json', 'herrimanmtb', [(x.NAME if isinstance(x.NAME, str) and x.NAME.strip() else 'Herriman dirt trail', f'{x.Type} trail ({str(x.DIFFICULIT).lower()})', x.geometry) for _, x in t[~t.Type.isin(['Paved', 'Dual'])].iterrows()], S2, kind='mtb')
    ptsof(gpd.read_file(D4 + 'her/BikeRack.shp'), 'herriman', lambda x: rack(S2, f'Bike rack - {x.Name}' if isinstance(x.Name, str) else None))
if __name__ == '__main__' and 'HH' in sys.argv:
    pts.clear(); run(howard_herriman); print(add_pts.add(pts, 12))
def hoodriver_franklin():
    D5 = '/home/claude/d16n/'
    S = 'Hood River County OR records reply (ArcGIS layers: recreational trails, multi-use pathways, Historic Columbia River Highway State Trail), Dec 2026'
    r = gpd.read_file(D5 + 'Recreational_Trails_Public.geojson')
    r = r[r.Primary_Usage.isin(['Mountain Bike', 'Adaptive Bike'])]
    dump('hood_river_county_or_mtb.json', 'hoodrivermtb', [(x.Trail_Name if isinstance(x.Trail_Name, str) and x.Trail_Name.strip() else 'Hood River MTB trail', f'{x.Primary_Usage} trail' + (f' ({str(x.Difficulty).lower()})' if isinstance(x.Difficulty, str) else ''), x.geometry) for _, x in r.iterrows()], S, kind='mtb')
    m = gpd.read_file(D5 + 'Multi_Use_Pathway.geojson')
    h = gpd.read_file(D5 + 'HISTORIC_COLUMBIA_HIGHWAY_TRAIL_OPRD.geojson')
    dump('hood_river_county_or.json', 'hoodriver', [(str(x.NAME).title(), 'Multi-use pathway', x.geometry) for _, x in m.iterrows()] +
         [('Historic Columbia River Highway State Trail', 'Shared-use trail (bikes allowed)', g) for g in h.geometry], S)
    geo('604 Main Street', 'Franklin, LA', 'franklinla', rack('City of Franklin LA records reply, Dec 2026', 'Bike rack - 604 Main Street'), 6)
if __name__ == '__main__' and 'HRF' in sys.argv:
    pts.clear(); run(hoodriver_franklin); print(add_pts.add(pts, 12), bad)
def waco():
    W = '/home/claude/waco/'
    S = 'City of Waco TX public information release W109845-120326 (GIS + asset list), Dec 2026'
    c = gpd.read_file(W + 'CameronParkTrails.shp').to_crs(4326)
    dump('waco_tx_cameron_park_mtb.json', 'wacocpmtb', [(x.NAME if isinstance(x.NAME, str) and x.NAME.strip() else 'Cameron Park trail', f'Mountain bike trail ({str(x.DIFFICULTY).lower()})' if isinstance(x.DIFFICULTY, str) else 'Mountain bike trail', x.geometry) for _, x in c.iterrows()], S, kind='mtb')
    b = gpd.read_file(W + 'PublicWorksAssetBikeLanes.shp').to_crs(4326)
    dump('waco_tx_bike_lanes.json', 'wacolanes', [(str(x.ROAD_NAME).title(), 'Bike lane (painted)' if x.BIKELANE_T == 'Standard Painted Path' else 'Shared-use path', x.geometry) for _, x in b.iterrows()], S)
    df = pd.read_csv(W + 'BikeRacks-BikeRepairStations_-_2026-1210.csv', encoding='utf-8-sig')
    for _, r in df.iterrows():
        nm = str(r['Location Name']).strip()
        t = rep(S, f'Bike repair station - {nm}') if 'Repair' in str(r['Property Feature Type']) else rack(S, f'Bike rack - {nm}')
        P('waco' + str(r['EAM Asset ID']), nm, float(r['Latitude']), float(r['Longitude']), t)
if __name__ == '__main__' and 'WACO' in sys.argv:
    pts.clear(); run(waco); print(add_pts.add(pts, 12), bad)
def dec16e():
    E = '/home/claude/d16e/'
    S = 'City of Washington UT GRAMA reply (Parks & Trails ArcGIS layers), Dec 2026'
    g = gpd.read_file(E + 'wa_4.geojson')
    g = g[(g.MTBCYCLE == 'Yes') | (g.ROADCYCLE == 'Yes')]
    dump('washington_ut.json', 'washingtonut', [(x.NAME if isinstance(x.NAME, str) and x.NAME.strip() else 'Washington City trail', 'Paved multi-use trail' if x.SURFTYPE in ('Asphalt', 'Concrete') else 'Trail (bikes allowed)', x.geometry) for _, x in g.iterrows()], S)
    r = gpd.read_file(E + 'wa_1.geojson'); r = r[r.BIKE == 'Yes']
    dump('red_cliffs_nca_ut_mtb.json', 'redcliffsmtb', [(x.TRAIL_NAME if isinstance(x.TRAIL_NAME, str) else 'Red Cliffs trail', f'Mountain bike trail ({str(x.TYPE).strip().lower()})', x.geometry) for _, x in r.iterrows()], S + ' - Red Cliffs NCA trails layer', kind='mtb')
    a = pd.read_excel(E + 'alameda.xlsx', sheet_name='BikeRackExport_WGS')
    SA = 'County of Alameda CA public records request 26-1370 (Bike Parking Locations WGS, 12/11/26)'
    for i, x in a.iterrows():
        P('alamedaco', f'Bike rack {i}', float(x['Latitude (N)']), float(x['Longitude (W)']), rack(SA, 'Bike rack (County facility)', capacity=str(int(x.Parking_Spaces)) if x.Parking_Spaces == x.Parking_Spaces else None))
    P('downsil', 'McManus Park', 40.3955213, -88.8722791, rack('Village of Downs IL records reply, Dec 2026', 'Bike rack - McManus Park'))
    geo('Edythe Dyer Community Library, 269 Main Road North', 'Hampden, ME', 'hampdenme', rack('Town of Hampden ME FOAA 2026-35 response, Dec 2026', 'Bike rack - Edythe Dyer Community Library'), 8)
if __name__ == '__main__' and 'D16E' in sys.argv:
    pts.clear(); run(dec16e); print(add_pts.add(pts, 12), bad)
def dec16f():
    F = '/home/claude/d16f/'
    S = 'City of North Las Vegas NV records reply PRR-13313 (BikeData GIS), Dec 2026'
    a = gpd.read_file(F + 'BikeData/MappingLayerObject_object_at_0x000001A1EF92D030.shp').to_crs(4326)
    b = gpd.read_file(F + 'BikeData/MappingLayerObject_object_at_0x000001A1EF922F60.shp').to_crs(4326)
    rows = [(str(x.NAME).title() if isinstance(x.NAME, str) else 'North Las Vegas path', str(x.TYPE).capitalize(), x.geometry) for _, x in a[a.PLAN_ORIG == 'Existing'].iterrows()]
    rows += [(str(x.NAME).title() if isinstance(x.NAME, str) else 'North Las Vegas bikeway', str(x.TYPE).capitalize(), x.geometry) for _, x in b[b.PLAN_ORIG == 'Existing'].iterrows()]
    dump('north_las_vegas_nv.json', 'nlvnv', rows, S)
    SB = 'City of Bishop CA reply (BishopBikeData GIS), Dec 2026'
    t = gpd.read_file(F + 'BishopBikeData/TrailsForMOB.shp').to_crs(4326)
    t = t[(t.Status == 'Existing') & (~t.Type.str.contains('OHV|County Road', na=False))]
    dump('bishop_ca_trails.json', 'bishopca', [(x.Name if isinstance(x.Name, str) else 'Bishop trail', 'Paved bike path' if x.Type == 'Paved Bike Path' else f'Dirt trail ({str(x.Type).lower()})', x.geometry) for _, x in t.iterrows()], SB, kind='mtb')
    SM = 'City of Milton WA records reply (GIS: bicycle lanes, trails, racks), Dec 2026'
    r = gpd.read_file(F + 'Bicycle_Racks/Bicycle_Racks.shp').to_crs(4326)
    for i, x in r.iterrows(): P('miltonwa', f'rack{i}', x.geometry.y, x.geometry.x, rack(SM, 'Bike rack (City of Milton)'))
    l = gpd.read_file(F + 'Bicycle_Lane/Bike_Network.shp').to_crs(4326)
    tr = gpd.read_file(F + 'Trails6/Trails.shp').to_crs(4326)
    dump('milton_wa.json', 'miltonwa', [('Milton bike lane', 'Bike lane', g) for g in l.geometry] + [('Interurban Trail', 'Shared-use trail', g) for g in tr.geometry], SM)
if __name__ == '__main__' and 'D16F' in sys.argv:
    pts.clear(); run(dec16f); print(add_pts.add(pts, 12), bad)
