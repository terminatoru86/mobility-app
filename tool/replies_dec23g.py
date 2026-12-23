"""23 Dec 2026: official public layers for places that sent nothing usable: Yuma AZ, Pennsylvania (DCNR), Vermont, New Hampshire,
Michigan DNR, SEMCOG, BLM Oregon/Washington, Durham NC, Wood County WI, Hanover NH bike lanes, Kasson MN (city comprehensive plan). Existing + bikes allowed only.
North Carolina (NCDOT PBIN) is held back: many "existing" lines also sit in its proposed layer."""
import sys, json, re, collections, warnings; warnings.filterwarnings('ignore')
X = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
from replies_dec22 import dump, rack, add_pts
from replies_dec21 import P, pts, bad
from replies_dec16 import rep
from shapely.geometry import LineString
sys.path.insert(0, '/tmp/crawl'); from cov import *
D = '/tmp/crawl/d23b/'; J = lambda f: json.load(open(D + f + '.json'))['features']
def V(r, k):
    v = r.get(k); v = '' if v is None else re.sub(r'\s+', ' ', str(v)).strip(); return '' if v.lower() in ('none', 'nan', '<null>', 'null', 'n/a', '<unnamed>', 'unnamed', 'unnamed trail', 'unknown', 'no name') else v
T = lambda x: re.sub(r'\b(Ne|Nw|Se|Sw|Us|Sr)\b', lambda m: m[1].upper(), re.sub(r'(\d)(St|Nd|Rd|Th)\b', lambda m: m[1] + m[2].lower(), re.sub(r'\bTrl\b', 'Trail', x.title().replace("'S", "'s")))) if x.isupper() else x
M = lambda rx, s: re.search(rx, s or '', re.I)
NOT = r'snowshoe|snowmobile|\bski\b|cross.?country|portage|sidewalk|driving directions|public roads|winter only|\bhik(e|ing)( only)?( trail)?$|scenic hiking|foot ?path|wilderness|future |^unknown|private|campsite'
SUP, BL, MTB = 'Shared-use path', 'Bike lane', 'Mountain bike trail'
# --- Yuma: street names from the nearest Census street that runs the same way
class Near:
    def __init__(s, key):
        s.g = collections.defaultdict(set); s.n = {}
        for i, (_, nm, Q) in enumerate(json.load(open('/tmp/crawl/mob_tiger_local.json'))[key]):
            if not nm: continue
            for p in Q or []:
                for a, b in sam([z for x, y in p for z in (y, x)]): s.g[(int(a / .0003), int(b / .0003))].add(nm)
    def __call__(s, c):
        q = sam([z for x, y in c for z in (y, x)]); n = collections.Counter()
        for a, b in q:
            i, j = int(a / .0003), int(b / .0003); n.update({m for d in (-1, 0, 1) for e in (-1, 0, 1) for m in s.g.get((i + d, j + e), ())})
        return n.most_common(1)[0][0] if n and n.most_common(1)[0][1] > .6 * len(q) else ''
ny = Near('yuma')
def yuma(r, c):
    if V(r, 'STATUS') not in ('EXISTING', '') or str(r['RuleID']) not in ('3', '5', '12', '18'): return
    t = {'3': BL, '5': SUP}.get(str(r['RuleID']), 'Bike route'); s = ny(c)
    return (s if t != SUP and s else {BL: 'Yuma bike lane', SUP: 'Yuma shared-use path'}.get(t, 'Yuma bike route'), t)
# --- Pennsylvania
use = collections.defaultdict(set)
for x in J('pa/TABLE_ua'): use[x['properties']['trail_key']].add(x['properties']['trail_use_key'])
NOBIKE = {x['properties']['TRAILID'] for x in J('pa/acc') if x['properties']['BIKING'] == 2}   # the access-point table says no bikes
AG = r'(State Parks?|State Forest|National Forest|Preserve|Gamelands?|Recreation Area).*Trails|Cross Country|XC Ski|BicyclePA|^Horse-Shoe|^Erie to Pittsburgh|East Coast Greenway|Water Trail|Equestrian|Wildflower|^Tucquan|Environmental Education|^Clarion Highlands'
def epat(r, c):
    u = use.get(r['TRAILID'], set())
    if 2 in u and r['TRAILID'] not in NOBIKE and not u & {6, 8, 9} and r['STATUS'] == 1 and not M(AG, V(r, 'NAME01')) and V(r, 'NAME01'): return (V(r, 'NAME01'), 'Rail trail' if r['RAILINE'] == 1 or M(r'\brail', V(r, 'NAME01')) else 'Multi-use trail')
