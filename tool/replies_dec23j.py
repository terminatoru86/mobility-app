"""23 Dec 2026 (night): West Michigan official layers (Grand Rapids, Grand Valley region, Muskegon, Ottawa County, SW Michigan), found
while looking for the GIS behind the Wyoming MI and Alpine Township replies. Existing, not proposed. Plus racks from replies."""
import sys; YY = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
import replies_dec23i as H
from replies_dec23i import *
def gr(r, c):
    t = {'Bike Lane': BL, 'Sharrow': 'Shared lane', 'Raised Bike Lane': 'Raised bike lane', 'Advisory Bike Lane': 'Advisory bike lane', 'Off St Bike Lane': 'Off-street bike lane'}.get(r['Type']); return t and (V(r, 'Road'), t)
def ssp(r, c): return 'stairs' not in V(r, 'Segment_Name').lower() and (T(V(r, 'Segment_Name')), SUP)
def grm(r, c):
    n = V(r, 'Trail_Name')
    if 'SUP' not in (r['L_ROW'], r['R_ROW'], r['Trail_Type']) or V(r, 'Source') == 'PLA': return    # 'PLA' = drawn from a plan, may be unbuilt
    return (n or 'West Michigan shared-use path', SUP)
def grm2(r, c): return V(r, 'Trail_Name') and (V(r, 'Trail_Name'), 'Unpaved shared-use path')
def grr(r, c):
    s = {r['L_Road'], r['R_Road']}; return ('West Michigan bike lane', BL) if 'BL' in s else ('West Michigan shared lane', 'Shared lane') if 'SLM' in s else None
def mus(r, c):
    t = {'0': 'Side path', '1': SUP, '2': 'Boardwalk', '3': 'Protected bike lane', '4': BL, '5': 'Shared lane', '6': 'Natural surface trail'}.get(r['Facility_Type'])
    return r['Trail_Status'] == '0' and t and not M(r'\(\w+#\d+\)|propos', V(r, 'Trail_Name') + V(r, 'Comments')) and (V(r, 'Trail_Name') or 'Muskegon area ' + t.lower(), t)
def ott(r, c):
    if V(r, 'Status') not in ('Existing', ''): return
    t = {'Separated Pathway/Shared Use Path': SUP, 'Paved Shoulder': 'Paved shoulder', 'Sharrow': 'Shared lane', 'On-Street Bike Lane': BL}.get(V(r, 'RouteType')); m = V(r, 'Municipality'); return t and (('Ottawa County ' if not m.endswith('County') else 'West Michigan ') + {SUP: 'pathway', 'Paved shoulder': 'paved shoulder', 'Shared lane': 'shared lane', BL: 'bike lane'}[t] + (', ' + m if m else ''), t)
def swm(r, c):
    n, t = V(r, 'FENAME'), V(r, 'TYPE_2')
    if not n or not M('shared use|urban path', t) or M('not built|question|cemet', t + V(r, 'Symbol')): return
    return (T(n).replace('Lawence', 'Lawrence'), 'Unpaved shared-use path' if M('unimproved', t) else SUP)
H.R[:] = [
 ('grand_rapids_mi_bike_lanes', 'City of Grand Rapids MI bike lanes GIS (public layer)', 'gr_type', gr), ('grand_rapids_mi_shared_paths', 'City of Grand Rapids MI sidewalk shared paths GIS (public layer)', 'gr_ssp', ssp),
 ('muskegon_mi_trails', 'WMSRDC Muskegon area non-motorized network GIS (existing)', 'musk', mus),
 ('grand_region_mi_paths', 'Grand Region Bicycle Map GIS, improved shared-use paths, 2017', 'grm1', grm), ('ottawa_county_mi_pathways', 'Ottawa County MI non-motorized pathways GIS (existing)', 'ott0', ott),
 ('grand_region_mi_unpaved', 'Grand Region Bicycle Map GIS, unimproved shared-use paths, 2017', 'grm2', grm2), ('grand_region_mi_lanes', 'Grand Region Bicycle Map GIS, on-road bikeways, 2017', 'grm3', grr),
 ('southwest_mi_paths', 'Southwest Michigan Planning Commission non-motorized paths GIS (existing)', 'swm', swm)]
def pts2():
    pts.clear(); E = ', Dec 2026'
    for x in F('gr_rep'): a = x['properties']; lo, la = x['geometry']['coordinates']; P('grandrapidsmi', a['AssetID'], la, lo, rep('City of Grand Rapids MI bike repair stations GIS (public layer)' + E, 'Bike repair station' + (' and pump' if a['Pump'] == 'Yes' else '') + ' - ' + V(a, 'Location')))
    for x in F('stj_rack'): a = x['properties']; lo, la = x['geometry']['coordinates']; P('stjosephmi', str(a['OBJECTID']), la, lo, dict(rack('Southwest Michigan Planning Commission, bike racks in St. Joseph MI (public layer)' + E, 'Bike rack - ' + V(a, 'Location')), **({'capacity': str(a['Est_Capacity'])} if a['Est_Capacity'] else {})))
    S_ = 'City of Colfax IA records reply (map, fitted to streets)' + E
    for i, (la, lo) in enumerate([(41.67875, -93.245938), (41.677565, -93.246307), (41.677908, -93.244827), (41.677694, -93.24516), (41.677738, -93.244885), (41.677216, -93.245098)]): P('colfaxia', str(i), la, lo, rack(S_, 'Bike rack, downtown Colfax'))
    P('colfaxia', 'lib', 41.6769332, -93.2463161, rack(S_, 'Bike rack - Colfax Public Library'))
    for k, n, la, lo, s in [('solonoh', 'Solon Community Center (5 racks)', 41.3776474, -81.4289127, 'City of Solon OH'), ('bridgmanmi', 'Weko Beach', 41.9412672, -86.5829082, 'City of Bridgman MI'), ('northfieldil', 'Clarkson Park', 42.1008084, -87.7759887, 'Northfield Park District IL'), ('northfieldil', 'Willow Park', 42.1035612, -87.7789425, 'Northfield Park District IL')]: P(k, n, la, lo, rack(s + ' records reply (place named in the records, located by name)' + E, 'Bike rack - ' + n))
    P('bihonps', 'vc', 45.641335, -113.643397, dict(rack('Big Hole National Battlefield (NPS) reply, visitor center' + E, 'Bike rack - visitor center, near the flagpole'), capacity='8'))
    q = list(pts); keep, d = near60(q); print('points', len(q), 'new', len(keep), [h[3].get('source') for _, h in d][:5])
    if 'ADD' in YY: print('added, dup', add_pts.add(keep, 5))
if __name__ == '__main__': pts2(); H.Y[:] = YY; H.lines()
