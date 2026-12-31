"""30 Dec 2026, public GIS layers linked in portal answers (records releases): Tallahassee-Leon County FL (Bike Tallahassee racks and bikeways), Park City UT rack inventory (Summit County UT answer),
Villa Park IL (racks; DuPage regional trails), Sherman TX park trails, Celina TX public spine and park trails. Left out: proposed, private, temporary racks, community (HOA) connectors, La Porte TX trail plan (unnamed).
python3 tool/maps_dec30al.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nS = 'City of Dublin")[0]
exec(_h)
BL = 'Bike lane'
S = 'Tallahassee-Leon County FL open data, Bike Tallahassee places (linked in records reply PRR 2026-1662), Dec 2026'
KT = {'wave': 'wave', 'undul': 'wave', 'grid': 'wall_loops', 'locker': 'lockers'}
for x in L('talla_pl'):
    p = x['properties']; d = s_(p['Description']); o, a = x['geometry']['coordinates'][:2]
    if s_(p.get('Status')) not in ('Active', '') or not (s_(p['Place_Type']) == 'Bike Parking' or 'Rack' in d): print('  skip', p['Name'], p['Place_Type'], d, p.get('Status')); continue
    ty = next((v for k, v in KT.items() if k in d.lower()), 'stands'); c = s_(p['Bike_Spaces_Count'])
    t = R_((('Bike lockers, ' if ty == 'lockers' else 'Bike rack, ') + s_(p['Name'])) if not re.search('(?i)bike|bicycle', s_(p['Name'])) else s_(p['Name']), None, S, c if c.isdigit() and c != '0' else None, ty)
    if 'Covered' in d: t['covered'] = 'yes'
    point(a, o, t)
S = 'Park City UT bicycle parking inventory (linked in the Summit County UT records reply), Dec 2026'
for x in L('parkcity_rk'):
    p = x['properties']; o, a = x['geometry']['coordinates'][:2]
    if 'emporary' in (s_(p['bike_parki']) + s_(p['notes']).lower()) or 'TEMPORARY' in s_(p['notes']): continue
    n = s_(p['establishm']); point(a, o, R_('Bike rack, ' + (n[0].upper() + n[1:] if n else 'Park City'), None, S, s_(p['parking_sp']) if s_(p['parking_sp']).isdigit() and s_(p['parking_sp']) != '0' else None, 'wave' if p['bike_parki'] == 'Wave' else 'stands'))
S = 'Village of Villa Park IL bike and pedestrian amenities GIS (linked in records reply 26-3039), Dec 2026'
for x in L('villa_fac'):
    p = x['properties']; o, a = x['geometry']['coordinates'][:2]
    if p['Facility_Type'] == 'Bicycle Parking' and p['STATUS'] == 'Existing':
        n = s_(p['Facility_Parent']).strip('_ '); st = s_(p['STREET']).strip('_ ')
        point(a, o, R_('Bike rack, ' + (n or (st + ' ' + s_(p['STTY']).strip('_ ') if st else 'Villa Park')), 'Village of Villa Park', S))
addpts()
go('villa_park_il', 'DuPage County regional trails GIS published by the Village of Villa Park IL (records reply 26-3039), Dec 2026', LN('villa_tr', lambda p: (s_(p['SysDes']) + ', ' + s_(p['FacName']) if s_(p['FacName']) in ('Main Stem', 'Aurora Branch', 'Elgin Branch', 'Geneva Spur', 'Batavia Spur') else s_(p['FacName']),
    RT if p['FacType'] == 'Bike Route' else BL if p['FacType'] == 'Bike Lane' else 'Paved shoulder' if 'Shoulder' in s_(p['FacType']) else MU) if s_(p['Status']) in ('Existing', '') and s_(p['FacName']) else None))
def tl(f):
    def g(p):
        if s_(p.get('BUILT_STAT')) == 'PROPOSED' or s_(p.get('CUSTODIAN')) == 'PRIVATE' or s_(p.get('FCLTY_STATUS')) == '0': return None
        n = (s_(p.get('TRAIL_NAME')) or s_(p.get('FULLNAME'))) if f == MU else s_(p.get('FULLNAME'))
        if not n or 'emetery' in n.lower(): return None
        n = TT(n.title()) if n.isupper() else n
        return (n + (' path' if f == MU and not re.search('(?i)trail|path|connector', n) else ''), f)
    return g
X = []
for i, f in ((0, MU), (1, 'Neighborhood greenway'), (2, RT), (3, BL), (4, 'Buffered bike lane'), (5, 'Protected bike lane'), (6, 'Paved shoulder')): X += LN(f'talla_{i}', tl(f))
go('tallahassee_leon_fl', 'Tallahassee-Leon County FL open data, Bike Tallahassee facilities (linked in records reply PRR 2026-1662), Dec 2026', X)
go('sherman_tx', 'City of Sherman TX hike and bike trails GIS (records reply R008974-112326), Dec 2026', LN('sherman_tr', lambda p: (s_(p['NAME']) + ('' if 'rail' in s_(p['NAME']) else ' trail'), MU) if p['STATUS'] == 'Existing' and s_(p['NAME']) else None))
def cel(p):
    t, n, c = s_(p['Type']), re.sub(r'\s+', ' ', s_(p['TrailName'])), s_(p['Category'])
    if not n or not ('Master' in t or 'Thoroughfare' in t or 'Old Celina Park' in n or 'Thoroughfare' in c): return None
    n = re.sub(r'^Master Trail - ', '', n); return (re.sub(r' -(?=[SG])', ' - ', n), MU)
go('celina_tx', 'City of Celina TX trails GIS (records reply PR-2026-1149), Dec 2026', LN('celina_tr', cel))