OKB = ('Permitted', 'Promoted')
def pasp(r, c):
    if not (r['Bicycle'] in OKB or r['MtnBike'] in OKB) or any(r[k] in OKB for k in ('OffRoadMotorcycle', 'ATVClassI', 'ATVClassII', 'Automobile')): return
    n = V(r, 'Name'); p = V(r, 'Park_ForestName'); s = V(r, 'Surface'); return n and (T(n) + (f' ({p})' if p and p.split()[0].lower() not in n.lower() else ''), 'Paved trail' if M('asphalt|concrete', s) else MTB if r['MtnBike'] == 'Promoted' else 'Trail open to bicycles')
def vt(r, c):
    v = vt0(r, c)
    if not v or M('Killington|Burke Mountain|Bike Burke|Stratton|Bolton|Hubbard - Winter|use sidewalks|Tower Circle|Raccoon Hike|^Winter |Long Trail', v[0]): return
    n = re.sub(r'\s*\((?:[^()]*\.shp[^()]*|Untitled Track|New Track[^()]*|\d+)\)', '', v[0]).strip(); t = v[1]
    if M('Lamoille Valley', n) and not -73.155 < c[0][0] < -72.016: return   # the real rail trail is Swanton - St. Johnsbury
    if M('Cross Vermont', n + V(r, 'LngDstName')) and t == MTB: t = 'Multi-use trail'
    return n and (n + (' - trail pass required' if M('Kingdom Trails', n) else ''), t)
def vt0(r, c):
    n, s, l = V(r, 'TrailName'), V(r, 'SystemName'), V(r, 'LngDstName'); a = n + ' ' + s + ' ' + l
    if r['INT_ORGTYP'] == 'PVT' or r['ATV'] or M('Resort|Lodge|Outdoors? (Family )?Center|Sleepy Hollow|VTXL Bikepack|Catamount', n + ' ' + s) or l == 'Catamount Trail' or not (n or s): return
    if r['SNOMBL'] and not M('Rail Trail|Cross Vermont|Lamoille', a): return
    return ((n + (f' ({s})' if s and s.lower() not in n.lower() else '')) if n else s, 'Rail trail' if M('rail trail', a) else 'Paved path' if V(r, 'TrailSurface') == 'ASPHALT' else MTB if r['MTB'] else 'Trail open to bicycles')
def mi(r, c):
    if r['OpenClosedStatusNonmotor'] != 'Open' or r['TrailUseCategory'] != 'Nonmotorized': return
    n = V(r, 'BikingName') or V(r, 'TrailNamePrimary'); al = ' '.join(V(r, k) for k in ('BikingName', 'TrailNamePrimary', 'FacilityName', 'SiteName', 'PublicComments', 'TrailNetwork', 'RailGradeName'))
    if M('North Country Trail|Craig Lake|Piers Gorge', al) or M('Wilderness', al) and M('Red Pine|Hemlock|Pondside', al) or M('Proposed', al): return
    road = M('Road', V(r, 'TrailOnRoad')); s = V(r, 'SurfaceType')
    return (n, 'On-road bike route' if road else 'Paved trail' if M('asphalt|concrete', s) else 'Unpaved multi-use trail' if r['Biking'] == 'Biking All Bikes' or M('limestone|gravel|grass', s) or M('Polly Ann|Iron Belle|Rail', n) else MTB)
def sem(r, c):
    tt, pa, on = V(r, 'trail_type'), V(r, 'path'), V(r, 'onroad'); n = V(r, 'trail_name') or T(V(r, 'name'))
    if M('^(8|10) ft', tt): t = 'Unpaved shared-use path' if M('fines', tt) else SUP
    elif M('^(8|10) ft', pa) and not M('>50|50%', V(r, 'l_row_gaps') + V(r, 'r_row_gaps')): t = SUP
    elif M('lane|shoulder|marking', on):
        if on == 'Shared Lane Marking' and 'Shared Lane Marking' not in (V(r, 'l_road'), V(r, 'r_road')): return
        t = {'Shared Lane Marking': 'Shared lane', 'Protected Bike Lane': 'Separated bikeway', 'Rural Wide Paved Shoulder': 'Paved shoulder', 'Urban Paved Shoulder': 'Paved shoulder', 'Two Way Protected Bike Lane': 'Separated bikeway', 'Two-way Bike Lane': 'Separated bikeway'}.get(on, on.capitalize())
        if t == 'Paved shoulder' and (r['posted_spe'] or 0) >= 55: t = 'Paved shoulder on a fast road (55 mph)'
    else: return
    return (n or {SUP: 'Southeast Michigan shared-use path'}.get(t, 'Southeast Michigan bikeway'), t)
