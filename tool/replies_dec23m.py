"""23 Dec 2026 (night): official bike layers of mid-size cities that had little or nothing of their own in the app (gap scan, part 2).
Existing only; named after the street or trail, or after the city when the layer holds no name."""
import sys; ARGS = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
import replies_dec23l as L0
from replies_dec23l import *
from replies_dec23l import H
YY = ARGS
BB, SBW, PS, SH, RT = 'Buffered bike lane', 'Separated bikeway', 'Paved shoulder', 'Shared lane', 'Bike route'
tr = lambda n: n if not n or M('trail|path|loop|greenway|walk|parkway|route|connect|branch|bikeway', n) else n + ' trail'
def G(typ, table, name, place, ok=lambda r: True, x=''):
    """typ: field with the type; table: value -> label; name: field(s) with the name"""
    def f(r, c):
        t = table.get(V(r, typ)) if typ else table
        if not t or not ok(r): return
        n = next((TT(V(r, k)) for k in name if TT(V(r, k))), '')
        if x and n and t in (SUP, 'Trail', 'Paved trail', 'Greenway trail'): return (tr(n), t)
        return (named(n, t, place), t)
    return f
def st(k, *v): return lambda r: V(r, k) in v
def bel(r, c):
    t = {'SOLID BIKE LANE': BL, 'DASHED BIKE LANE': BL, 'SHARED LANE MARKING BOULEVARD': 'Bicycle boulevard', 'PAVED STRIPED SHOULDER': PS, 'BUFFER RIGHT': BB, 'BUFFERED BIKE LANE LEFT': BB, 'SHARED LANE MARKING': SH, 'BUFFERED BIKE LANE RIGHT': BB}.get(r['TYPE']); return t and (named(near(['bellwa'], c), t, 'Bellingham'), t)
def allen(r, c):
    w = float(V(r, 'WIDTH') or 0); return r['LifeCycleStatus'] == 'Existing Trail' and r['OWNEDBY'] == 'Public' and w >= 8 and r['TrailType'] != 'HOA Trail' and ('Allen multi-use trail', SUP)
def sf(r, c):
    n = TT(V(r, 'TRLNAME')); t = V(r, 'TYPE'); return r['TRLSTAT'] == 'BUILT' and V(r, 'OWNER') != 'PVT' and n and (t.startswith('PAVED') or t == 'UNPAVED WIDE') and (tr(re.sub(r' S/D$| Sub$', '', n)), 'Paved trail' if t.startswith('PAVED') else 'Unpaved trail')
def cle(r, c):
    t = {'BL': BL, 'SUP': SUP, 'BBL': BB, 'BBLVD': 'Bicycle boulevard', 'SBL': SBW, 'PPBL': 'Parking-protected bike lane', '2SBL': SBW, '1SBL': SBW, 'SL': SH, 'SBR': RT, 'CFBL': 'Contra-flow bike lane'}.get(r['GEN_FAC_TYPE']); return t and (named(V(r, 'CBN_LOCAL_NAME'), t, 'Cleveland'), t)
def sav(r, c):
    t = {'BL': BL, 'BP': SUP, 'PS': PS, 'SL': SH}.get(r['Existing']); n = V(r, 'St_Name') or V(r, 'Rt_Name')
    return t and (r['Existing'] != 'SL' or V(r, 'Signed_Rt') == 'Yes') and str(r['Status_Type']) in ('0', '1', '2', '3', '9') and not M('Hunter AAF', V(r, 'Rt_Name')) and not M(r'^([NSEW] )?(Perimeter|Lightning)', n) and (named(n, t, 'Savannah'), t)
def rh(r, c):
    f = V(r, 'Facil_Type'); t = {'Shared Use Path': SUP, 'Park Trail': 'Park trail', 'Bike Lanes': BL, 'Sharrows': SH, 'Paved Shoulders': PS}.get(f.replace('Existing ', '')); return f.startswith('Existing') and t and (named(V(r, 'Project_Name'), t, 'Rock Hill'), t)
