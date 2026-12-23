"""22 Dec 2026 (night): official regional layers for cities whose reply had only a picture or a PDF map (Fremont, Alameda, Murrieta, Montebello, Cheyenne, Fairbanks, Butte, Spearfish)."""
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
 ('scag_bikeways', 'SCAG Bike Routes, Southern California, existing facilities', '396b2d9a30f2', lambda r: ne(r, V(r, 'NAME') or V(r, 'ON_') or V(r, 'CITY') + ' bikeway', CL.get(V(r, 'CLASS_E')[:1], ''), V(r, 'CLASS_E')[:1] in CL)),
 ('mtc_bay_area', 'MTC Regional Bike Facilities, San Francisco Bay Area', '3d49f5bdddd5', lambda r: ne(r, 'Bay Area bikeway', CL.get(V(r, 'class')[:1], ''), V(r, 'class')[:1] in CL)),
 ('cheyenne_wy', 'Cheyenne-Laramie County GIS Greater Cheyenne Greenway', 'da29f4a6f6a6', lambda r: f('Greater Cheyenne Greenway - ' + T(V(r, 'STR_NAME')), SUP)),
 ('fairbanks_ak', 'FAST Planning Fairbanks AK bikeways 2020', '05a9cac9f595', lambda r: ne(r, V(r, 'Segment_Na') or V(r, 'Bikeway') or 'Fairbanks bikeway', std(V(r, 'Type')), V(r, 'Type') and V(r, 'Type') != 'Sidewalk Connector')),
 ('butte_mt', 'Butte-Silver Bow MT trails (paved, existing)', '6912a93bf28e', lambda r: ne(r, V(r, 'Name') or 'Butte trail', SUP, V(r, 'SURFACE') == 'Paved' and V(r, 'RECLASS') == 'Existing')),
 ('spearfish_sd', 'City of Spearfish SD trail system', 'd3c33bcf9766', lambda r: ne(r, V(r, 'name') if V(r, 'name') not in ('', 'Street crossing') else 'Spearfish ' + V(r, 'trail_syst'), SUP if V(r, 'surface_ty') == 'Paved' else 'Mountain bike trail', V(r, 'trail_use') == 'Multi-use' and 'OSM' not in V(r, 'data_sourc'))),
]
if 'ATT' in X:
    for k, s, h, fn in R:
        d = json.load(open(A + h + '.json')); n = collections.Counter(); e = 0
        for x in d['f']:
            v = fn(x['attributes'])
            if v: n[v[1]] += 1; e += not v[0]
        print(k, len(d['f']), sum(n.values()), 'fara nume', e, dict(n.most_common(8)), ([a for a in d['f'][0]['attributes']][:14] if e > sum(n.values()) * .4 else ''))
    sys.exit()
DEF = {'drcog_bike_co': 'Denver region bikeway', 'central_ohio_morpc': 'Central Ohio bikeway', 'palm_beach_tpa_fl': 'Palm Beach County bikeway', 'napa_county_ca': 'Napa County bikeway', 'redmond_wa_trails': 'Redmond bikeway', 'minneapolis_mn_2026': 'Minneapolis bikeway', 'san_luis_obispo_co_ca': 'San Luis Obispo County bikeway', 'kane_kendall_il': 'Kane-Kendall bikeway', 'orange_county_ca_parks': 'OC Parks trail', 'metc_mn': 'Twin Cities bikeway'}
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
    o = OUT.setdefault(k, [None, []]); o[0] = o[0] or s + ' (official map layer for places that sent only pictures), Dec 2026'
    d = json.load(open(A + h + '.json')); a = b = 0; buf = []
    for x in d['f']:
        v = fn(x['attributes']); 
        if not v: continue
        for p in (x.get('geometry') or {}).get('paths') or []:
            c = [(q[0], q[1]) for q in p if isinstance(q[0], (int, float))]
            if len(c) < 2: continue
            q = [z for w in c for z in (w[1], w[0])]; L = km(q); a += L
            if L < .015: continue
            sm = sam(q); hh = cover(sm); fr = hh.mean()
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
    tot += b; print(k, 'in layer', round(a, 1), 'new', round(b, 1), flush=True)
print('TOTAL new km', round(tot))
if 'LINES' in X:
    for k, (s, L) in OUT.items():
        if L: dump(k + '.json', k.replace('_', ''), L, s)
