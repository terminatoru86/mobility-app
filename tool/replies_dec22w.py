"""22 Dec 2026 (night): racks, lockers and repair stands from the official maps linked in the replies."""
import sys, json, re, warnings; warnings.filterwarnings('ignore')
X = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
from replies_dec22 import rack, add_pts
from replies_dec21 import P, pts, bad
from replies_dec16 import rep
import glob
pts.clear()
def V(r, k):
    v = r.get(k); v = '' if v is None else re.sub(r'\s+', ' ', str(v)).strip(); return '' if v in ('None', 'nan', '<Null>', 'N/A') else v
M = lambda rx, s: re.search(rx, s or '', re.I)
def num(v):
    try: v = float(v); return str(int(v)) if 0 < v < 400 else None
    except Exception: return None
def nm(b, w): return b + (' - ' + w[:70] if w and not M(r"can't|\?", w) else '')
priv = lambda s: 'customers' if M('private', s) else None
L = [
 ('ea428c1f6e9b', 'lincolnne', 'City of Lincoln NE bike racks', lambda r, s: rack(s, nm('Bike lockers' if M('locker', V(r, 'RackType')) else 'Bike rack', V(r, 'GeneralLoc'))) if V(r, 'LifeCycleStatus') == 'Active' and V(r, 'CurrentUseStatus') != 'Removed' and not M('Recommend', V(r, 'CrowdsourceType')) else None),
 ('4b87afdf7310', 'uiucil', 'Bike at Illinois bike parking (University of Illinois, Champaign, Urbana)', lambda r, s: rack(s, nm('Bike rack', V(r, 'RackNearBuilding') or V(r, 'RackLocationDesc')), capacity=num(V(r, 'RackCapacity')), access=priv(V(r, 'RackOwner'))) if V(r, 'RackStatus') in ('A', 'Active') else None),
 ('aa242a31b7b6', 'columbusoh', 'City of Columbus OH bike parking', lambda r, s: rack(s, nm('Bike lockers' if V(r, 'Type') == 'Locker' else 'Bike rack', V(r, 'Street').title()), capacity=num(V(r, 'Capacity'))) if V(r, 'Status') == 'Active' and V(r, 'StatusLifeCycle') != 'Retired' else None),
 ('8dc915087200', 'psupa', 'Penn State bicycle facilities map', lambda r, s: rack(s, nm('Bike rack', V(r, 'BLDG_NAME_')), covered='yes' if V(r, 'Covered') == 'Yes' else None) if V(r, 'VERIFIED') == 'VERIFIED' else None),
 ('e4433b56f89c', 'ufgainesvillefl', 'University of Florida bicycling map', lambda r, s: rack(s, nm('Bike rack', re.sub(r'\s*\d+$', '', V(r, 'RackID'))), capacity=num(V(r, 'BikeCapacity')))),
 ('ec86d8e27cb4', 'saintpaulmn', 'City of Saint Paul MN bike racks', lambda r, s: rack(s, nm('Bike rack', V(r, 'ParkName') or V(r, 'OnStreet')), capacity=num(V(r, 'MaxSpaces'))) if V(r, 'Status') == 'Active' else None),
 ('67dcde38dd7b', 'lakewoodco', 'City of Lakewood CO bike parking', lambda r, s: rep(s, 'Bike repair station') if V(r, 'Type') == 'Repair Station' else rack(s, 'Bike lockers' if V(r, 'Type') == 'Bike Locker' else 'Bike rack', capacity=num(V(r, 'Capacity')))),
 ('b6f595d3ce17', 'capecodma', 'Cape Cod Commission bike rack inventory', lambda r, s: rack(s, nm('Bike rack', V(r, 'Location')), capacity=num(V(r, 'NumberSpaces')))),
 ('c3736c501ff4', 'tallahasseefl', 'Bike Tallahassee places (City of Tallahassee / Leon County)', lambda r, s: rep(s, V(r, 'Name') or 'Bike repair station') if M('repair|fix', V(r, 'Description')) and not M('shop', V(r, 'Description')) else rack(s, V(r, 'Name') or 'Bike rack', capacity=num(V(r, 'Bike_Spaces_Count'))) if M('rack|parking|locker', V(r, 'Description')) else None),
 ('878588f739a6', 'buffalony', 'GBNRTC Regional Bike Network, Buffalo NY', lambda r, s: rep(s, 'Dero Fix-It stand') if M('fix', V(r, 'Category')) else rack(s, 'Bike rack')),
 ('45d478a2d4fb', 'uvmvt', 'University of Vermont bicycle parking', lambda r, s: rack(s, 'Bike rack - UVM', capacity=num(V(r, 'CAPACITY'))) if not M('share', V(r, 'STYLE')) else None),
 ('600fe85c52eb', 'uvmvt', 'University of Vermont bicycle parking', lambda r, s: rack(s, 'Covered bike parking - UVM', covered='yes')),
 ('b473f32fd468', 'lansingmi', 'City of Lansing MI bike racks', lambda r, s: rack(s, nm('Bike rack', V(r, 'LOCATION'))) if not M("can't find", V(r, 'NOTES')) else None),
 ('98e80c4d5b29', 'lansingmi', 'City of Lansing MI bike lockers', lambda r, s: rack(s, 'Bike lockers')),
 ('708bdade9f30', 'lansingmi', 'City of Lansing MI bike repair / air pumps', lambda r, s: rep(s, 'Bike repair / air pump')),
 ('90bef268ab4c', 'fairbanksak', 'Fairbanks AK public bicycle parking', lambda r, s: rack(s, 'Bike rack')),
 ('4f74b622b74e', 'fairbanksak', 'Fairbanks AK bike repair stations', lambda r, s: rep(s, 'Bike repair station')),
 ('61ce867cd554', 'burlingtonvt', 'City of Burlington VT bike racks', lambda r, s: rack(s, nm('Bike rack', V(r, 'RackLocation')), capacity=num(V(r, 'Capacity'))) if V(r, 'Status') in ('Existing', '') else None),
 ('99a055bc1786', 'libertyvilleil', 'Village of Libertyville / Vernon Hills IL bike racks and repair stations', lambda r, s: rep(s, 'Bike repair station') if M('Repair', V(r, 'TYPE') + V(r, 'DESCRIPTION')) else rack(s, nm('Bike rack', V(r, 'LOCATIONDESCRIPTION').split(' - ')[0])) if V(r, 'TYPE') == 'Bike Rack' else None),
 ('38ead2e0c9b8', 'madisonwi', 'City of Madison WI bike repair stations', lambda r, s: rep(s, nm('Bike repair station', V(r, 'Description'))) if V(r, 'Source') != 'OSM' and not M('still|uncertain|confirm', V(r, 'Comments')) else None),
 ('1ea875b93002', 'theloop', 'Pima County AZ The Loop map', lambda r, s: rack(s, 'Bike rack')),
 ('82b1074754cb', 'theloop', 'Pima County AZ The Loop map', lambda r, s: rep(s, 'Bike repair station')),
 ('a9a486973c3f', 'natickma', 'Town of Natick MA bike parking', lambda r, s: rack(s, 'Bike rack')),
 ('4b05457a97ab', 'natickma', 'Town of Natick MA fixit stations', lambda r, s: rep(s, 'Bike fixit station')),
 ('28ef36891566', 'psupa', 'Penn State bicycle repair stations', lambda r, s: rep(s, 'Bike repair station')),
 ('83aa9cf3', 'uiucil', 'University of Illinois campus bicycle repair stations', lambda r, s: rep(s, 'Bike repair station')),
 ('41df59f033c7', 'wilmingtonnc', 'Wilmington Urban Area MPO FixIt stations', lambda r, s: rep(s, 'Bike FixIt station')),
 ('a2151c54de2b', 'desmoinesia', 'Des Moines Area MPO bicycle repair stations', lambda r, s: rep(s, 'Bike repair station')),
]
ALL = 0
for h, key, src, fn in L:
    d = json.load(open(glob.glob(f'/tmp/crawl/agd/{h}*.json')[0])); n = 0; c = None
    for i, x in enumerate(d['f']):
        g = x.get('geometry') or {}
        if not isinstance(g.get('x'), (int, float)): continue
        c = c or (round(g['y'], 3), round(g['x'], 3)); t = fn(x['attributes'], src + ' (linked in the records replies), Dec 2026')
        if t: P(key, f'g{h[:4]}{i}', g['y'], g['x'], {k: v for k, v in t.items() if v}); n += 1
    print(h, src[:50], len(d['f']), n, c, {k: v for k, v in list(d['f'][0]['attributes'].items())[:6]} if n < 60 else '')
print('points', len(pts), 'bad', bad[:3])
if 'ADD' in X: print('added, dup', add_pts.add(pts, 8))