def hg(r, c):
    t = {'Shared Use Path/Trail': SUP, 'Signed Shared Roadway': 'Signed bike route', 'Bike Lane': BL, 'Signed Shoulder Bike Route': PS}.get(r['TYPE']); return r['STATUS'] == 'Existing' and t and not M('sidewalk|pedestrian walkway', str(r)) and (named(V(r, 'LOCATION'), t, V(r, 'OWNER').replace(' Development Corporation', '') or 'Houston-Galveston'), t)
def enc(r, c):
    n = V(r, 'TrailName'); return V(r, 'BikesAllowed')[:1] == 'Y' and r['OwnedBy'] != 'Private' and V(r, 'TrailUse') not in ('Pedestrian', 'Pedestrian and Equestrian') and n and n != 'Not Named' and 'San Elijo' not in n and (tr(n), 'Paved trail' if r['TreadType'] in ('Concrete', 'Asphalt') else 'Trail open to bicycles')
def fut(r, c): n = V(r, 'TrailName'); return r['Bike'] == 'True' and r['Moto'] != 'True' and r['Quad'] != 'True' and n and (n, 'Trail open to bicycles')
def ups(r, c): n = V(r, 'Name'); return r['Status'] == 'Existing' and r['Infrastruc'] == 'Shared-Use Path' and n and (tr(n), SUP)
def cas(r, c): n = TT(V(r, 'PATHWAY_NAM')).replace('Mountail', 'Mountain'); return str(r['PATHWAY_TYP']) == '2' and str(r['PATHWAY_STATUS']) == '1' and n and (named(n, SUP, ''), 'Multi-use pathway')
def tig(r, c): return {'Local multi-use path': ('Tigard local multi-use path', SUP), 'Regional multi-use path': ('Tigard regional multi-use path', SUP)}.get(V(r, 'BIKEMODE'))
def nam(r, c):
    t = {'Bike Lane': BL, 'Pathway': SUP, 'Trail': 'Trail', 'Connector': SUP, 'Signed/Marked Shared Roadway': 'Signed bike route'}.get(V(r, 'FTR_TYP')); n = V(r, 'OVPATHNAME'); return r['STATUS'] == 'Active' and r['OWNER'] in ('Nampa', 'State', 'Federal') and t and (n or 'Nampa ' + t[0].lower() + t[1:], t)
def mar(r, c): n = V(r, 'Name').replace('(', ''); n = n if n.count(')') == 0 else n.replace(')', ''); return r['Status'] == 'Existing' and n and (tr(n), SUP)
def ced(r, c): n = V(r, 'TrailID').strip(); return n and not M('Preserve', n) and 'Existing' in r['TypeText'] and (n, BL if 'Lanes' in r['TypeText'] else SUP if 'Shared' in r['TypeText'] else 'Off-street trail')
def rok(r, c): return r['status'] == 'EXISTING' and V(r, 'owner').startswith(('City', 'Town')) and {'Class1': ('Rocklin shared-use path', SUP), 'Class2': ('Rocklin bike lane', BL), 'Class3': ('Rocklin bike route', RT)}.get(V(r, 'class'))
def bis(r, c): return {'EXISTING': ('Bismarck multi-use trail', SUP), 'EXISTING MTN BIKE': ('Bismarck mountain bike trail', MTB)}.get(V(r, 'TYPE'))
def frc(r, c):
    t = V(r, 'Trail_Type'); return t.startswith('Existing') and V(r, 'Status') != 'CLOSED' and V(r, 'Mtn_Biking') != 'NO' and (tr(V(r, 'Trail_Name')) or 'Frederick town trail', 'Paved trail' if V(r, 'Surface_Type') == 'CONCRETE' else 'Trail')
