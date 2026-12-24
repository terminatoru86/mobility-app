"""23 Dec 2026 (night): official bike layers of the big cities that had none of their own in the app (gap scan): San Antonio, Austin,
Fort Worth, El Paso, Dallas, Irving, McKinney, Denton TX, Baltimore region MD, Oklahoma City, Portland OR, Albuquerque NM, Sacramento
region and Elk Grove CA, Fresno County CA, Atlanta region and Athens GA, Columbus GA, Honolulu, Raleigh, Charlotte, Jacksonville,
Baton Rouge, Tacoma, New Haven, Charleston SC, TxDOT state roads. Existing only."""
import sys; YY = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
import replies_dec23i as H
from replies_dec23i import *
from replies_dec21 import geo2, pts, bad
H.W = '/tmp/ml/c/'
UP = 'Unpaved shared-use path'
def TT(x):
    x = re.sub(r'\b(Fm|Rm|Sh|Ih|Us|Pa)(?= \d)', lambda m: m[1].upper(), re.sub(r'\s+(NB|SB|EB|WB|Nb|Sb|Eb|Wb)$', '', T(x.strip())))
    x = re.sub(r'\b(I+|Iv)\b', lambda m: m[1].upper(), x); return '' if M(r'^(tbd|bike/ped only path|walking path|alley|private|driveway|pvt rd)$', x) else x
def named(n, t, place):   # a street name on its own is fine for a lane; a path along a street is named after it
    n = TT(n); return (n + ' path' if n and t in (SUP, 'Side path', UP) and not M('trail|path|greenway|walk|loop|track|connect|park|bridge|bikeway', n) else n) or f'{place} {t[0].lower() + t[1:]}'
def pick(d, k): return d.get((k or '').strip().upper())
def sa(r, c):
    t = pick({'BIKE LANE': BL, 'ROUTE': 'Bike route', 'MULTI USE PATH': SUP, 'BUFFERED LANE': 'Buffered bike lane', 'CYCLETRACK': 'Separated bikeway', 'SHOULDER': 'Paved shoulder', 'SHARROW': 'Shared lane'}, r['BikeFacilityType'])
    return r['Status'] == 'Active' and t and (named(V(r, 'MSAG_Name'), t, 'San Antonio'), t)
def aus(r, c):
    f = V(r, 'BICYCLE_FACILITY')
    t = {'Bike Lane': BL, 'Bike Lane - wParking': BL, 'Bike Lane - Climbing': 'Climbing bike lane', 'Shoulder': 'Paved shoulder', 'Wide Shoulder': 'Paved shoulder', 'Trail - Paved': 'Paved trail', 'Trail - Unpaved': 'Unpaved trail', 'Bridge': 'Trail bridge', 'Shared Lane': 'Shared lane', 'Sharrows': 'Shared lane', 'Neighborhood Bikeway': 'Neighborhood bikeway'}.get(f) or ('Buffered bike lane' if 'Buffered' in f else 'Separated bikeway' if 'Protected' in f else None)
    if f in ('Shoulder', 'Wide Shoulder') and M(r'\b(SH 130|SH 45|IH 35|MOPAC)', V(r, 'FULL_STREET_NAME')) and not M('svrd|serv', V(r, 'FULL_STREET_NAME')): return    # toll roads and freeways
    n = V(r, 'FULL_STREET_NAME')
    if M(r'(RAMP|TOLL|TRN|CTOF)$|\b183A\b|\bN 45\b|\b(NB|SB|WB|EB) (TO|AT)\b', n): return    # ramps, toll roads
    if t == 'Paved shoulder' and M(r'\b(SH|US|IH) \d', n): t = 'Paved shoulder on a fast road'
    return t and (TT(V(r, 'FULL_STREET_NAME')) or 'Austin ' + t.lower(), t)
