"""23 Dec 2026 (evening): map layers sent or linked by the records offices in the replies of 23 December: Tucson AZ, Prior Lake MN,
Carmel IN, Rockford region IL, Carnation WA, Wisconsin Dells WI, Marshfield WI, West Plains MO, Buena Vista County IA, Tonawanda NY,
South Haven MI, plus racks (Wellesley MA, Lakewood CA, Carmel IN, Brockport NY ...). Existing only; no sidewalks, no private paths."""
import sys; Y = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
import replies_dec23g as G
from replies_dec23g import *
W = '/tmp/ml/w/'
def F(f): return json.load(open(W + f + '.json'))['features']
def GP(f): return [{'properties': {'t': t}, 'geometry': {'type': 'LineString', 'coordinates': [(x, y) for y, x in q]}} for t, q in json.load(open(W + f + '.json')) if len(q) > 1]
nc, nd = Near('carnwa'), Near('dellswi')
def tuc(r, c):
    if r['Status'] == 'Complete' and r['Include'] == 'Include': n = V(r, 'ProjectName'); return n and (n, V(r, 'FacilityType').replace('Shared-Use Path', SUP).replace('The Loop', 'Shared-use path (The Loop)') or 'Bikeway')
def pl(r, c):
    s = V(r, 'SystemDesignation')
    if V(r, 'Surface_Type') != 'Trail' or V(r, 'Jurisdiction') == 'Private' or M('sidewalk|private|chips', s): return
    return ({'Scott County Trail': 'Scott County trail, Prior Lake', 'Three Rivers Trail': 'Three Rivers Park District trail', 'SMSC Trail': 'SMSC trail, Prior Lake', 'State Trail': 'State trail, Prior Lake'}.get(s, 'Prior Lake trail'), 'Paved trail')
def car(r, c):
    if r['Status'] in ('Private', 'Planned') or V(r, 'TRAIL_USE') == 'Pedestrian' or r['TYPE'] == 'SCH_MUL_TR': return
    n = V(r, 'TRAIL_NAME'); t = {'BIKE_LANE': BL, 'PRK_MUL_TR': SUP, 'MUL_USE_TR': SUP, 'PRK_PATH': 'Park path open to bicycles'}.get(r['TYPE'])
    return t and (n or {BL: 'Carmel bike lane', SUP: 'Carmel multi-use path'}.get(t, 'Carmel park path'), t)
def rock(r, c):
    d = r['desc']; t = re.search(r'(?:Bike Type|FAC Type): ([^:]*?)(?= Length|  )', d); t = t[1] if t else ''
    if not r['name'] or not t or M('unpaved.*mountain|proposed', d): return
    return (r['name'], {'Shared Use Path': SUP, 'Sidepath': 'Side path', 'Side Path': 'Side path'}.get(t, t.capitalize()))
def carn(r, c):
    t = r['t']; s = nc(c)
    if t in ('path', 'gravel'): return ('Snoqualmie Valley Trail' if t == 'gravel' and s == '' and max(y for _, y in c) - min(y for _, y in c) > .01 else 'Carnation trail', 'Paved trail' if t == 'path' else 'Gravel trail')
    return (s or 'Carnation bicycle route', {'lane': BL, 'busy': 'Bike route (heavy traffic road)', 'route': 'Bike route (light traffic road)'}[t])
def dells(r, c):
    t = r['t']; s = nd(c)
    if t == 'path': return ('Wisconsin Dells multi-use path', SUP)
    if t == 'shoulder': return (s or 'Wisconsin Dells paved shoulder', 'Paved shoulder')
    if t == 'bl': return (s or 'Wisconsin Dells bike lanes', BL)
def marsh(r, c):
    n = V(r, 'TITLE') or V(r, 'title'); l = r['layer']
    if n in ('Line', 'Trail-Color') or M('zoo|hamus', n): return    # inside the zoo / nature preserve: walking paths
    road = M('on-road', n + l); return (n.replace(' - On-Road', ''), 'Bike route (on road)' if road else 'Trail')