S1 = ' GIS (public layer)'
LA = {'Lane': BL, 'Sharrowed Route': SH, 'Route': RT, 'Protected Bike Lane': SBW, 'Buffer Bike Lane': BB, 'Path': SUP, 'Bicycle Friendly Street': 'Bicycle friendly street'}
H.R[:] = [
 ('savannah_ga_bikeways', 'SAGIS, existing bikeways in Savannah and Chatham County GA' + S1, 'savannah', sav), ('abilene_tx_bike_lanes', 'City of Abilene TX current bike lanes' + S1, 'abilene', lambda r, c: r['STATUS'] == 2 and V(r, 'PROJ_NAME') and (V(r, 'PROJ_NAME'), BL)),
 ('richardson_tx_trails', 'City of Richardson TX trails' + S1, 'richardson', lambda r, c: r['EXISTING'] == 'Yes' and r['TRAILTYPE'] == 'Multi-Use' and r['LIFECYCLE'] == 'Active' and r['ROADCYCLE'] != 'No' and V(r, 'NAME') and (tr(V(r, 'NAME')), SUP)),
 ('broken_arrow_ok_trails', 'City of Broken Arrow OK bicycle trails' + S1, 'brokenarrow', lambda r, c: V(r, 'Name') and (tr(V(r, 'Name')), 'Bicycle trail or route')),
 ('las_cruces_nm_bikeways', 'Mesilla Valley MPO NM bicycle facilities' + S1, 'lascruces', G('Type_of_Bike_Lane', {'Unbuffered Bike Lane': BL, 'Multi-use': SUP, 'Share the Road': RT, 'Shoulder': PS, 'Buffered Bike Lane': BB}, ['Road_Name'], 'Las Cruces')),
 ('las_cruces_nm_paths', 'Mesilla Valley MPO NM multi-use paths' + S1, 'lascruces3', lambda r, c: V(r, 'Trail_Name') and (named(V(r, 'Trail_Name'), SUP, ''), SUP)),
 ('tyler_tx_bike_trails', 'City of Tyler TX bike trails' + S1, 'tyler', lambda r, c: r['MTBCYCLE'] == 'Yes' and V(r, 'NAME') and (TT(V(r, 'NAME')), 'Trail open to bicycles')),
 ('sandy_springs_ga_bike_network', 'City of Sandy Springs GA on-street bike network' + S1, 'sandysp', G('Ex_BikeFac', {'Bike Lane': BL, 'Sharrows': SH, 'Bikeable Shoulder': PS}, ['StreetName'], 'Sandy Springs')), ('allen_tx_trails', 'City of Allen TX trails (public, 8 ft or wider)' + S1, 'allen', allen),
 ('johns_creek_ga_bikeways', 'City of Johns Creek GA bicycle facilities' + S1, 'johnscreek', G('LaneType', {'In Lane': BL, 'Share the Road Sign - Bike Lane': BL}, ['RoadName'], 'Johns Creek', st('Status', 'Active'))),
 ('edmond_ok_bikeways', 'City of Edmond OK bike trails and routes (complete)' + S1, 'edmond', G('SUBTYPE', {'Multi-use Trail': SUP, 'On-street Wayfinding': 'Signed bike route', 'Sidepath': 'Side path', 'Shared Lane': SH, 'MTB Trail': MTB, 'Bike Lane': BL}, ['NAME'], 'Edmond', st('STATUS', 'Complete'))),
 ('nampa_id_pathways', 'City of Nampa ID bike routes and pathways' + S1, 'nampa', nam), ('meridian_id_pathways', 'City of Meridian ID pathways network (existing)' + S1, 'meridian', lambda r, c: r['Status'] == 'Existing' and V(r, 'Coming_Soon') != 'Yes' and not M('propos', V(r, 'Notes')) and {'Existing Pathway': ('Meridian pathway', SUP), 'On Street Route': ('Meridian on-street bike route', RT)}.get(r['Typ_Parks'])),
 ('bellingham_wa_marked_lanes', 'City of Bellingham WA marked bike lanes' + S1, 'bellingham', bel), ('st_joseph_mo_trails', 'City of St. Joseph MO paved trails' + S1, 'stjoe', lambda r, c: not M('unfinished', V(r, 'Description')) and V(r, 'Name') and (tr(V(r, 'Name')), 'Paved trail')),
 ('gastonia_nc_greenways', 'City of Gastonia NC existing greenway trails' + S1, 'gastonia', lambda r, c: r['PROJSTAT'] == 'Existing' and r['OWNERSHIP'] != 'private' and M('greenway|branch trail|rankin|rivers', V(r, 'PROJNAME')) and (V(r, 'PROJNAME'), 'Greenway trail')),
 ('santa_fe_nm_trails', 'City of Santa Fe NM trail system (built, paved or wide)' + S1, 'santafe', sf), ('missoula_mt_bikeways', 'City of Missoula MT greenways and bike lanes' + S1, 'missoula', G('BikeFacility', {'Lane': BL, 'Buffered Lane': BB, 'Greenway': 'Neighborhood greenway', 'Cycletrack': SBW}, ['RoadLabel', 'StreetName'], 'Missoula')),
 ('flagstaff_az_bikeways', 'City of Flagstaff AZ bikeways map' + S1, 'flagstaff', G('Bikeways_map', {'Bike lanes': BL, 'Route': RT, 'Shoulder': PS, 'Shared lane markings': SH, 'SLM/bike lane': BL}, ['Street_name'], 'Flagstaff')), ('flagstaff_az_trails', 'City of Flagstaff AZ trails open to bicycles' + S1, 'flagfuts', fut),
 ('rancho_cordova_ca_bikeways', 'City of Rancho Cordova CA bikeways (existing)' + S1, 'ranchoc', G('CATEGORY', {'BL': BL, 'BP': SUP, 'BR': RT, 'SHARROW': SH, 'DESIGNATED': RT, 'CYCLE TRACK': SBW}, ['LOCATION'], 'Rancho Cordova', lambda r: V(r, 'STATUS') == 'Existing' and not M('not (yet )?exist|public proposal|does not|future', V(r, 'NOTES') + V(r, 'CONDITION') + V(r, 'LOCATION')))),
 ('bismarck_nd_trails', 'City of Bismarck ND multi-use trails (existing)' + S1, 'bismarck1', bis), ('frederick_co_trails', 'Town of Frederick CO existing trails' + S1, 'frederickco', frc),
 ('los_angeles_ca_bikeways', 'LADOT City of Los Angeles bikeways' + S1, 'lacity', G('Bikeway', LA, ['ST_NAME'], 'Los Angeles', lambda r: r.get('Project_Type') != 'DOWNGRADE')), ('cleveland_oh_bikeways', 'City of Cleveland OH existing bikeways' + S1, 'cleveland', cle),
 ('rock_hill_sc_bikeways', 'City of Rock Hill SC existing bike facilities' + S1, 'rockhill', rh), ('putnam_county_ny_trailway', 'Putnam County NY trailway (existing)' + S1, 'putnamny', lambda r, c: r['STATUS'] == 'Existing' and V(r, 'NAME') and (V(r, 'NAME'), 'Paved trail' if r['SURFACE'] == 'Asphalt' else SUP)),
 ('encinitas_ca_trails', 'City of Encinitas CA trails, bikes allowed' + S1, 'encinitas', enc), ('greenville_sc_bike_lanes', 'City of Greenville SC street bike facilities' + S1, 'greenvsc', G('FACILITY_TYPE', {'Bike Lane': BL, 'Shared Lane': SH, 'Protected Cycle Track': SBW}, ['STREET_NAME'], 'Greenville', st('STATUS', 'Existing', 'Exisiting'))),
 ('upstate_sc_greenways', 'Upstate Greenways and Trails Alliance SC, existing shared-use paths' + S1, 'upstate', ups), ('greenville_nc_greenways', 'City of Greenville NC greenways' + S1, 'greenvncg', lambda r, c: V(r, 'EXST_NAME') and (V(r, 'EXST_NAME'), 'Greenway trail')),
 ('cedar_park_tx_trails', 'City of Cedar Park TX trail network (existing)' + S1, 'cedarpark', ced), ('round_rock_tx_trails', 'City of Round Rock TX trails' + S1, 'roundrock', lambda r, c: r['STATUS'] == 'OPEN' and (V(r, 'DESIGN_USE') == 'SHARED USE' or float(V(r, 'WIDTH') or 0) >= 8) and 'Golf' not in V(r, 'TRAIL_SEGMENT_NAME').title() and V(r, 'DESIGN_USE') not in ('HIKE', 'COMPETITIVE') and V(r, 'TRAIL_SEGMENT_NAME') and M('trail', V(r, 'TRAIL_SEGMENT_NAME')) and (TT(V(r, 'TRAIL_SEGMENT_NAME')), SUP)),
 ('great_falls_mt_trails', "River's Edge Trail, City of Great Falls MT" + S1, 'greatfallst', lambda r, c: V(r, 'Trail_Segment') and not M('sidewalk|foot only|single track hiking|sulphur', str(r)) and ("River's Edge Trail", 'Paved trail' if V(r, 'Surface_Type') in ('asphalt', 'concrete', 'paved') else 'Unpaved trail')),
 ('marietta_ga_trails', 'City of Marietta GA trails (existing)' + S1, 'marietta', mar), ('ocala_fl_bike_lanes', 'City of Ocala FL bike lanes' + S1, 'ocala', G('TYPE', {'Designated': BL, 'Undesignated': PS}, ['STREET'], 'Ocala')),
 ('casper_wy_pathways', 'City of Casper WY pathways' + S1, 'casper', cas), ('rocklin_ca_bikeways', 'City of Rocklin CA bikeways and trails (existing)' + S1, 'rocklin', rok), ('houston_galveston_tx_bikeways', 'H-GAC regional bikeways, Houston-Galveston TX (existing)' + S1, 'hgac', hg),
 ('galveston_tx_bike_routes', 'City of Galveston TX bicycle routes (existing)' + S1, 'galveston', G('TYPE', {'Signed Shared': 'Signed bike route', 'Bike Lanes': BL, 'Shared Use': SUP, 'Signed Shoulder': PS}, ['STREET'], 'Galveston', st('STATUS', 'Existing'))),
 ('smyrna_ga_trails', 'City of Smyrna GA trails' + S1, 'smyrna', lambda r, c: V(r, 'name') and (tr(V(r, 'name')), SUP)), ('west_sacramento_ca_bikeways', 'City of West Sacramento CA bike paths (existing)' + S1, 'westsac2', G('PATH_TYPE', {'On-Street Bike Lane': BL, 'Off-Street Bike Path': SUP, 'Low-Speed Street': RT, 'Unpaved Trail': 'Unpaved trail'}, ['BIKE_PATH', 'FULLSTREET'], 'West Sacramento', st('STATUS', 'Existing'))),
 ('grapevine_tx_trails', 'City of Grapevine TX trails' + S1, 'grapevine', lambda r, c: V(r, 'Name') and (tr(V(r, 'Name')), 'Trail')), ('tigard_or_paths', 'City of Tigard OR multi-use paths' + S1, 'tigard', tig),
 ('grand_island_ne_trails', 'Grand Island NE trails (in service)' + S1, 'grandisland', lambda r, c: r['STATUS'] == 'In Service' and V(r, 'NAME') and (('Grand Island on-street bike route', RT) if r['NAME'].startswith('On Street') else (V(r, 'NAME'), SUP)))]