def fw(r, c):
    t = {'Bicycle Lane': BL, 'Signed Route': 'Signed bike route', 'Paved Trail': 'Paved trail', 'Sidepath': 'Side path', 'Natural Surface Trail': 'Unpaved trail', 'Trail': 'Trail', 'Bicycle Facility': 'Bikeway'}.get(r['bike_ex_fac_type_ft'])
    n = V(r, 'full_name'); return t and r['bike_ex_fac_type_ft_source'] != 'osm' and (named('' if re.fullmatch(r'[A-Z]+-?\d+\w*', n) else n, t, 'Fort Worth'), t)
def ep(r, c):
    f = V(r, 'Facility_T'); t = {'BIKE LANE': BL, 'SHARED USE PATH': SUP, 'BUFFERED BIKE LANE': 'Buffered bike lane', 'SHARED LANE MARKINGS': 'Shared lane', 'SHOULDER BIKEWAY': 'Paved shoulder', 'TWO-WAY CYCLE TRACK': 'Separated bikeway', 'BICYCLE BLVD': 'Bicycle boulevard'}.get(f)
    return V(r, 'Status').upper() == 'EXISTING' and t and (named(V(r, 'NAME'), t, 'El Paso'), t)
NB = {}
def near(keys, c):
    for k in keys:
        if k not in NB: NB[k] = Near(k)
        s = NB[k](c)
        if s and not M(r'^I-|\bExpy|\bFwy|Us Hwy 50|US Hwy 50|Washington Pkwy|Ramp', s): return s
    return ''
def bal(r, c):
    t = {'Shared use non-road path': SUP, 'Shared Road Lane': 'Shared lane', 'Standard Bike Lane': BL, 'Side path separate from roadway': 'Side path', 'Protected Bike Lane': 'Separated bikeway'}.get(r['E_BIKE_FACILITY_TYPE_DESC'])
    s = V(r, 'E_BIKE_FACILITY_SUB_TYPE'); t = {'Bike Route': 'Bike route', 'Buffered Bike Lane': 'Buffered bike lane', 'Bicycle Boulevard': 'Bicycle boulevard', 'Shared Bike Bus Lane': 'Shared bus and bike lane'}.get(s, t)
    k = r['COUNTY']; p = k.title().replace("'S", "'s") + ('' if 'CITY' in k else ' County')
    s = '' if t == SUP else near({'HOWARD': ['howard'], 'ANNE ARUNDEL': ['arundel'], 'BALTIMORE CITY': ['balt'], 'BALTIMORE': ['baltnw']}.get(k, []), c)
    return t and (named(s, t, p), t)
def okr(r, c):
    t = {'Shared Route': 'Bike route', 'Multi-use Trail': SUP, 'Bike Lane': BL, 'Mountain Bike Trail': MTB}.get(r['Facility_Type']); n = V(r, 'Name') or ('' if t == SUP else near(['okc'], c))
    return r['Status'] == 'Existing' and t and (named(n, t, 'Oklahoma City'), t)
def okt(r, c): return r['Status'] == 'Open' and r['DesignUse'] != 'Pedestrian' and (V(r, 'TrailName'), 'Paved trail')
def por(r, c):
    t = {'NG': 'Neighborhood greenway', 'BL': BL, 'BBL': 'Buffered bike lane', 'PBL': 'Separated bikeway', 'ESR': 'Bike route (shared roadway)', 'TRL': SUP, 'ABL': 'Advisory bike lane', 'BBBL': 'Buffered bus and bike lane', 'SBBL': 'Shared bus and bike lane', 'SIR': 'Bike route (shared roadway)'}.get(r['Facility'])
    return r['Status'] == 'ACTIVE' and t and (named(V(r, 'SegmentName'), t, 'Portland'), t)
def abq(r, c):
    t = {'Bike Lane': BL, 'Paved Multi-Use Trail': 'Paved trail', 'Bike Route': 'Bike route', 'Paved Sidepath': 'Side path', 'Buffered Bike Lane': 'Buffered bike lane', 'Unpaved Multi-Use Trail': 'Unpaved trail', 'Bike Blvd': 'Bicycle boulevard', 'Separated Bike Lane': 'Separated bikeway', 'Bike/Pedestrian Bridge': 'Trail bridge', 'Bike/Pedestrian Underpass': 'Trail underpass'}.get(r['PathType'])
    n = V(r, 'CommonName'); return t and r['PhysicalJurisdiction'] != 'KAFB' and (named('' if n == 'City Of Albuquerque' else n, t, 'Albuquerque'), t)
