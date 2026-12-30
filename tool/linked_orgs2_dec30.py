"""30 Dec 2026: more public layers behind the linked maps (Colorado COTREX, Twin Cities MN, Napa CA, Arlington TX, Lincoln NE, Sarpy NE, Vilas WI).
    python3 tool/linked_orgs2_dec30.py <folder with org3.json and gj/> [write]"""
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'linked_orgs_dec30.py')).read().split("\nif __name__ ==")[0])
_L = json.load(open(IN + 'org3.json')); OB = 'Trail open to bicycles'
if __name__ == '__main__':
    def cot(a):
        b = V(a['bike'])
        if a['type'] != 'Trail' or not (b == 'yes' or re.match(r'\d', b)) or V(a['surface']) == 'snow' or V(a['motorcycle']) == 'yes' or V(a['access']) == 'no' or re.search('nordic|snowshoe|snowmobile', V(a['name']), re.I): return None
        return N(a, 'name', 'name_1'), MU if V(a['surface']) in ('paved', 'asphalt', 'concrete') else OB
    go('colorado_cotrex', 'Colorado Trail Explorer (COTREX), Colorado Parks and Wildlife CO', lines(0, cot))
    MN = {'Multi-Use Trail': MU, 'Sharrow/Shared Lane': SHL, 'Standard Bike Lane': BL, 'Buffered Bike Lane': BUF, 'Protected Bike Lane': CT, 'Bicycle Boulevard': BB, 'Paved Shoulder': SH}
    go('twin_cities_mn', 'Metro Collaborative Trails and Bikeways, Twin Cities MN', lines(11, lambda a: (N(a, 'TRAILNAME', 'TRLSYSNAME') or N(a, 'PARL_RD'), MN.get(V(a['SUMMER_USE']))) if V(a['TRLSTATUS']) == 'Open' and V(a['OWNERTYPE']) != 'Private' and V(a['SURFACETYP']) != 'Snow' and V(a.get('TRAILNAME')) != 'Not Named' else None))
    go('napa_ca_trails', 'Napa County CA trails', lines(5, lambda a: (N(a, 'TrailName'), OB) if 'Bike' in V(a['TrailUseType']) and a['Segment_Status'] == 'Existing' else None))
    go('napa_ca_bike', 'Napa Countywide existing bicycle facilities 2025 CA', lines(7, lambda a: (N(a, 'segment'), {'Bike Lanes (Class II)': BL, 'Bicycle Route (Class III)': RT, 'Bicycle Boulevard (Class III)': BB}.get(V(a['fac_type'])) or (MU if 'Class I)' in V(a['fac_type']) and 'Path' in V(a['fac_type']) else None))))
    go('sarpy_ne', 'Sarpy County NE trails', lines(26, lambda a: (N(a, 'NAME') if re.search('trail|path', V(a['NAME']), re.I) else '', MU) if V(a['OWNEDBY']) != 'Private' else None))
    go('vilas_wi', 'Vilas County WI recreation trails', lines(27, lambda a: (N(a, 'name'), MU if V(a['surftype']) == 'Asphalt' else MTB if 'Bike' in V(a['name']) or 'WinMan' in V(a['name']) else None) if 'Bike' in V(a['type1']) and 'Not Open' not in V(a['description']) and V(a['mtbcycle']) != 'No' and (V(a['surftype']) == 'Asphalt' or re.search('Bike|WinMan', V(a['name']))) and a['ownedby'] != 'Private' else None))
    BP = 'bicycle_parking'; num = lambda v: int(v) if isinstance(v, (int, float)) and v and v > 0 else None; src_ = 'City of Lincoln NE'
    P2(16, lambda a: (BP, 'Bike rack - ' + (V(a['ParkID']) or 'Arlington park'), 'City of Arlington, TX', None), 'City of Arlington TX parks')
    P2(21, lambda a: (BP, 'Bike rack - ' + (V(a['GeneralLoc']) or V(a['BuildingAddr']) or 'Lincoln'), None, num(a['Capacity_Real']) or num(a['Capacity_Potential'])) if a['CurrentUseStatus'] == 'Active' and a['LifeCycleStatus'] == 'Active' and 'Recommended' not in V(a['CrowdsourceType']) and not (a['SurveyDate'] and a['SurveyDate'] < 1420070400000) else None, 'City of Lincoln NE bike rack inventory')
    P2(22, lambda a: (BP, 'Bike rack - ' + (V(a['ParkUnit']) or 'Lincoln park'), 'City of Lincoln, NE', num(a['NumberOfSpaces'])) if a['LifeCycle'] == 'Active' else None, 'City of Lincoln NE parks')
    addpts()
