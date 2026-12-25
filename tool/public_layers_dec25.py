"""25 Dec 2026: bike paths and lanes that regional planning agencies, counties and one state publish themselves (2025-2026),
and older ones (paths stay where they were built: the owner's rule of 25 Dec; only places and points from 2014 or earlier wait for a confirmation).
Each line is laid over what the app already has: a line that is at least 65% within 25 m of a known route is not added again.
A line without a name gets the name of the Census street it runs along (TIGER roads); with no street along it, it is left out.
Planned, closed, sidewalk-only and unsigned "shared roadway" lines are left out. -> data/trails_user/<slug>.json, bike work stations -> data/city_bike_layers.json
    RAW=<folder with the downloaded layers> TRAILS=<trails.json.gz> PATHS=<paths.json.gz> TMP=<folder> python3 tool/public_layers_dec25.py [WRITE] [slug ...]"""
import json, sys, os, glob, gzip, math, re, hashlib, collections, subprocess, warnings; warnings.filterwarnings('ignore')
import numpy as np, geopandas as gpd
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transit_bike_parking import tidy
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); U = os.path.join(ROOT, 'data', 'trails_user'); E = os.environ
W = 'WRITE' in sys.argv; ONLY = [a for a in sys.argv[1:] if a != 'WRITE']; RAW, TMP = E['RAW'], E['TMP']
SP, BL, BB, PB, SL, BR, BV, PS, TR = 'Shared-use path', 'Bike lane', 'Buffered bike lane', 'Separated bikeway', 'Shared lane (sharrows)', 'Signed bike route', 'Bicycle boulevard', 'Paved shoulder', 'Trail open to bicycles'
PRIV = re.compile(r'\bprivate|homeowner|\bh\.?o\.?a\b|condominium|\bapartments?\b', re.I); FOOT = re.compile(r'walking|\bwalk trail|jogging|sidewalk|pedestrian|interpretive', re.I)
def bad(nm): return bool(PRIV.search(nm) or FOOT.search(nm) and not re.search(r'\bbike|bicycle|cycl', nm, re.I))
s_ = lambda a, *K: next((v for v in (re.sub(r'\s+', ' ', str(a.get(k) or '')).strip() for k in K) if v and v.lower() not in ('none', 'no name', 'unknown', 'n/a', 'trail', 'path', 'null', 'unnamed', 'bike/ped only path', 'regional')), '')
GENERIC = {'bike/ped only path', 'regional', 'empty', 'unkown', 'various', 'offstreet', 'multi-use path', 'bike path', 'paved path', 'sidepath', 'shared use path', 'shared-use path', 'off road trail', 'ramp', 'alley', 'bridge', 'service rd', 'unnamed trail', 'unnamed rd', 'unnamed access rd', 'private rd', 'private dy', 'dual commuter routes', 'yellow', 'vos', 'w5', 'spd', 'tp trail', 'recreational trail', 'connector', 'multi-use path connector', 'multiuse path', 'ped bridge', 'bike/ped bridge', 'access road', 'state hwy', 'state rd', 'the flight stairs', 'existing', 'trail', 'path'}  # words that are not a name
def m(a, k, T): return T.get(re.sub(r'\s+', ' ', str(a.get(k) or '')).strip())
def nct(a): return s_(a, 'Name'), m(a, 'FacType', {'Shared Use Paths': SP, 'Shared Use Paths 8-ft Wide': SP, 'Shared Lane Markings': SL, 'Bike Lanes': BL, 'Buffered Bike Lanes': BB, 'Separated Bike Lanes': PB, 'Two-Way Cycle Tracks': PB})
def sac(a):
    c = str(a.get('CL_TYPE') or ''); k = BB if '2B' in c else {'1': SP, '2': BL, '3': BR, '4': PB}.get(s_(a, 'BIKE_CLASS'))
    return (s_(a, 'Name') or s_(a, 'FULLSTREET')), k
def orm(a): return s_(a, 'NAME'), m(a, 'BIKETYP', {'PTH-LOMU': SP, 'PTH-REMU': SP, 'BKE-LANE': BL, 'BKE-BUFF': BB, 'BKE-TRAK': PB, 'BKE-BLVD': 'Neighborhood greenway', 'BKE-SHRD': SL})
def orl(a): t = s_(a, 'TYPE'); return '', BB if 'Buffered' in t else PS if 'Shoulder' in t else PB if 'Separated' in t else BL if t.startswith('Bike Lane') else None
def ind(a): return s_(a, 'Fac_Name'), m(a, 'Path_Type', {'Multi Use Path': SP, 'Unpaved Multi Use Path': TR, 'Unprotected Bike Lane': BL, 'Protected Bike Lane': PB})
def inc(a): return s_(a, 'NAME'), m(a, 'TYPE', {'Multi-Use Trail': SP, 'Sidepath': SP, 'Unpaved Trail': TR, 'Bike Lane': BL, 'Buffered Bike Lane': BB, 'Sharrow': SL, 'Signed Route': BR})
def rtp(a):
    if 'SIDEWALK' in s_(a, 'RTC_TYPE').upper(): return '', None
    return re.sub(r'\s*Part\s*\d+$', '', s_(a, 'NAME', 'Street_Name'), flags=re.I), SP