def sac(r, c):
    n = TT(V(r, 'TRAIL_NAME')) or TT(V(r, 'FULLSTREET')); 
    if r['STATUS'] != 'Existing': return
    if M(r'class iv', n): return (V(r, 'County') + ' County separated bikeway', 'Separated bikeway')
    if M(r'bike/ped|^ped |access|maint road|\*|^class', n): n = 'American River Bike Trail' if M('jedediah', n) else ''
    return r['STATUS'] == 'Existing' and not M('walk|equest', n) and (named(n, SUP, V(r, 'County') + ' County'), SUP)
def elk(r, c):
    t = {'Bike Lane': BL, 'Multi-Use Path': SUP, 'Park Trail': 'Park trail', 'Bike Route': 'Bike route', 'Cycle Track': 'Separated bikeway', 'Buffered Bike Lane': 'Buffered bike lane', 'Green Painted Bike Lane': BL}.get(r['CATEGORY'])
    return r['ASSET_STATUS'] == 'IN SERVICE' and t and (named('' if t in (SUP, 'Park trail') else near(['elkgrove'], c), t, 'Elk Grove'), t)
def atl(r, c):
    t = {'1': BL, '2': 'Separated bikeway', '3': 'Multi-use trail (greenway)', '4': 'Side path', '5': 'Park trail'}.get(str(r['Facility_type'])); n = V(r, 'Name'); t = 'Multi-use path shared with golf carts' if t and M('golf cart', n) else t; return t and n and (named(n, t, ''), t)
def ath(r, c):
    t = {'Bike Lane': BL, 'Multi-use Trail': SUP, 'Sharrows': 'Shared lane', 'Off-Road Facility': SUP, 'Multi-use Path': SUP}.get(r['Type']); n = re.sub(' Bike Lanes?$', '', V(r, 'Name')); return r['Status'] == 'Existing' and r['ProjectStatus'] != 'Design & ROW' and t and n and (re.sub(' Wide Paved Shoulder$', '', n), 'Paved shoulder' if M('shoulder', n) else t)
def hon(r, c):
    t = {'Shared Roadway': 'Bike route (shared roadway)', 'Climbing Lane': 'Climbing bike lane', 'Shoulder Bikeway': 'Paved shoulder', 'Protected Bike Lane': 'Separated bikeway'}.get(r['Fac_Type'], r['Fac_Type'].capitalize().replace('Shared use path', SUP)); n = V(r, 'Fac_Name'); return r['Owner'] != 'Private' and n and (n, t)
def ral(r, c):
    t = {'SHARROW': 'Shared lane', 'BICYCLE LANE': BL, 'SIDEPATH': 'Side path', 'BUFFERED BIKE LANE': 'Buffered bike lane', 'SEPARATED BIKE LANE': 'Separated bikeway', 'ONE WAY BIKE LANE': BL}.get(r['ExistingFacility'])
    return r['STATUS'] in ('EXISTING', 'COMPLETE') and t and (named(re.sub(r'(?i) (rehab|project)$', '', V(r, 'NAME')), t, 'Raleigh'), t)
def rag(r, c):
    n = V(r, 'TRAIL_NAME'); return r['NETWORK_CLASS'] in ('Greenway Trail', 'Multi-Use Sidepath') and r['OWNER'] != 'Private' and not V(r, 'GWSTATUS').startswith('CLOSED') and r['ST_TYPE'] not in ('Sidewalk', 'Steps') and r['TYPE'] != 'Staff Access' and n and (n, 'Greenway trail' if r['NETWORK_CLASS'] == 'Greenway Trail' else 'Side path')
