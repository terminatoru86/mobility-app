"""23 Dec 2026: official public layers for the places whose pages could not be opened automatically. Existing + bikes allowed only."""
import sys, json, re, collections, warnings; warnings.filterwarnings('ignore')
X = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
from replies_dec22 import dump, rack, add_pts
from replies_dec21 import P, pts, bad
from replies_dec16 import rep
from shapely.geometry import LineString
sys.path.insert(0, '/tmp/crawl'); from cov import *
A = '/tmp/crawl/agd/'
def V(r, k):
    v = r.get(k); v = '' if v is None else re.sub(r'\s+', ' ', str(v)).strip(); return '' if v in ('None', 'nan', '<Null>', 'Null', 'N/A', 'Unnamed', 'Unknown', 'x', '0') else v
T = lambda x: x.title().replace("'S", "'s") if x.isupper() else x
M = lambda rx, s: re.search(rx, s or '', re.I)
SUP, BL, SL = 'Shared-use path', 'Bike lane', 'Shared lane'
def std(t):
    for rx, n in (('buffer', 'Buffered bike lane'), ('protect|separat|cycle track|class iv|curb-level', 'Separated bikeway'), ('sharrow|shared lane|shared road', SL), ('boulevard|neighborhood greenway', 'Bicycle boulevard'), ('shoulder', 'Paved shoulder'), ('mountain|singletrack|single track', 'Mountain bike trail'), ('sidepath', 'Sidepath'), ('shared.?use|multi|path|trail|greenway|class i$|class i\\)', SUP), ('lane|class ii$|class ii\\)', BL), ('route|class iii', 'Bike route')):
        if M(rx, t): return n
    return t or 'Bikeway'