def ton(r, c):
    if r['t'].startswith('((85, 255, 0)') or r['t'].startswith('((38, 115, 0)'): return ('Town of Tonawanda multi-use path', SUP)
def shv(r, c): return r['name'].endswith('- Existing') and ('Blue Star Trail', SUP)
R = [
 ('tucson_az_low_stress_gis', 'City of Tucson AZ Low Stress Bicycle Network (complete), linked in records reply PRR 17433', 'tuc', tuc),
 ('prior_lake_mn_trails_gis', 'City of Prior Lake MN trails GIS, linked in the records reply', 'pl_tr', pl),
 ('carmel_in_paths_gis', 'City of Carmel IN multi-use paths GIS, linked in the records reply', 'car1', car), ('carmel_in_lanes_gis', 'City of Carmel IN bike lanes GIS, linked in the records reply', 'car2', car),
 ('carmel_in_parks_gis', 'City of Carmel IN park paths GIS (pedestrians and bicycles), linked in the records reply', 'car3', car),
 ('rockford_region_il_map', 'Rockford Region Bike Path Map (Region 1 Planning Council), linked by Machesney Park IL', 'rockf', rock),
 ('carnation_wa_bicycle_map', 'City of Carnation WA Bicycle Route Map (georeferenced PDF), records reply', 'carnation_wa', carn),
 ('wisconsin_dells_wi_map', 'City of Wisconsin Dells WI bike map (georeferenced PDF), records reply', 'wisconsin_dells_wi', dells),
 ('marshfield_wi_trails', 'Bike Marshfield WI trail map, linked in the records reply', 'marsh', marsh),
 ('west_plains_mo_bike_routes', 'City of West Plains MO bike routes GIS, linked in the records reply', 'wp', lambda r, c: (V(r, 'route'), 'Bike route')),
 ('buena_vista_county_ia_trails', 'Buena Vista County IA records reply (trails GIS, current)', 'bv', lambda r, c: r.get('Type') == 'Current' and ('Storm Lake trail, Buena Vista County', 'Multi-use trail')),
 ('tonawanda_ny_paths', 'Town of Tonawanda NY multi-use paths map (georeferenced PDF, existing), records reply', 'tonawanda_ny', ton),
 ('south_haven_mi_blue_star', 'Blue Star Trail map, linked by South Haven MI', 'shaven', shv),
]
def lines():
    G.own.clear(); G.own.update(k for k, *_ in R); G.I = build(G.own); G.NEW.clear(); tot = 0
    for k, s, f, fn in R:
        o = []; a = b = 0; rp = near = 0; n = collections.Counter(); se = set()
        for x in (GP(f) if f in ('carnation_wa', 'wisconsin_dells_wi', 'tonawanda_ny') else F(f)):
            g0 = x['geometry'] or {}
            if 'LineString' not in g0.get('type', ''): continue
            for p in ([g0['coordinates']] if g0['type'] == 'LineString' else g0['coordinates']):
                c = [(q[0], q[1]) for q in p]
                if len(c) < 2: continue
                q = [z for w in c for z in (w[1], w[0])]; L = km(q)
                if L < .008: continue
                v = fn(x['properties'], c)
                if not v or not v[0]: continue
                a += L; sm = sam(q); hh = cover(sm)
                if hh.mean() >= .7: continue
                for c2 in runs(sm, hh, c, L):
                    q2 = [z for w in c2 for z in (w[1], w[0])]; s2 = sam(q2)
                    if cover(s2[::3], 3).mean() >= .85: near += km(q2); continue
                    w = [any(int(z) in se for z in [KEY(u[0] + i * S, u[1] + j * S) for i in (-1, 0, 1) for j in (-1, 0, 1)]) for u in s2[::2]]
                    if len(w) > 4 and sum(w) >= .75 * len(w): rp += km(q2); continue
                    se.update(map(int, KEY(*s2.T))); l = LineString(c2).simplify(.00002); K = km([z for w in l.coords for z in (w[1], w[0])]); b += K; n[v] += K; o.append((v[0], v[1], l))
        if se: G.NEW.append(np.unique(np.fromiter(se, np.int64)))
        tot += b; print(k, 'usable', round(a, 1), 'new', round(b, 1), 'repeated', round(rp, 1), 'near', round(near, 1), {u: round(w, 1) for u, w in n.most_common(9)}, flush=True)
        if 'LINES' in Y and o: dump(k + '.json', k.replace('_', ''), o, s + ', Dec 2026')
    print('TOTAL', round(tot))