def rtl(a): return s_(a, 'Street_Name', 'NAME'), BB if float(a.get('BUFF_WIDTH') or 0) > 1 else BL
def nca(a): return re.sub(r'\s*(Sidewalk|(Bicycle and )?Pedestrian (Facilities|Improvements))\s*$', ' path', s_(a, 'Project_Title'), flags=re.I), m(a, 'Facility_Type', {'Shared Use Path': SP, 'Protected Bicycle Lane': PB, 'Standard Bicycle Lane': BL, 'Buffered Bicycle Lane': BB, 'Bicycle Boulevard': BV})
def bay(a): return 'San Francisco Bay Trail', {'1': SP if s_(a, 'surface') == 'Paved' else TR, '2': BL, '3': BR, '4': PB}.get(s_(a, 'class'))
def nfl(a): return s_(a, 'Name', 'System'), SP
def buf(a): n = ' '.join(str(a.get('Notes') or '').lower().split()); return s_(a, 'Name'), None if 'not sure' in n else SP
def pal(a): return '', m(a, 'facility_existing', {'Designated': BL, 'Buffered': BB, 'Separated': PB, 'Sharrow': SL, 'Paved Shoulder': PS})
def uta(a):
    f = [s_(a, 'Facility1'), s_(a, 'Facility2')]; f = next((x for x in f if x and x != 'Not Available'), '')
    k = next((v for q, v in (('Trail', SP), ('Cycle track', PB), ('Buffered', BB), ('Bike lane', BL), ('Shoulder', PS), ('Marked', SL), ('Signed', BR)) if f.startswith(q)), None)
    if k == SP and not s_(a, 'CARTOCODE').startswith(('3', '8')): k = None
    return ('' if s_(a, 'NAME') == 'UofU Pathways' else s_(a, 'NAME')), k
def mag(a): n = s_(a, 'TrailName'); return n, None if 'sidewalk' in n.lower() else SP
def wam(a):
    if s_(a, 'STATUS') != 'OPEN' or s_(a, 'BICYCLE') == 'N' or 'SIDEWALK' in s_(a, 'RT_NW_FACI', 'FACILTYPE') or re.search('closed|construction', s_(a, 'NOTE_2026'), re.I): return '', None
    return s_(a, 'NAME', 'RT_NW_NM'), m(a, 'FACILTYPE', {'SHARED-USE PATH': SP, 'SIDEPATH': SP, 'UNPAVED TRAIL >= 8 FT': TR, 'BICYCLE LANE': BL, 'BIKE BLVD': BV, 'MARKED SHARED LANE': SL, 'PAVED SHOULDER': PS, 'MOUNTAIN BICYCLE': 'Mountain bike trail'})
def srt(a):
    if s_(a, 'CLASS') in ('CLASS IP', 'CLASS X') or re.match('proposed', s_(a, 'ROUTENAME', 'ROADNAME', 'NAME'), re.I): return '', None
    return s_(a, 'ROUTENAME', 'ROADNAME', 'NAME'), m(a, 'CLASS_DESC', {'SHARED USE PATH': SP, 'BICYCLE LANE': BL, 'SHARED ROADWAY BICYCLE ROUTE': BR, 'SOFT PATH': TR})
def nor(a): return s_(a, 'BK_TRAIL'), SP if s_(a, 'BK_FACILIT').startswith('SHARED-USE') and s_(a, 'BK_STATUS') == 'COMPLETED' else None
def scl(a): return s_(a, 'NAME'), {'1': SP, '2': BL, '21': BL, '3': BR}.get(s_(a, 'Class'))
def ski(a): return s_(a, 'Name'), SP
def ker(a): return s_(a, 'name'), SP if s_(a, 'roadcycle') == 'Yes' else 'Mountain bike trail' if s_(a, 'mtbcycle') == 'Yes' else None
def yor(a): return ('' if re.search('walking', s_(a, 'TRL_NAME'), re.I) else re.sub(r'^(Trail \d+)$', lambda x: s_(a, 'PARK_NAME') + ' ' + x[1], s_(a, 'TRL_NAME'))), (SP if 'ASPHALT' in s_(a, 'TRL_SURFACE') else TR) if s_(a, 'BIKING') == 'YES' and s_(a, 'OPEN_CLOSE') != 'CLOSED' and s_(a, 'TRAIL_STATUS') == 'EXISTING' else None
def har(a): return 'Ma & Pa Heritage Trail', SP if s_(a, 'Name').startswith('Ma & Pa') else None
def cha(a):
    if s_(a, 'Jurisdicti') == 'Private': return '', None
    c, t = s_(a, 'PathCatego'), s_(a, 'PathSubtyp'); return s_(a, 'Name'), SP if c == 'Off-Street Trail' else None if 'Closed' in c else PB if 'Protected' in t else BB if 'Buffered' in t else {'1': BL, '3': SL}.get(s_(a, 'PathType'), 'Bikeway')