def pts3():
    pts.clear(); E = ', Dec 2026'
    for x in F('reddingr'):
        a = x['properties']; lo, la = x['geometry']['coordinates']; t = rack('City of Redding CA bicycle racks GIS (public layer)' + E, 'Bike rack - ' + (V(a, 'NAME') or 'Redding')); n = V(a, 'NUMSPACES')
        if V(a, 'CONDITION') != 'Unusable': P('reddingca', str(a['OBJECTID']), la, lo, dict(t, **({'capacity': n} if n.isdigit() and int(n) else {}), **({'covered': V(a, 'COVERED').lower()} if V(a, 'COVERED') in ('Yes', 'No') else {})))
    for x in F('ladotrep'): a = x['properties']; lo, la = x['geometry']['coordinates']; P('ladotrep', str(a['OBJECTID']), la, lo, rep('LADOT bike repair stations GIS (public layer)' + E, 'Bike repair station - ' + (V(a, 'Street') or V(a, 'Community'))))
    q = list(pts); keep, d = near60(q); print('points', len(q), 'new', len(keep), collections.Counter(p[3]['amenity'] for p in keep))
    if 'ADD' in YY: print('added, dup', add_pts.add(keep, 5))
if __name__ == '__main__':
    H.Y[:] = YY; pts3(); o = [y[5:] for y in YY if y.startswith('only=')]
    if o: H.R[:] = [x for x in H.R if x[0] in o[0].split(',')]
    H.lines()