def blm(r, c):
    if M('Mountain Bike', r['TRAILUSE']) and r['OWNERSHIP'] in ('Bureau of Land Management', 'Other Agency') and V(r, 'OHVDSGTN') != 'Closed Route' and not M('Closed$', V(r, 'TRLCLOSURESTAT')) and V(r, 'TRAILNAME') and not M('campsite|camp ', V(r, 'TRAILNAME')): 
        n = T(V(r, 'TRAILNAME')); f = V(r, 'SURFACE') + V(r, 'SURFACETYPE')
        if n.lower() != 'trail' and not M('User-Created', n): return (n, 'Paved trail' if M('asphalt|concrete|paved|bitum', f) and not M('unpaved', f) else 'Gravel trail' if M('gravel|aggregate|crushed', f) else MTB)
def dur(r, c):
    if r['TRAILTYPE'] in ('Multi Use Path', 'Native') and V(r, 'NAME'): return (T(V(r, 'NAME')), MTB if r['TRAILTYPE'] == 'Native' else SUP)
def wood(r, c):
    n = V(r, 'Name')
    if n and not M('ATV|Recreation Area|Wildlife Area|Yellowstone|Preserve|Powers Bluff|Roads and Trails|UW Arbor', n): return (n, BL if M('Bike Lane', n) else 'Multi-use trail')
def nh(r, c):
    n = V(r, 'trailname') or V(r, 'trailsystem')
    if V(r, 'ohrv').upper() == 'Y' or V(r, 'ohrv_corridor').upper() == 'Y' or not n or n.isdigit(): return
    if M('winter', V(r, 'seasonal')) or M(r'\b(street|st|road|rd|ave|avenue|lane|ln|drive|dr|highway|hwy)$|\bxc\b', n): return
    return (T(n) + (' (open to bikes Jun 1 - Nov 1)' if M('Green Woodlands', V(r, 'trailsystem') + n) else ''), 'Rail trail' if M(r'\brail\b', n) else 'Trail open to bicycles')
def oki(r, c):
    t = {'Shared Use Path': SUP, 'Bike Lane': BL, 'Shared Road': 'Shared road bike route'}.get(V(r, 'category')); return V(r, 'status') == 'Existing' and t and V(r, 'name') and not M('^Licking River Greenway|^Langdon Farm|^Road$', V(r, 'name')) and (V(r, 'name').replace('Haror', 'Harbor'), t)
def mv(r, c): return V(r, 'STATUS') == 'EXISTING' and V(r, 'NAME') and (T(V(r, 'NAME')), {'PATH': SUP, 'LANE': BL, 'ROUTE': 'Bike route'}.get(V(r, 'FACILITYTYPE'), 'Bike route'))
def alb(r, c): return V(r, 'bikelane') == 'bike lane' and not V(r, 'roadstatus') and V(r, 'roadname') and (T(V(r, 'roadname')), 'Bike lane or paved shoulder' + (' on a highway' if M('US |U\\.S|State Road|\\bSR\\b|Highway|Hwy', V(r, 'roadname')) else ''))
def alm(r, c): return V(r, 'infrabike') == 'multi-use path' and (T(V(r, 'MUPName')) or 'Alachua County multi-use path', SUP)
def ri(r, c):
    t = V(r, 'TYPE'); n = (V(r, 'PROJ_NAME') if V(r, 'PROJ_NAME').upper() != 'STRIPPED' else '') or V(r, 'ROAD_NAME') or 'Rhode Island bike route'
    if V(r, 'STATUS') == 'COMPLETED' and not M('PROPOSED|DROPPED', t) and n: return (T(n), 'Statewide bike route' if M('STATEWIDE', t) else 'Local bike route' if M('ROUTE', t) else BL if M('LANE', t) else SUP if M('PATH', t) else 'Bikeway')