def smb(a): return s_(a, 'Name'), {'1': SP, '2': BL, '3': BR, '4': PB}.get(s_(a, 'Class')) if s_(a, 'Status') == 'Existing' and 'proposed' not in s_(a, 'Notes').lower() else None
def smt(a): return s_(a, 'NAME'), TR if s_(a, 'BICYCLE') == 'yes' and s_(a, 'STATUS') not in ('Proposed', 'Historic') else None
def car(a): return s_(a, 'NAME'), m(a, 'TYPE', {'Shared Use Path': SP, 'Bike Lane / Route': BL})
def psr(a): n = s_(a, 'Fullname'); n = re.sub(r'^(SR|US) ?(HWY )?(\d+)$', lambda x: ('US ' if x[1] == 'US' else 'SR ') + x[3], n); return n if re.match(r'(SR|US) \d+$', n) else '', next((k for k in ({'Shared Use Path': SP, 'Protected Bike Lane': PB, 'Buffered Bike Lane': BB, 'Striped Bike Lane': BL, 'Neighborhood Greenway': 'Neighborhood greenway', 'Shared Lane Markings': SL, 'Paved Shoulder': PS}.get(s_(a, f)) for f in ('IJBikeTy', 'JIBikeTy')) if k), None)
def dvr(a):
    if PRIV.search(s_(a, 'owner')) or re.search(r"n[o']t conducive|not conducive|not multi-?use|no bik", s_(a, 'comments_dvrpc'), re.I): return '', None
    return s_(a, 'name'), SP if s_(a, 'surface') in ('P', 'CSG', 'S') else TR
def crc(a):
    if s_(a, 'status') == 'Approved': return '', None
    return s_(a, 'trailname'), {'Multi-Use Trail': SP, 'Bike Lane': BL}.get(s_(a, 'InfraType'))
def com(a):
    n = s_(a, 'fename') or s_(a, 'name')
    if re.search('pedestrian only|motorized', s_(a, 'citytype'), re.I) and 'non-motorized' not in s_(a, 'citytype').lower() or s_(a, 'citytype') == 'Sidewalk' and 'cycle' not in n.lower(): return '', None
    if 'PRIVATE' in s_(a, 'fename').upper() + s_(a, 'citytype').upper(): return '', None
    return ('' if re.search(r'micro ?path|existing|crosswalk|sidewalk|connect|bridge|^pathway', n, re.I) else n.replace('Tenmile', 'Ten Mile').replace('Fivemile', 'Five Mile')), SP
def cma(a):
    k = {'path': SP, 'sidepath': SP, 'bike lane': BL, 'biike lane': BL, 'buffered bike lane': BB, 'buffered bike lanes': BB, 'cycle track': PB, 'two way cycle track': PB, 'protected bike lane': PB, 'bicycle boulevard': BV, 'bike route': BR}.get(str(a.get('FACTYPE') or '').strip().lower())
    if 'udder century' in (s_(a, 'FACNAME') + s_(a, 'STNAME')).lower(): return '', None  # a bike club's ride, not a signed route
    P = a['PLAN']; src = s_(a, 'SORNAME') + ' ' + s_(a, 'SOURCENAME') + ' ' + s_(a, 'SOURCE')
    if s_(a, 'EXISTINGRO').startswith('Unsigned') or re.search('propos|potential', src + ' ' + s_(a, 'COMMENT1') + ' ' + s_(a, 'COMMENT2') + ' ' + s_(a, 'TYPE'), re.I) or s_(a, 'AGENCY1').lower() == 'private' or 'sidewalk' in (s_(a, 'COMMENT1') + s_(a, 'COMMENT2') + s_(a, 'SURFACE')).lower(): return '', None
    if not k and s_(a, 'BIKING').upper().startswith('Y'): k = TR
    if not k and ('Naperville_2008' in P or 'RecreationRoutes' in P and re.search('path|trail', s_(a, 'FACNAME'), re.I)): k = SP
    f = s_(a, 'FACNAME') or ('' if 'Greenway' in s_(a, 'TRAIL_NAME') else s_(a, 'TRAIL_NAME')) or (s_(a, 'PRESERVE_NAME') + ' trail' if s_(a, 'PRESERVE_NAME') else ''); f = '' if re.search(r'walking|existing|planned|^(bike )?(path|route|trail)s?$', f, re.I) else f
    return (f or s_(a, 'STNAME') if k == SP else s_(a, 'STNAME') or f), k