def points():
    pts.clear(); YR = ', Dec 2026'
    for i, x in enumerate(F('wellesley')):
        a = x['properties']; lo, la = x['geometry']['coordinates']; n = V(a, 'SiteName'); s = int(float(a.get('BikeSpaces') or 0)); P('wellesleyma', f'{i}', la, lo, dict(rack('Town of Wellesley MA records reply (bike racks GIS)' + YR, 'Bike rack' + (' - ' + n if n else '')), **({'capacity': str(s)} if s else {})))
    for i, x in enumerate(F('lakewood')): lo, la = x['geometry']['coordinates']; P('lakewoodca', f'{i}', la, lo, rack('City of Lakewood CA records reply (bike_racks GIS)' + YR, 'Bike rack'))
    for x in F('carr'):
        a = x['properties']
        if not x['geometry']: continue
        lo, la = x['geometry']['coordinates']; S_ = 'City of Carmel IN bike racks GIS, linked in the records reply' + YR; b = V(a, 'Building_Tenant') or V(a, 'Address'); am = V(a, 'Bike_amenities'); pr = V(a, 'Ownership') == 'Private'
        t = dict(rack(S_, ('Bike locker' if a['Rack_Type'] == 'Locker' else 'Bike rack') + (' - ' + b if b else '')), **({'capacity': str(a['Num_Spots'])} if a['Num_Spots'] else {}), **({'access': 'customers'} if pr else {})); P('carmelin', V(a, 'AssetID') or str(a['OBJECTID']), la, lo, t)
        if M('fix|pump', am): P('carmelin', 'fix' + str(a['OBJECTID']), la, lo, rep(S_, 'Bike repair station' + (' and pump' if M('pump', am) else '') + (' - ' + b if b else '')))
    for x in F('brock'):
        a = x['properties']
        if x['geometry']['type'] == 'Point' and M('bike rac', a['desc']): lo, la = x['geometry']['coordinates']; P('brockportny', a['name'], la, lo, rack('Village of Brockport NY parks map, linked in the FOIL response' + YR, 'Bike rack - ' + a['name']))
    P('marshfieldwi', 'hub', 44.668211, -90.180711, rep('Bike Marshfield WI trail map, linked in the records reply' + YR, 'Bike hub and repair station, Marshfield'))
    P('easthamptonma', 'stand', 42.266425, -72.67117, rep('Easthampton MA area trail map (georeferenced PDF), linked in the records reply' + YR, 'Bike repair stand, Manhan Rail Trail'))
    P('downsil', 'mcmanus', 40.3955213, -88.8722791, rack('Village of Downs IL records reply (coordinates given by email)' + YR, 'Bike rack - McManus Park'))
    q = list(pts); keep, d = near60(q); print('points', len(q), 'new', len(keep), 'near an existing one', len(d), collections.Counter(h[3].get('source') for _, h in d).most_common(8))
    if 'ADD' in Y: print('added, dup', add_pts.add(keep, 5))
def near60(q, m=25):
    import math, os; RR = json.load(open('/home/claude/mob2/data/user_official.json')); g = {}
    for r in RR: g.setdefault((round(r[1], 3), round(r[2], 3)), []).append(r)
    k, d = [], []
    for p in q:
        h = next((r for i in (-1, 0, 1) for j in (-1, 0, 1) for r in g.get((round(round(p[1], 3) + i * .001, 3), round(round(p[2], 3) + j * .001, 3)), []) if r[3].get('amenity') == p[3].get('amenity') and math.hypot((r[1] - p[1]) * 111000, (r[2] - p[2]) * 84000) < m), None)
        (d.append((p, h)) if h else k.append(p))
    return k, d
if __name__ == '__main__': points(); lines()