CL = {'1': SUP, '2': BL, '3': 'Bike route', '4': 'Separated bikeway'}
f = lambda n, t: (T(n) or None, t)
def ne(r, n, t, ok): return f(n, t) if ok else None
R = [
 ('myrtle_beach_sc', 'City of Myrtle Beach SC bike and multipurpose paths', 'd23_myrtle', lambda r: ne(r, V(r, 'NAME') or 'Myrtle Beach path', BL if M('LANE', V(r, 'TYPE')) else SL if M('SHARED', V(r, 'TYPE')) else 'Unpaved trail' if V(r, 'TYPE') == 'DIRT' else SUP, not M('PROPOSED', V(r, 'TYPE')))),
 ('merced_county_ca', 'Merced County Association of Governments county bikeways (existing)', 'd23_merced', lambda r: ne(r, 'Merced County bikeway', CL.get(V(r, 'BIKECLSS')[:1], 'Bikeway'), V(r, 'STATUS') == 'EXISTING')),
 ('lane_county_or', 'Lane Council of Governments, Lane County OR bike facilities (Eugene, Springfield, Coburg)', 'd23_lane', lambda r: ne(r, V(r, 'name'), std(V(r, 'ftypedes')) if not M('Access Way', V(r, 'ftypedes')) else SUP, V(r, 'status') == 'Built' and M('Lane|Route|Greenway|Shoulder|Access Way|Shared', V(r, 'ftypedes')))),
 ('round_rock_tx', 'City of Round Rock TX open trails', 'd23_rr', lambda r: ne(r, V(r, 'TRAIL_SEGMENT_NAME') or V(r, 'SHARED_NAME') or V(r, 'PARK_NAME') or 'Round Rock trail', SUP, V(r, 'STATUS') == 'OPEN' and V(r, 'TRAIL_SYSTEM_TYPE') in ('PRIMARY', 'SECONDARY', 'PARKWAY') and M('CONCRETE|ASPHALT|CRUSHED', V(r, 'TRAIL_SURFACE')) and not M('private|HOA', V(r, 'OWNER_TYPE') + V(r, 'OWNER')))),
 ('pocatello_id', 'Portneuf Greenway trails, Pocatello ID (existing)', 'd23_port', lambda r: ne(r, V(r, 'TRAIL_NAME') or 'Portneuf Greenway', SUP if V(r, 'TYPE') == '1' else 'Unpaved trail', V(r, 'STATUS') == '1')),
 ('bannock_county_id', 'Bannock County ID trails open to bicycles', 'd23_ban', lambda r: ne(r, V(r, 'Name') or 'Bannock County trail', 'Mountain bike trail', V(r, 'Status') == '1' and V(r, 'Rules') == 'MntBike' and V(r, 'Jurisdiction') != '5')),
 ('miami_dade_fl', 'Miami-Dade County MPO existing bike lanes', 'd23_mdl', lambda r: f(V(r, 'NAME'), BL)),
 ('miami_dade_fl', None, 'd23_mdp', lambda r: f(V(r, 'NAME') or V(r, 'NAME2'), SUP)),
 ('miami_dade_fl', None, 'd23_mds', lambda r: f(V(r, 'NAME'), 'Paved shoulder')),
 ('prince_georges_md', "Prince George's County MD existing bicycle facilities", 'd23_pg', lambda r: ne(r, V(r, 'FACILITY_NAME'), std(V(r, 'FACILITY_TYPE')) if not M('Hard|Side', V(r, 'FACILITY_TYPE')) else SUP, V(r, 'FACILITY_STATUS') == 'Existing' and M('Shared|Side|Hard|Lane', V(r, 'FACILITY_TYPE')))),
 ('lake_county_il', 'Lake County IL bike paths', 'd23_lakeco', lambda r: f(V(r, 'NAME') or 'Lake County bike path', 'Bike path')),
 ('maricopa_pinal_az', 'Maricopa Association of Governments bikeways (existing)', 'd23_mag', lambda r: ne(r, V(r, 'NAME') or V(r, 'ALTNAME'), {'Multi-Use Path - Paved': SUP, 'Multi-Use Path - Unpaved': 'Unpaved multi-use path', 'Multi-Use Path - Unspecified Surface': 'Multi-use path', 'Bike Boulevard': 'Bicycle boulevard'}.get(V(r, 'TYPE'), V(r, 'TYPE')), V(r, 'STATUS') == 'Existing' and V(r, 'TYPE') != 'Recreational Trail')),
 ('mapc_trailmap_ma', 'MAPC Trailmap, eastern Massachusetts (linked by the Town of Milton)', 'd23_mapc0', lambda r: f(V(r, 'local_name') or V(r, 'reg_name'), 'Separated bikeway')),
 ('mapc_trailmap_ma', None, 'd23_mapc2', lambda r: f(V(r, 'local_name') or V(r, 'reg_name'), BL)),
 ('mapc_trailmap_ma', None, 'd23_mapc8', lambda r: f(V(r, 'reg_name') or V(r, 'local_name'), SUP)),
 ('mapc_trailmap_ma', None, 'd23_mapc11', lambda r: f(V(r, 'reg_name') or V(r, 'local_name'), 'Unpaved shared-use path')),
 ('utah_ugrc', 'Utah Geospatial Resource Center trails and pathways (bikes allowed)', 'd23_utah', lambda r: ne(r, V(r, 'PrimaryName') or V(r, 'SystemName') or V(r, 'RecreationArea') or '', SUP if V(r, 'CartoCode')[:1] == '3' else 'Mountain bike trail' if V(r, 'CartoCode')[:1] == '5' else 'Trail open to bicycles', V(r, 'MotorizedAllowed') != 'Yes' and not (V(r, 'CartoCode')[:1] == '3' and V(r, 'Class') == 'Sidewalk'))),
]
if 'ATT' in X:
    for k, s, h, fn in R:
        d = json.load(open(A + h + '.json')); n = collections.Counter(); e = 0
        for x in d['f']:
            v = fn(x['attributes'])
            if v: n[v[1]] += 1; e += not v[0]
        print(k, len(d['f']), sum(n.values()), 'fara nume', e, dict(n.most_common(8)), ([a for a in d['f'][0]['attributes']][:14] if e > sum(n.values()) * .4 else ''))
    sys.exit()
DEF = {'lane_county_or': 'Lane County bikeway', 'miami_dade_fl': 'Miami-Dade bikeway', 'mapc_trailmap_ma': 'Eastern Massachusetts bikeway', 'maricopa_pinal_az': 'Maricopa region bikeway', 'utah_ugrc': 'Utah trail', 'prince_georges_md': "Prince George's bikeway"}
R = [(k + '_gis', *z) for k, *z in R]; DEF = {k + '_gis': v for k, v in DEF.items()}
own = {k for k, *_ in R}; I = build(own); NEW = []
def inew(k):
    r = np.zeros(len(k), bool)
    for a in NEW: p = np.searchsorted(a, k); p[p == len(a)] = 0; r |= a[p] == k
    return r