def san(a): return s_(a, 'road_name'), None if s_(a, 'road_name').upper().startswith('PRIVATE') or 'walkpath' in s_(a, 'road_name').lower() else m(a, 'class_name', {'Bike Lane': BL, 'Bike Route': BR, 'Multi-Use Path': SP, 'Separated Bikeway': PB, 'Bike Boulevard': BV})
Q = [('san_francisco_bay_trail_gis', 'baytrail', 'San Francisco Bay Trail GIS (MTC)', bay), ('san_diego_region_ca_sandag', 'sandag', 'SANDAG San Diego region bikeways GIS', san),
     ('sacramento_region_ca_sacog', 'sacog', 'SACOG Sacramento region existing bikeways GIS', sac), ('portland_region_or_metro', 'ormetro', 'Oregon Metro (RLIS) bike routes GIS', orm),
     ('dallas_fort_worth_tx_nctcog', 'nctcog', 'NCTCOG Dallas-Fort Worth existing trails and bikeways GIS', nct), ('utah_bikeways_ugrc', 'utbike', 'Utah UGRC statewide bikeways GIS', uta),
     ('utah_valley_mag_paved_trails', 'magpaved', 'Mountainland Association of Governments UT paved trails GIS', mag), ('southern_nevada_rtc_paths', 'rtcpath', 'RTC of Southern Nevada shared-use paths GIS', rtp),
     ('southern_nevada_rtc_lanes', 'rtclane', 'RTC of Southern Nevada bicycle lanes GIS', rtl), ('indianapolis_region_in_mpo', 'indy', 'Indianapolis MPO current trails and bike lanes GIS', ind),
     ('tulsa_region_ok_incog', 'incog', 'INCOG Tulsa region existing trails and bikeways GIS', inc), ('wichita_region_ks_wampo', 'wampo', 'WAMPO Wichita region existing bikeways (2026) GIS', wam),
     ('spokane_region_wa_srtc', 'srtc', 'SRTC Spokane regional bike map 2026 GIS', srt), ('orlando_region_fl_metroplan', 'metroplan', 'MetroPlan Orlando bike lanes GIS', orl),
     ('washington_dc_region_nctn', 'nctn', 'MWCOG National Capital Trail Network (existing) GIS', nca), ('northeast_florida_tpo_paved_trails', 'nfl', 'North Florida TPO paved trail network 2026 (existing) GIS', nfl),
     ('buffalo_region_ny_greenways', 'buffalo', 'GBNRTC Buffalo-Niagara existing off-road greenway trails GIS', buf), ('palm_beach_county_fl_tpa_2025', 'palm', 'Palm Beach TPA existing bicycle facilities (2025) GIS', pal),
     # collected before 2025
     ('chicago_region_il_cmap_inventory', 'cmap', 'CMAP Bikeway Inventory, facilities marked existing in local plans (up to 2020), GIS', cma), ('puget_sound_wa_psrc', 'psrc', 'PSRC Puget Sound on-road bike facilities (2023) GIS', psr),
     ('philadelphia_region_dvrpc_trails', 'dvrpc', 'DVRPC Philadelphia region multi-use trails (checked 2020-2024) GIS', dvr), ('boise_region_id_compass', 'compass', 'COMPASS Ada and Canyon County ID pathways GIS', com),
     ('hartford_region_ct_crcog', 'crcog', 'CRCOG Hartford region existing trails and bike lanes GIS', crc), ('new_orleans_region_la_rpc', 'norpc', 'New Orleans Regional Planning Commission shared-use trails (2023) GIS', nor),
     ('san_mateo_county_ca_bikeways', 'smcbike', 'San Mateo County CA existing bikeways (2019) GIS', smb), ('san_mateo_county_ca_trails', 'smctrail', 'San Mateo County CA trails open to bicycles GIS', smt),
     ('champaign_urbana_il_bikeways', 'champ', 'Champaign-Urbana trails and bikeways (University of Illinois, 2018) GIS', cha), ('san_clemente_ca_bikeways', 'sanclem', 'San Clemente CA existing bike facilities (2021) GIS', scl),
     ('south_kingstown_ri_paths', 'skings', 'South Kingstown RI bike paths GIS', ski), ('kerrville_tx_trails', 'kerr', 'Kerrville TX trails and paths GIS', ker), ('york_county_pa_trails', 'york', 'York County PA recreation trails GIS', yor),
     ('harford_county_md_ma_and_pa', 'harford', 'Harford County MD trails GIS', har), ('cary_il_paths', 'cary', 'Village of Cary IL paths GIS', car)]