def cha(r, c):
    t = {'Standard': BL, 'Shoulder': 'Paved shoulder', 'Buffered': 'Buffered bike lane', 'Separated': 'Separated bikeway'}.get(V(r, 'Bike_Lanes')); n = TT(V(r, 'WHOLESTNAME')); return t and n and (n, t)
def jax(r, c):
    t = {'SL': 'Shared lane', 'UN': BL, 'BU': 'Buffered bike lane', 'PR': 'Separated bikeway', 'SU': SUP, 'RE': 'Recreational path'}.get(r['FACILITY_TYPE'])
    if M('constr?uction (underway|pending)|constuction|project is completed', V(r, 'NOTES')): return
    return r['STATUS'] == 'E' and r['OWNER'] != 'P' and t and (named(V(r, 'NAME'), t, 'Jacksonville'), t)
def dal(r, c):
    n = TT(V(r, 'NAME')); w = re.findall(r'\d+', V(r, 'WIDTH'))
    if M('audubon|cedar ridge', n) or w and int(w[-1]) <= 5: return    # nature-centre and narrow walking paths
    return r['STATUS'] == 'Existing' and n and (n if M('trail|loop', n) else n + ' trail', 'Paved trail' if V(r, 'SURFACE') in ('Concrete', 'Asphalt') else 'Trail')
def txd(r, c):
    f = {V(r, 'tcap_bike_ft'), V(r, 'tcap_bike_tf')} - {''}
    t = next((v for k, v in (('track', 'Separated bikeway'), ('path', 'Side path'), ('buffered_lane', 'Buffered bike lane'), ('lane', BL), ('shoulder_bike_lane', 'Shoulder bike lane'), ('shared_lane', 'Shared lane')) if k in f), None)
    h = V(r, 'hsys'); return t and (dict(SL='Loop', SS='Spur', FM='FM', RM='RM', SH='TX', US='US', IH='I', BU='US', BS='TX', BF='FM', UA='US', SA='TX', PR='Park Road', RE='Recreational Road', RR='Ranch Road', FS='FM Spur', RS='RM Spur', PA='PA').get(h, h) + ' ' + (V(r, 'hnum').lstrip('0') or '?') + (' Business' if h in ('BU', 'BS', 'BF') else ''), t)
def bat(r, c):
    t = {'MULTI-USE PATH': SUP, 'TRAIL': 'Trail', 'BIKE BOULEVARD': 'Bicycle boulevard', 'MOUNTAIN TRAIL': MTB, 'BIKE LANE': BL, 'SIDEPATH': 'Side path', 'SEPARATED BIKE LANE': 'Separated bikeway'}.get(r['FACILITY_TYPE']); return r['STATUS'] == 'EXISTING' and t and (named(V(r, 'FACILITY_ROUTE').replace('BREC ', ''), t, 'Baton Rouge'), t)
def irv(r, c): return r['ROADCYCLE'] == 'Yes' and V(r, 'NAME') and (V(r, 'NAME') if M('trail|path|loop', r['NAME']) else V(r, 'NAME') + ' trail', 'Paved trail')
def tac(r, c):
    t = {'Neighborhood Greenway': 'Neighborhood greenway', 'SUP': SUP, 'Bike Lane': BL, 'Separated Bike Lane': 'Separated bikeway', 'SLM': 'Shared lane'}.get(r['bikewaytype']); return r['bikewayphases'] == 'Existing' and t and (named(V(r, 'label') or V(r, 'street'), t, 'Tacoma'), t)
def cga(r, c): return V(r, 'FACTYPE1') and V(r, 'NAME') and (V(r, 'NAME'), std2(V(r, 'FACTYPE1')))
def std2(t): return {'Bike Lane': BL}.get(t, t.capitalize())
def mck(r, c): return r['TrailType'] in ('Segment', 'Link', 'Loop', 'Connection', 'Existing') and V(r, 'LifeCycle') in ('', 'Active', 'ACTIVE') and 'No' not in (r['MTBcycle'], r['Roadcycle']) and V(r, 'TrailName') and (V(r, 'TrailName') if M('trail|path|loop', r['TrailName']) else V(r, 'TrailName') + ' trail', 'Paved trail' if r['SurfType'] == 'Concrete' else 'Trail')
def nhv(r, c):
    t = {'Mixed-Use Path': SUP, 'Bike Lane': 'Buffered bike lane' if M('buffered', r['description']) else BL, 'Two-Way Cycle Track': 'Separated bikeway', 'One-Way Cycle Track': 'Separated bikeway', 'Contra-Flow Bike Lane': 'Contra-flow bike lane'}.get(r['facilitytype']); n = V(r, 'name'); return r['status'] == 'Existing' and t and n and (n, t)