def ken(r, c): return M('LANE|SHARROW|PATH', V(r, 'FACILITY')) and V(r, 'FULLNAME') and (T(V(r, 'FULLNAME')), 'Buffered bike lane' if M('WITH BUFFER', V(r, 'FACILITY')) else 'Shared lane' if M('SHARROW', V(r, 'FACILITY')) else SUP if M('PATH', V(r, 'FACILITY')) else BL)
def il(r, c):
    if M('PRIVATE|PROPOSED', str(r.get('OWNER')) + str(r.get('MAINTAINEDBY')) + str(r.get('NAME'))) or M('under construction|not a bike path|narrow sidewalk|bikes use sidewalk', r.get('COMMENT') or ''): return
    b = V(r, 'BRID'); m = re.match(r'BFIS_0*(\d+)$', b); m = int(m[1]) if m else 0; ROAD = 'Bike route (mostly on road)'
    if 3347 <= m <= 3375 or m == 16673: return ('Mississippi River Trail', ROAD)
    v = il0(r, c)
    if v and (M('^(Route 66 Trail|Grand Illinois Trail|ADT)', v[0]) and v[1] == BL or M('Bicycle Route|Bike Route 76|Trail of Tears|Mississippi River Trail', v[0]) and v[1] == 'Shared lane'): return (v[0], ROAD)
    if v and M('LiDAR|Sharrow$|^Village (Primary|Alternate)|^on road$|^\\(\\?', v[0]): return (T(V(r, 'STREET')) or 'Illinois ' + v[1].lower(), v[1])
    return v
def il0(r, c):
    t = {'SUP': SUP, 'BL': BL, 'BBL': 'Buffered bike lane', 'SBL': 'Separated bikeway', 'CFBL': 'Contraflow bike lane', 'SHMK': 'Shared lane', 'PS': 'Paved shoulder', 'OFFRD': 'Unpaved trail'}.get(r['FACTYPE']); n = V(r, 'NAME') or V(r, 'STREET') or V(r, 'SYSTEMNAME'); ci = V(r, 'CITY')
    if t and not n and ci and not ci.isdigit(): n = f'{T(ci)} {t.lower()}'
    return t and n and (T(n), t)
WX = {z.lower() for z in 'Pompey Peak|Paradise|Noble Knob|Tillicum|Terminator|Starway|Wicky Creek|Lennox Creek Trail|Little Huckleberry|Grouse Vista Trail|Grouse Vista|Eds|Silver Star|Center Road Trail|Buck Creek|White Salmon River|Colquhoun Peak Trail|Evans Ck-Jeep 311A|Twisp River|Kachess Ridge|Cedar Creek|North Fork Twentymile|South Twentymile|County Line|South Tommy|Standup|Dirty Face Mountain|Grass Camp|Lookout Ridge|Crater Creek|Iron Peak|Foggy Dew|Goat Peak Lookout|Minnow Creek|Knox Creek|Lookout Mountain|Long John|Nason Ridge Lookout Spur|Cady Mountain Trail|Cady Viewpoint Trail|Briggs Lake Trail|English Camp Connector|American Camp Connector|141 Walking Path|Trail|State Trail|Loop Trail|Bureau Of Land Management Trail'.split('|')}
def wa(r, c):
    if (V(r, 'trail_name') or V(r, 'trail_system_name')).lower() in WX or M('undeveloped|mainline|still being constructed|no shoulder|sidewalk|city street|closed to bi', V(r, 'comments')) or M('Wilderness', V(r, 'special_management_area')) or M('^Private', V(r, 'trail_system_name')): return
    if M('National Forest|Wenatchee', V(r, 'trail_system_name') + V(r, 'comments') + V(r, 'management_agency')) and V(r, 'motorcycle') == '' and str(r.get('motorcycle')) == 'Unknown' and not M('Freund', V(r, 'trail_name')): return
    v = wa0(r, c)
    if v and v[0].lower() == 'county trail': k = V(r, 'county'); return k and (T(k).replace(' County', '') + ' County trail', v[1])
    if v and M('^(Whitehorse|Centennial|Interurban)', v[0]) and v[1] == 'Trail open to bicycles': return (v[0], SUP)
    return v
def wa0(r, c):
    n = V(r, 'trail_name') or V(r, 'trail_system_name')
    if any(V(r, k) == 'Yes' for k in ('motorcycle', 'atv', 'fourwd', 'snowmobile')) or V(r, 'trail_status') != 'Existing' or M('On Road|Snow|Social|Water|Sidewalk', V(r, 'trail_type')) or M('4WD|ATV|Motorcycle|Snowmobile|watercraft', V(r, 'primary_use')) or not n or n.isdigit(): return
    f = V(r, 'trail_surface'); return (T(n), 'Paved trail' if M('asphalt|concrete|hard', f) else 'Gravel trail' if M('gravel|crushed|aggregate', f) else MTB if M('bik', V(r, 'primary_use')) else 'Trail open to bicycles')