R = 111320.0
def key(n): return re.sub(r'[^a-z0-9]', '', re.sub(r'\b(the|trail|path|regional|greenway|bike|bikeway|bicycle|multi-use|and|segment.*|extension|(n|s|e|w|north|south|east|west)bound|[nsew]b)\b', '', n.lower()))
class Known:
    """points every ~20 m of the routes in one area, in metres"""
    def __init__(s, la0): s.kx = R * math.cos(math.radians(la0)); s.A = []; s.N = collections.defaultdict(list); s.S = collections.defaultdict(list); s.new = []; s.t = None; s.t2 = None
    def xy(s, l): a = np.asarray(l, float); return np.c_[a[:, 1] * s.kx, a[:, 0] * R]
    @staticmethod
    def walk(p, step=10):
        d = np.hypot(*np.diff(p, axis=0).T); c = np.r_[0, np.cumsum(d)]
        if c[-1] == 0: return p[:1]
        k = np.linspace(0, c[-1], max(3, int(math.ceil(c[-1] / step)) + 1)); return np.c_[np.interp(k, c, p[:, 0]), np.interp(k, c, p[:, 1])]
    def build(s): s.t = cKDTree(np.concatenate(s.A)) if s.A else None
    @staticmethod
    def cover(t, w, r):
        """which points of the line have a known point beside them; on a short block the end points of a crossing or of the next block do not count"""
        ok = np.isfinite(t.query(w, distance_upper_bound=r)[0])
        if not ok.any() or np.hypot(*np.diff(w, axis=0).T).sum() > r * 8: return ok
        g = np.gradient(w, axis=0); g /= np.maximum(np.hypot(*g.T), 1e-9)[:, None]
        for i in np.where(ok)[0]:
            v = t.data[t.query_ball_point(w[i], r)] - w[i]; ok[i] = (np.abs(v @ g[i]) <= 6.5).any()
        return ok
    def frac(s, w):
        ok = np.zeros(len(w), bool)
        for t in [s.t, s.t2] + ([cKDTree(np.concatenate(s.new[-(len(s.new) % 50):]))] if len(s.new) % 50 else []):
            if t is not None and not ok.all(): ok |= s.cover(t, w, 25)
        return ok.mean()
    def named(s, nm, w):
        """the same trail name (paths: within 100 m, streets: within 45 m of a new one) = the same thing drawn twice"""
        k = key(nm); t = s.N.get(k)
        return False if not t else s.cover(cKDTree(np.concatenate(t)), w, 100).mean() >= .65
    def add(s, w):
        s.new.append(w)
        if len(s.new) % 50 == 0: s.t2 = cKDTree(np.concatenate(s.new))
def lines(g):
    for p in (g or {}).get('paths', []):
        l = [(round(c[1], 5), round(c[0], 5)) for c in p]; l = [q for i, q in enumerate(l) if not i or q != l[i - 1]]
        if len(l) > 1: yield l