def chs(r, c): return r['STATUS'] == 'Existing' and V(r, 'NAME') and (V(r, 'NAME'), BL if r['TYPE'] == 'Bike Lane' else SUP)
def den(r, c):
    t = {'Bike_Lane': BL, 'Veloway': 'Veloway (bikes only)', 'Shared_Roadway': 'Bike route (shared roadway)', 'Side_Path': 'Side path', 'Trail': SUP, 'Greenbelt_Trail': 'Trail'}.get(r['Trail_Type']); return r['Built'] == 'Y' and t and V(r, 'Streetl_na') and (named(V(r, 'Streetl_na'), t, 'Denton'), t)
CL = {'I': SUP, '1': SUP, 'II': BL, '2': BL, 'III': 'Bike route', '3': 'Bike route', 'IV': 'Separated bikeway'}
def fre(r, c):
    t = CL.get(r['FinalClass']); return r['FinalStatu'] == 'Existing' and t and (named(V(r, 'FinalName'), t, V(r, 'Jurisdicti') or 'Fresno County'), t)
def bak(r, c):
    t = CL.get(V(r, 'CLASS')[-1:]); return r['STATUS'] == 'EXISTING' and 'FUTURE' not in V(r, 'CLASS_REVISION') and t and (named('' if t == SUP else near(['bakers'], c), t, 'Bakersfield'), t)
S1 = ' GIS (public layer)'
H.R[:] = [('san_antonio_tx_bike_facilities', 'City of San Antonio TX bike facilities' + S1, 'sanantonio', sa), ('austin_tx_bicycle_facilities', 'City of Austin TX bicycle facilities' + S1, 'austin', aus),
 ('fort_worth_tx_bikeways', 'City of Fort Worth TX existing bikeways' + S1, 'fortworth', fw), ('el_paso_tx_bike_lanes', 'City of El Paso TX bikeways' + S1, 'elpaso', ep), ('dallas_tx_trails', 'City of Dallas TX park trails' + S1, 'dallast', dal),
 ('irving_tx_trails', 'City of Irving TX trails and paths' + S1, 'irving', irv), ('mckinney_tx_trails', 'City of McKinney TX hike and bike trails' + S1, 'mckinney', mck), ('denton_tx_bikeways', 'City of Denton TX pedestrian and bicycle components' + S1, 'denton', den),
 ('txdot_bicycle_facilities', 'TxDOT existing on-system bicycle facilities' + S1, 'txdot', txd),
 ('baltimore_region_md_bikeways', 'Baltimore Metropolitan Council regional bicycle facilities' + S1, 'baltimore', bal), ('oklahoma_city_ok_trails', 'City of Oklahoma City OK trails' + S1, 'okct', okt), ('oklahoma_city_ok_bike_routes', 'City of Oklahoma City OK bike routes' + S1, 'okcr', okr),
 ('portland_or_bicycle_network', 'City of Portland OR bicycle network (active)' + S1, 'portland', por), ('albuquerque_nm_bikeways', 'City of Albuquerque NM existing bikeways' + S1, 'albuq', abq),
 ('elk_grove_ca_bikeways', 'City of Elk Grove CA bikeways' + S1, 'elkgrove', elk), ('sacramento_region_ca_trails', 'SACOG Sacramento regional trail network (existing)' + S1, 'sacog', sac),
 ('fresno_county_ca_bikeways', 'Fresno COG existing bicycle facilities, Nov 2024' + S1, 'fresno', fre), ('bakersfield_ca_bikeways', 'City of Bakersfield CA existing bikeways' + S1, 'bakers', bak),
 ('atlanta_region_ga_bikeways', 'Atlanta Regional Commission existing bike and trail facilities, Oct 2025' + S1, 'atlanta2', atl), ('atlanta_ga_bikeways', 'Atlanta GA bike and trail facilities, Oct 2025' + S1, 'atlanta', atl),
 ('athens_ga_bikeways', 'Athens-Clarke County GA bike facilities' + S1, 'athens', ath), ('columbus_ga_bike_lanes', 'Columbus GA bike lanes' + S1, 'columbusga', cga), ('honolulu_hi_bikeways', 'City and County of Honolulu existing bikeways 2025' + S1, 'honolulu', hon),
 ('raleigh_nc_bikeways', 'City of Raleigh NC existing bicycle facilities' + S1, 'raleigh', ral), ('raleigh_nc_greenways', 'City of Raleigh NC greenway trails' + S1, 'raleighg', rag), ('charlotte_nc_bike_lanes', 'City of Charlotte NC bike lanes' + S1, 'charlotte', cha),
 ('jacksonville_fl_bikeways', 'City of Jacksonville FL existing bikeway network' + S1, 'jax', jax), ('baton_rouge_la_bikeways', 'City of Baton Rouge LA bike and pedestrian facilities' + S1, 'batonr', bat), ('tacoma_wa_bikeways', 'City of Tacoma WA existing bikeways' + S1, 'tacoma', tac),
 ('new_haven_ct_bikeways', 'City of New Haven CT bike routes and trails' + S1, 'newhaven', nhv), ('charleston_sc_bikeways', 'City of Charleston SC bike lanes and paths' + S1, 'charlestonsc', chs)]