def han(r, c): 
    i, s = r['unique_id'], T(V(r, 'street')); return (s, SUP if s.startswith('Mount Support') or i == 24297 else 'Contraflow bike lane' if i == 31350 else BL)
R = [
 ('yuma_az_gis', 'City of Yuma AZ Bikeways Plan (existing bikeways only), official GIS', 'yuma/bk', yuma),
 ('hanover_nh_lanes', 'Hanover NH bike lanes and shared-use paths, Bike Walk Committee map on NHDOT road lines', 'han/dot', han),
 ('durham_nc_trails', 'City of Durham NC existing trails', 'st/dur', dur),
 ('wood_county_wi_gis', 'North Central Wisconsin RPC, Wood County bike and pedestrian trails', 'st/wood', wood),
 ('pennsylvania_trails_gis', 'Pennsylvania DCNR, Explore PA Trails (trails open to bicycles)', 'pa/all', epat),
 ('pennsylvania_state_parks_gis', 'Pennsylvania DCNR state park trails (bicycles permitted)', 'pa/sp', pasp),
 ('semcog_mi_gis', 'SEMCOG existing bikeway network, Southeast Michigan', 'st/sem', sem),
 ('michigan_dnr_gis', 'Michigan DNR designated biking trails (nonmotorized, open)', 'st/mi', mi),
 ('vermont_trails_gis', 'Vermont Agency of Natural Resources public trails (biking)', 'st/vt', vt),
 ('new_hampshire_trails_gis', 'NH GRANIT recreational trails (mountain biking allowed)', 'st/nh', nh),
 ('oki_cincinnati_gis', 'OKI Regional Council of Governments (Cincinnati area) bike trails, existing', 's2/oki', oki),
 ('oki_cincinnati_mtb_gis', 'OKI Regional Council of Governments mountain bike trails', 's2/okim', lambda r, c: V(r, 'name') and (V(r, 'name') + ' mountain bike trails', MTB)),
 ('miami_valley_oh_gis', 'Miami Valley Regional Planning Commission OH regional bikeways, existing', 's2/mv', mv),
 ('alachua_county_fl_gis', 'Alachua County FL bike lanes and multi-use paths, existing', 's2/alb', alb),
 ('alachua_county_fl_paths_gis', 'Alachua County FL multi-use paths, existing', 's2/alm', alm),
 ('rhode_island_ridot_gis', 'RIDOT bike paths, lanes and routes (completed), RIGIS', 's2/ri', ri),
 ('katy_trail_mo_gis', 'Missouri DNR Katy Trail State Park and Rock Island Spur, MSDIS', 's2/katy', lambda r, c: (V(r, 'NAME'), 'Rail trail')),
 ('kenmore_wa_gis', 'City of Kenmore WA bike facilities', 's2/ken', ken),
 ('illinois_idot_gis', 'Illinois DOT Bicycle Facility Inventory System (existing)', 's2/il', il),
 ('washington_rco_gis', 'Washington State RCO Trails Database (bicycles allowed, nonmotorized)', 's2/wa', wa),
 ('blm_oregon_mtb_gis', 'BLM Oregon/Washington mountain bike trails', 'st/blm', blm),
]
own = {k for k, *_ in R}; I = build(own | {'kasson_mn'}); NEW = []
def cover(a, r=1):
    h = np.zeros(len(a), bool)
    for i in range(-r, r + 1):
        for j in range(-r, r + 1):
            k = KEY(a[:, 0] + i * S, a[:, 1] + j * S)
            for A in [I] + NEW: p = np.searchsorted(A, k); p[p == len(A)] = 0; h |= A[p] == k
    return h
def runs(sm, hh, c, L):
    if not (hh.mean() > .1 and L > .4): return [c]
    o = []; i = 0
    while i < len(sm):
        if hh[i]: i += 1; continue
        j = i
        while j < len(sm) and (not hh[j] or (j + 5 < len(sm) and not hh[j:j + 6].all())): j += 1
        if j - i > 12: o.append([tuple(z) for z in sm[max(0, i - 1):j + 1][:, ::-1]])
        i = j
    return o