def cover(a):
    h = np.zeros(len(a), bool)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            k = KEY(a[:, 0] + i * S, a[:, 1] + j * S); p = np.searchsorted(I, k); p[p == len(I)] = 0; h |= I[p] == k
            if NEW: h |= inew(k)
    return h
OUT = collections.OrderedDict(); buf = []; tot = 0
for k, s, h, fn in R:
    o = OUT.setdefault(k, [None, []]); o[0] = o[0] or s + ', public GIS layer, Dec 2026'
    d = json.load(open(A + h + '.json')); a = b = 0; buf = []; own2 = {}; rep2 = 0
    for x in d['f']:
        v = fn(x['attributes']); 
        if not v: continue
        for p in (x.get('geometry') or {}).get('paths') or []:
            c = [(q[0], q[1]) for q in p if isinstance(q[0], (int, float))]
            if len(c) < 2: continue
            q = [z for w in c for z in (w[1], w[0])]; L = km(q); a += L
            if L < .015: continue
            sm = sam(q); se = own2.setdefault(v[1], set()); ks = KEY(*sm.T)
            if L > .1:
                g = [any(int(z) in se for z in [KEY(sm[t, 0] + i * S, sm[t, 1] + j * S) for i in (-1, 0, 1) for j in (-1, 0, 1)]) for t in range(0, len(sm), 2)]
                if sum(g) >= .85 * len(g): rep2 += L; continue
            se.update(map(int, ks)); hh = cover(sm); fr = hh.mean()
            if fr >= .7: continue
            if fr > .2 and L > .6:   # keep only the parts the app does not have
                runs = []; i = 0
                while i < len(sm):
                    if hh[i]: i += 1; continue
                    j = i
                    while j < len(sm) and (not hh[j] or (j + 3 < len(sm) and not hh[j:j + 4].all())): j += 1
                    if j - i > 10: runs.append(sm[max(0, i - 1):j + 1])
                    i = j
                ps = [list(map(tuple, r[:, ::-1])) for r in runs]
            else: ps = [c]
            for c2 in ps:
                l = LineString(c2).simplify(.00002); q2 = [z for w in l.coords for z in (w[1], w[0])]; b += km(q2)
                o[1].append((v[0] or DEF.get(k) or v[1], v[1], l)); buf.append(KEY(*sam(q2).T))
    if buf: NEW.append(np.unique(np.concatenate(buf)))
    if len(NEW) > 6: NEW = [np.unique(np.concatenate(NEW))]
    tot += b; print(k, 'in layer', round(a, 1), 'new', round(b, 1), 'repeated', round(rep2, 1), flush=True)
print('TOTAL new km', round(tot))
if 'LINES' in X:
    for k, (s, L) in OUT.items():
        if L: dump(k + '.json', k.replace('_', ''), L, s)
pts.clear()
for i, x in enumerate(json.load(open(A + 'd23_laner.json'))['f']):
    a, g = x['attributes'], x.get('geometry')
    if not g or a['rack_type'] == 'Coat_hanger': continue
    n = a.get('how_many_o') or 0; t = {'Staple': 'U rack', 'Wave': 'Wave rack', 'Post': 'Post-and-ring rack', 'Spiral': 'Spiral rack', 'Schoolyard': 'Grid rack', 'Wheel': 'Wheel-bender rack'}.get(re.split('_', a['rack_type'])[0], 'Bike rack')
    P('lanecountyor', 'r%d' % a['OBJECTID'], g['y'], g['x'], rack('Lane Council of Governments bike rack survey, Lane County OR, public GIS layer, Dec 2026', t + (f' ({int(n)} spaces)' if n and 0 < n < 400 else '')))
for x in json.load(open(A + 'd23_ucm.json'))['f']:
    if x.get('geometry'): P('mercedca', 'uc%d' % x['attributes']['OBJECTID'], x['geometry']['y'], x['geometry']['x'], rack('UC Merced bike parking map, public GIS layer, Dec 2026', 'Bike parking'))
for x in json.load(open(A + 'd23_umdr.json'))['f']:
    P('collegeparkmd', 'fx%d' % x['attributes']['OBJECTID'], x['geometry']['y'], x['geometry']['x'], rep('University of Maryland bike repair stations, public GIS layer, Dec 2026', 'Bike repair station'))
print('points', len(pts), bad[:3], pts[1])
if 'ADD' in X: print('added, dup', add_pts.add(pts, 8))