def pts2():
    pts.clear(); E = ', Dec 2026'
    for x in F('unt_racks'):
        a = x['properties']; lo, la = x['geometry']['coordinates']; t = rack('University of North Texas bicycle racks GIS (public layer)' + E, 'Bike rack - University of North Texas'); n = str(a.get('CAPACITY') or '').split('.')[0]
        P('unt', str(a['FID']), la, lo, dict(t, capacity=n) if n.isdigit() and 0 < int(n) < 200 else t)
    for x in F('unt_repair'): a = x['properties']; lo, la = x['geometry']['coordinates']; P('untrep', str(a['FID']), la, lo, rep('University of North Texas bicycle repair stations GIS (public layer)' + E, 'Bike repair station - University of North Texas'))
    for x in F('tulsar'): a = x['properties']; lo, la = x['geometry']['coordinates']; P('tulsaok', str(a['OBJECTID']), la, lo, rack('INCOG, bike racks in Tulsa OK, July 2018 (public layer)' + E, 'Bike rack - Tulsa'))
    P('bullheadaz', 'senior', 35.103214, -114.604145, rack('City of Bullhead City AZ records reply' + E, 'Bike rack - Senior Enrichment Center, 2275 Trane Rd'))
    S = 'Bay Township, MI records reply (address given by email)' + E
    geo2('5045 Boyne City Road, Boyne City, MI 49712', 'Boyne City, MI', 'd23bayr', rack(S, 'Bike rack - Bay Township Hall'), maxkm=16); geo2('5045 Boyne City Road, Boyne City, MI 49712', 'Boyne City, MI', 'd23bayp', rep(S, 'Bike repair station - Bay Township Hall'), maxkm=16)
    print(pts[-2:], bad); q = list(pts); keep, d = near60(q); print('points', len(q), 'new', len(keep))
    if 'ADD' in YY: print('added, dup', add_pts.add(keep, 5))
if __name__ == '__main__':
    H.Y[:] = YY; pts2(); o = [y[5:] for y in YY if y.startswith('only=')]
    if 'NOLINES' in YY: sys.exit()
    if o: H.R[:] = [x for x in H.R if x[0] in o[0].split(',')]
    H.lines()