if __name__ == '__main__':
    tot = 0
    for k, s, f, fn in R:
        o = []; a = b = 0; rp = near = 0; n = collections.Counter(); se = collections.defaultdict(set); buf = []
        for x in J(f):
            g0 = x['geometry'] or {}; g0 = g0.get('coordinates') or []
            for p in ([g0] if (x['geometry'] or {}).get('type') == 'LineString' else g0):
                c = [(q[0], q[1]) for q in p]
                if len(c) < 2: continue
                q = [z for w in c for z in (w[1], w[0])]; L = km(q)
                if L < .015: continue
                v = fn(x['properties'], c)
                if not v or not v[0] or M(NOT, v[0]) and not M('bike|biking|cycl', v[0]): continue
                a += L; sm = sam(q); hh = cover(sm)
                if hh.mean() >= .7: continue
                for c2 in runs(sm, hh, c, L):   # only the parts the app does not have
                    q2 = [z for w in c2 for z in (w[1], w[0])]; s2 = sam(q2)
                    if cover(s2[::3], 3).mean() >= .85: near += km(q2); continue   # same trail drawn up to ~60 m away
                    w = [any(int(z) in se[0] for z in [KEY(u[0] + i * S, u[1] + j * S) for i in (-1, 0, 1) for j in (-1, 0, 1)]) for u in s2[::2]]
                    if len(w) > 4 and sum(w) >= .75 * len(w): rp += km(q2); continue   # same line twice inside the layer
                    se[0].update(map(int, KEY(*s2.T))); l = LineString(c2).simplify(.00002); K = km([z for w in l.coords for z in (w[1], w[0])]); b += K; n[v[1]] += K; o.append((v[0], v[1], l))
        if se[0]: NEW.append(np.unique(np.fromiter(se[0], np.int64)))
        tot += b; print(k, 'usable', round(a, 1), 'new', round(b, 1), 'repeated', round(rp, 1), 'near an existing line', round(near, 1), {u: round(w) for u, w in n.most_common(8)}, flush=True)
        if 'LINES' in X and o: dump(k + '.json', k.replace('_', ''), o, s + ', Dec 2026')
    print('TOTAL new km', round(tot))
    O = []
    for c in json.load(open(D + 'kas/lines.json')):
        x0, y0 = min(z[0] for z in c), min(z[1] for z in c); x1, y1 = max(z[0] for z in c), max(z[1] for z in c)
        n = 'Sunset Trail' if abs(x0 + 92.7583) < .0006 and x1 - x0 < .0006 else 'Sunrise Trail' if y1 > 44.05 and x0 > -92.74 else '16th St NE Trail' if y0 > 44.0435 and y1 < 44.0446 else '5th Ave NE Trail' if x1 - x0 < .001 and x0 > -92.744 else 'Kasson city trail'
        O.append((n, SUP, LineString(c)))
    print('kasson', [(n, round(km([z for x, y in l.coords for z in (y, x)]), 2)) for n, _, l in O])
    if 'LINES' in X: dump('kasson_mn.json', 'kassonmn', O, 'City of Kasson MN Comprehensive Plan 2018, Figure 2.24 Existing Parks and Trails, Dec 2026')
    pts.clear(); HS = 'Hanover NH Bike Walk Committee, Bike Walk Friendly Hanover list, Dec 2026'
    for x in J('han/racks'):
        a = x['properties']; lo, la = x['geometry']['coordinates']; cap = V(a, 'Capacity'); t = V(a, 'Rack_Type'); P('hanovernh', 'dr%d' % a['OBJECTID'], la, lo, rack('Dartmouth College bike rack map (linked from the Hanover NH Bike Walk Committee pages), Dec 2026', ('Covered bike parking' if t == 'Covered' else 'Bike rack') + (f' ({cap} spaces)' if cap.isdigit() else '')))
    for i, (la, lo, t) in enumerate([(43.700848, -72.288254, 'Covered bike parking, 7 Lebanon St town garage'), (43.699911, -72.287621, 'Bike racks, Howe Library'), (43.719149, -72.264752, 'Bike racks, Bernice A. Ray School'), (43.700813, -72.285681, 'Bike rack, St. Denis Church'), (43.699490, -72.281194, 'Covered bike parking, Hanover Co-op')]): P('hanovernh', 'bw%d' % i, la, lo, rack(HS, t))
    for i, (la, lo, t) in enumerate([(43.700848, -72.288254, 'Fix-it station and pump, 7 Lebanon St town garage'), (43.700391, -72.284951, 'Fix-it station, Hanover High School')]): P('hanovernh', 'fx%d' % i, la, lo, rep(HS, t))
    print('points', len(pts), bad[:3], pts[0])
    if 'ADD' in X: print('added, dup', add_pts.add(pts, 8))