CO = gpd.read_file('zip://' + TMP + '/county.zip')[['GEOID', 'geometry']].to_crs(4326); CT = STRtree(list(CO.geometry))
def county(l):
    p = Point(l[len(l) // 2][1], l[len(l) // 2][0]); return next((CO.GEOID.iloc[i] for i in CT.query(p) if CO.geometry.iloc[i].contains(p)), None)
ROADS = {}
def roads(f):
    if f not in ROADS:
        z = f'{TMP}/r_{f}.zip'
        if not os.path.exists(z): subprocess.run(['curl', '-sf', '--retry', '4', '-m', '200', '-o', z, f'https://www2.census.gov/geo/tiger/TIGER2025/ROADS/tl_2025_{f}_roads.zip'])
        try: g = gpd.read_file('zip://' + z); g = g[g.FULLNAME.notna()]; la = g.total_bounds[1]; k = math.cos(math.radians(la)); G = list(g.geometry.affine_transform([R * k, 0, 0, R, 0, 0])); ROADS[f] = (R * k, list(g.FULLNAME), G, STRtree(G))
        except Exception as e: print('  no roads', f, e); ROADS[f] = None
    return ROADS[f]
def street(l, path):
    """name of the street that runs along the line (within 30 m, same direction, for at least 60% of it)"""
    f = county(l); r = f and roads(f)
    if not r: return ''
    kx, N, G, T = r; p = np.asarray(l, float); w = Known.walk(np.c_[p[:, 1] * kx, p[:, 0] * R], 25); c = collections.Counter()
    if len(w) < 2: return ''
    for i, z in enumerate(w):
        d = w[min(i + 1, len(w) - 1)] - w[max(i - 1, 0)]; n = np.hypot(*d); P = Point(z); best = {}
        if not n: continue
        for j in T.query(P.buffer(30)):
            g = G[j]; dd = g.distance(P)
            if dd > 30: continue
            q = g.project(P); a, b = g.interpolate(max(q - 5, 0)), g.interpolate(min(q + 5, g.length)); e = np.array([b.x - a.x, b.y - a.y]); m_ = np.hypot(*e)
            if m_ and abs(d @ e) / n / m_ > .85: best[N[j]] = min(best.get(N[j], 99), dd)
        if best:
            lo = min(best.values()); near_ = [q for q in best if best[q] <= lo + 2]; c[min(near_, key=lambda q: (bool(re.match(r'(I-|US Hwy|State Hwy|State Rte|Co Rd|Co Hwy)', q)), best[q]))] += 1
    if not c: return ''
    n, k = c.most_common(1)[0]; return re.sub(r'^State (Hwy|Rte) ', 'SR ', re.sub(r'^US Hwy ', 'US ', n)) if k >= .4 * len(w) and sum(c.values()) >= .6 * len(w) and not re.match(r'(I-|Unnamed|Alley|Ramp|Private)', n) else ''
def clean(n):
    n = re.sub(r'\s*\((SB|NB|EB|WB)\)', '', n); n = re.sub(r'\b0+(\d+)(?=(st|nd|rd|th)\b)', r'\1', n, flags=re.I); n = tidy(n)
    n = re.sub(r'\bSr ?(\d+)[NSEW]?\b', r'SR \1', n); n = re.sub(r'^1-15 Bkwy', 'I-15 Bikeway', n); n = re.sub(r'\bEl Cam Real\b', 'El Camino Real', n); n = re.sub(r'\bTr$', 'Trail', n); n = re.sub(r'^Csrt$', 'Crystal Springs Regional Trail', n)
    n = re.sub(r'\bUs[ -]?(\d+)( Hwy)?', r'US \1', n); n = re.sub(r'\bAv\b', 'Ave', n); n = re.sub(r'\bBl\b', 'Blvd', n); n = re.sub(r'(?<=\d)(St|Nd|Rd|Th)\b', lambda x: x[0].lower(), n)
    n = re.sub(r'\s+([NSEW]B|(North|South|East|West)bound)$', '', n, flags=re.I)
    for a, b in (('Py', 'Pkwy'), ('Wy(?!\')', 'Way'), ('Hy', 'Hwy'), ('Bkwy', 'Bikeway'), ('Dy', 'Driveway')): n = re.sub(r'\b' + a + r'\b', b, n)
    n = re.sub(r'(?<=[a-z] )(Cr|Ra|Tl)$', lambda x: {'Cr': 'Cir', 'Ra': 'Ramp', 'Tl': 'Trail'}[x[0]], n); n = re.sub(r'\bMc([a-z])', lambda x: 'Mc' + x[1].upper(), n); n = re.sub(r"(?<=[a-z])'S\b", "'s", n)
    n = re.sub(r'\b([Ss][Rr]|[Cc][Rr])-(\d+)', lambda x: x[1].upper() + ' ' + x[2], n); n = re.sub(r'\b(Ucsd|Ntc|Ksp|Ewu|Uofu|Spd)\b', lambda x: x[0].upper(), n); n = re.sub(r'\b[A-Z]{4,}\b', lambda x: x[0] if x[0] in ('UCSD', 'UNLV', 'YMCA', 'CSUS', 'WSDOT', 'WAMPO', 'SRTS') else x[0].capitalize(), n)
    for a, b in (('Sideapth', 'Sidepath'), ('Rdige', 'Ridge'), ('Bicylcle', 'Bicycle'), ('Suface', 'Surface'), ('Hoolow', 'Hollow'), ('Draiin', 'Drain'), ('Brdige', 'Bridge')): n = n.replace(a, b)
    n = re.sub(r'\s*-\s*Existing.*$', '', n).rstrip('. '); n = re.sub(r"(?<=[a-z])'S\b", "'s", re.sub(r'\bLbj\b', 'LBJ', n)); n = re.sub(r'(?i)\b(path|trail)( path)+$', r'\1', n)
    return re.sub(r'\bHwy (\d)', r'Highway \1', n).strip(' ,-')
km = lambda l: float(np.hypot(*(np.diff(np.asarray(l, float), axis=0) * [R, R * math.cos(math.radians(l[0][0]))]).T).sum()) / 1000
STORE = None; SN = []
def store():
    """routes already in the app: the national file, the named paths and data/trails_user"""
    global STORE
    if STORE is None:
        STORE = []; mine = {q[0] for q in Q}; seen = set()
        def rec(r):
            if r['id'] in seen or r.get('kind') not in ('bicycle', 'mtb'): return
            seen.add(r['id']); [(STORE.append(np.asarray(l, np.float32).reshape(-1, 2)), SN.append(r['name'] or '')) for l in r['lines'] if len(l) >= 4]
        for f in glob.glob(U + '/*.json'):
            if os.path.basename(f)[:-5] not in mine: [rec(r) for r in json.load(open(f, encoding='utf-8'))]
        for k in ('TRAILS', 'PATHS'): [rec(r) for r in json.load(gzip.open(E[k]))]
        global BOX; BOX = np.array([[*a.min(0), *a.max(0)] for a in STORE])
    return STORE
def near(b): S = store(); i = np.where((BOX[:, 2] > b[0]) & (BOX[:, 0] < b[2]) & (BOX[:, 3] > b[1]) & (BOX[:, 1] < b[3]))[0]; return [(S[j], SN[j]) for j in i]
def groups(L, gap=1500):
    """same name and kind far apart = different routes"""
    P = [np.asarray(l, float)[[0, len(l) // 2, -1]] * [R, R * math.cos(math.radians(l[0][0]))] for l in L]; par = list(range(len(L)))
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    A = np.concatenate(P); own = np.repeat(range(len(L)), 3)
    for i, j in cKDTree(A).query_pairs(gap): par[f(own[i])] = f(own[j])
    G = collections.defaultdict(list); [G[f(i)].append(l) for i, l in enumerate(L)]; return list(G.values())
rep = []; ADDED = []
for slug, raw, src, fn in Q:
    if ONLY and slug not in ONLY and raw not in ONLY: continue
    X = json.load(open(f'{RAW}/{raw}.json')); n = collections.Counter(); C = []
    for x in X:
        nm, k = fn(x['attributes'])
        if not k: n['left out'] += 1; continue
        for l in lines(x.get('geometry')):
            if km(l) >= .015: C.append((clean(nm) if nm and nm.lower().strip() not in GENERIC and not re.match(r'(?i)noname|internal trail|unmarked|unnamed', nm) else '', k, l))
    if not C: print(slug, 'nothing usable'); continue
    a = np.concatenate([np.asarray(c[2]) for c in C]); b = [*(a.min(0) - .01), *(a.max(0) + .01)]; I = Known((b[0] + b[2]) / 2)
    for q, qn in near(b) + [(z, zn) for z, zn in ADDED if b[0] < z[0][0] < b[2] and b[1] < z[0][1] < b[3]]:
        w = I.walk(I.xy(q)); w = w[(w[:, 1] > b[0] * R) & (w[:, 1] < b[2] * R) & (w[:, 0] > b[1] * I.kx) & (w[:, 0] < b[3] * I.kx)]
        if len(w):
            I.A.append(w)
            if len(key(qn)) > 2: I.N[key(qn)].append(w)
    I.build(); G = collections.defaultdict(list); kn = collections.Counter()
    for nm, k, l in sorted(C, key=lambda c: (c[1] in (PS, BR, SL), -km(c[2]))):
        w = I.walk(I.xy(l)); d = km(l); kn['all'] += d
        if I.frac(w) >= .65: n['have it'] += 1; kn['have'] += d; continue
        if nm and bad(nm): n['private / walking'] += 1; kn['private / walking'] += d; continue
        if raw == 'cmap' and np.hypot(*np.diff(I.xy(l), axis=0).T).max() > 800 and not street(l, True): n['rough sketch'] += 1; kn['rough sketch'] += d; continue
        if not nm or re.fullmatch(r'[\W\d]*[A-Za-z]?', nm) and not re.fullmatch(r'\d{2,5} [NSEW]', nm):
            t = street(l, k in (SP, TR))
            if not t: n['no name'] += 1; kn['no name'] += d; continue
            nm = clean(t) + (' path' if k in (SP, TR) else ''); n['street name'] += 1
        elif k in (SP, TR) and re.search(r'\b(St|Ave|Rd|Blvd|Dr|Pkwy|Ln|Way|Pl|Ct|Cir|Highway \d+|Hwy|Street|Road|Avenue|Drive|Parkway|Boulevard)( [NSEW]{1,2})?$', nm): nm += ' path'
        if k in (SP, TR) and len(key(nm)) > 2 and I.named(nm, w): n['same trail nearby'] += 1; kn['same trail nearby'] += d; continue
        z = I.S.get((nm, 'path' if k in (SP, TR) else 'street'))
        if z and I.cover(cKDTree(np.concatenate(z)), w, 45).mean() >= .65: n['other side'] += 1; kn['other side'] += d; continue
        I.S[(nm, 'path' if k in (SP, TR) else 'street')].append(w); I.add(w); G[(nm, k)].append(l); n['new'] += 1; kn['new'] += d
    out = []
    for (nm, k), L in sorted(G.items()):
        for g in groups(L):
            d = sum(map(km, g))
            if d < .1 or d >= 50 and k in (PS, BR): n['too short / town to town'] += 1; continue
            out.append({'id': 'a/' + hashlib.md5(f'{slug}|{nm}|{k}|{g[0][0]}'.encode()).hexdigest()[:12], 'name': nm, 'ref': None, 'kind': 'mtb' if k == 'Mountain bike trail' else 'bicycle', 'network': None, 'operator': None, 'km': round(d, 2), 'tags': {'bike_facility': k}, 'source': f'{src} (public layer), Dec 2026', 'url': None, 'lines': [[c for q in l for c in q] for l in g]}); ADDED += [(z, nm) for z in g]
    assert len({r['id'] for r in out}) == len(out)
    T = round(sum(r['km'] for r in out), 1); rep.append([slug, src, len(X), len(out), T, {k: round(v) for k, v in kn.items()}])
    print(slug, len(X), dict(n), {k: round(v) for k, v in kn.items()}, '-> routes', len(out), 'km', T, dict(collections.Counter(r['tags']['bike_facility'] for r in out)), [(r['name'], r['km']) for r in sorted(out, key=lambda r: -r['km'])[:7]], flush=True)
    if W and T > .5: json.dump(out, open(f'{U}/{slug}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump(rep, open(TMP + '/rep.json', 'w'))
# --- bike racks of the University of Illinois campus (2017-2018, status active)
if E.get('PACKS') and (not ONLY or 'champracks' in ONLY):
    P = os.path.join(ROOT, 'data', 'city_bike_layers.json'); cur = json.load(open(P, encoding='utf-8')); ids = {r[0] for r in cur}; have = []; n = collections.Counter(); new = []; who = 'University of Illinois'
    for f in glob.glob(E['PACKS'] + '/t_40_-8[89].json.gz'):
        j = json.load(gzip.open(f))
        for r in (j if isinstance(j, list) else next(v for v in j.values() if isinstance(v, list))):
            t = r[3] if isinstance(r[3], dict) else {}
            if t.get('amenity') == 'bicycle_parking': have += [g[:2] for g in t.get('group') or [[r[1], r[2]]]]
    have += [r[1:3] for r in cur if r[3]['amenity'] == 'bicycle_parking']; have = [h for h in have if 40 < h[0] < 40.2 and -88.4 < h[1] < -88.1]; h0 = len(have)
    for x in json.load(open(f'{RAW}/champracks.json')):
        a, g = x['attributes'], x.get('geometry') or {}
        if 'x' not in g or s_(a, 'RackStatus') != 'A' or re.search(r'delete|remov|not here|no rack', s_(a, 'RackUpdateNotes'), re.I): n['not active'] += 1; continue
        la, lo = round(g['y'], 6), round(g['x'], 6)
        if any(math.hypot((la - h[0]) * R, (lo - h[1]) * R * math.cos(math.radians(la))) < 13 for h in have): n['have it'] += 1; continue
        t = {'amenity': 'bicycle_parking', 'name': 'Bike rack' + (', ' + s_(a, 'RackNearBuilding') if s_(a, 'RackNearBuilding') else ''), 'operator': who, 'source': who + ' campus bike parking map (2018)', 'bicycle_parking': 'stands', 'access': 'customers' if s_(a, 'RackOwner') == 'Private' else 'yes'}
        if s_(a, 'RackOwner') != who: del t['operator']
        c = re.match(r'\d+$', s_(a, 'RackCapacity')); 
        if c and 0 < int(c[0]) < 400: t['capacity'] = c[0]
        i = 'usr/y' + hashlib.md5(f'{who}|rack|{la}|{lo}'.encode()).hexdigest()[:10]
        if i in ids: n['same id'] += 1; continue
        ids.add(i); new.append([i, la, lo, t]); n['new'] += 1
    print('campus racks', dict(n), 'known before', h0)
    if W and new: json.dump(cur + new, open(P, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
# --- bike work stations of RTC Southern Nevada (Las Vegas)
if not ONLY or 'rtcst' in ONLY:
    P = os.path.join(ROOT, 'data', 'city_bike_layers.json'); cur = json.load(open(P, encoding='utf-8')); ids = {r[0] for r in cur}; who = 'RTC of Southern Nevada'; new = []
    for x in json.load(open(f'{RAW}/rtcst.json')):
        la, lo = round(x['geometry']['y'], 6), round(x['geometry']['x'], 6); nm = re.sub(r'^Bike Work Station at ', '', s_(x['attributes'], 'NAME'))
        if any(r[3].get('amenity') == 'bicycle_repair_station' and abs(r[1] - la) < .0003 and abs(r[2] - lo) < .0003 for r in cur): continue
        i = 'usr/y' + hashlib.md5(f'{who}|repair|{la}|{lo}'.encode()).hexdigest()[:10]
        if i not in ids: new.append([i, la, lo, {'amenity': 'bicycle_repair_station', 'name': 'Bike repair station, ' + nm, 'operator': who, 'source': who + ', public map data (2026)', 'access': 'yes'}])
    print('work stations', len(new), [r[3]['name'] for r in new])
    if W and new: json.dump(cur + new, open(P, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
