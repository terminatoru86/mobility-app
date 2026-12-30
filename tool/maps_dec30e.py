"""30 Dec 2026: Bismarck ND racks and lanes, Thousand Oaks CA bike lanes, Glendora CA bikeways: public layers named in answers written inside the quoted request.
    python3 tool/maps_dec30e.py <folder of linked_layers> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30b.py')).read().split("\nif __name__ ==")[0]
exec(_h)
A2 = '/home/claude/att2/'
def sp(f): return [(x['attributes'], [(q[0], q[1]) for q in p]) for x in json.load(open(A2 + f))['features'] for p in (x.get('geometry') or {}).get('paths', []) if len(p) > 1]
n = 0
for x in json.load(open(A2 + 'bis_racks.json'))['features']:
    a, g = x['attributes'], x.get('geometry') or {}
    if a['public_'] == 'NO' or a['ownership'] == 'PRIVATE' and a['public_'] != 'YES' or not g.get('x'): continue
    t = {'amenity': 'bicycle_parking', 'bicycle_parking': {'WAVE': 'wave', 'WHEELWELL': 'wall_loops', 'SCHOOLYARD': 'rack'}.get(a['type'], 'stands'), 'name': 'Bike rack', 'operator': 'Bismarck-Mandan MPO', 'access': 'yes', 'source': 'Bismarck ND public bike rack layer (linked in a records reply), Dec 2026'}
    if a.get('capacity'): t['capacity'] = str(int(a['capacity']))
    if a['covered'] == 'YES': t['covered'] = 'yes'
    point(g['y'], g['x'], t); n += 1
print('Bismarck racks', n)
rack(37.285266, -109.556471, 'Bike rack, Bluff town property', 'Town of Bluff', 'Town of Bluff UT records reply (point sent by the town), Dec 2026')
addpts()
go('bismarck_nd', 'Bismarck-Mandan ND', [('', BL if a['TYPE'] == 'Bike Lane' else 'Shared lane markings', c) for a, c in sp('bis_lanes.json')], True)
go('bismarck_nd_paths', 'Bismarck-Mandan ND', [(V(a['TrailName']) if V(a['TrailName']) and 'Nature' not in V(a['TrailName']) else ('Bismarck mountain bike trail' if 'MTN' in a['TYPE'] else 'Bismarck-Mandan multi-use trail'), MTB if 'MTN' in a['TYPE'] else MU, c) for a, c in sp('bis_trails.json') if 'EXISTING' in V(a['TYPE']) and 'Nature' not in V(a['TrailName'])])
go('thousand_oaks_ca', 'City of Thousand Oaks CA', [('', {'CLASS 1': MU, 'CLASS 2': BL, 'CLASS 3': RT}[a['BW_TYPE']], c) for a, c in sp('to_lanes.json') if a['STATUS'] == 'EXISTING'], True)
go('glendora_ca', 'City of Glendora CA', [(TT(V(a['Name'])), BL if 'Class 2' in a['FolderPath'] else RT, c) for a, c in sp('gl_0.json')])
go('thousand_oaks_ca_cosca', 'Conejo Open Space Conservation Agency, Thousand Oaks CA', [(V(a['trail_name']) + ('' if re.search('trail|path|road|track|loop', V(a['trail_name']), re.I) else ' Trail'), 'Unpaved trail', c) for a, c in sp('to_cosca.json') if V(a['trail_name']) and 'multiple' in V(a['trail_use_']) and a['trail_mate'] == 'Existing Trail' and not bad(V(a['trail_name']))])
