"""30 Dec 2026: the offices' own interactive maps (their published map files) linked in the replies: racks, repair stations, bike lanes, trails.
    python3 tool/linked_maps_dec30.py <folder with kml/> [write]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kmlr import pm
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'linked_layers_dec30.py')).read().split("if __name__ == '__main__'")[0].replace("_L = json.load(open(IN + 'layers.json'))", ''))
K = lambda k: list(pm(glob.glob(IN + 'kml/' + k + '*')[0]))
SHL = 'Shared lane (sharrows)'
def L(k, f):
    o = []
    for r in K(k):
        if r[4] != 'L': continue
        q = f(*r[:4])
        if q and q[0] and q[1]: o += [(q[0], q[1], c) for c in r[5] if len(c) > 1]
    return o
def pt(k, f, src):
    for r in K(k):
        if r[4] != 'P': continue
        q = f(*r[:4])
        if q:
            t = {'amenity': q[0]}
            if q[0] == 'bicycle_parking': t['bicycle_parking'] = 'stands'
            t.update({a: b for a, b in dict(name=q[1], operator=q[2], access='yes', capacity=q[3]).items() if b}); t['source'] = src + ' (interactive map linked in a records reply), Dec 2026'; point(r[5][0][0][1], r[5][0][0][0], t)
B, R_ = 'bicycle_parking', 'bicycle_repair_station'
cap = lambda d: (re.search(r'Capacity:\s*(\d+)', d) or [None, None])[1]
if __name__ == '__main__':
    go('maitland_fl', 'City of Maitland FL', L('1KZtB1', lambda f, n, d, s: (n, BL if 'Lanes (Black)' in f else SHL if 'Shared-Use Lanes' in f else MU)))
    go('clinton_river_mi', 'Clinton River Trail MI', L('1UIcNg', lambda f, n, d, s: ('Clinton River Trail' if n == 'Trail Route' else n, MU) if f in ('Trail', 'Alternate Routes') and 'Future' not in n and 'private' not in d else None))
    go('ingham_mi', 'Ingham County MI', L('1NwFRw', lambda f, n, d, s: (V(n.split('\n')[0]), MU) if f.startswith('All Communities') and 'Paved Pathway' not in n else None))
    go('sertpo_nm', 'Southeast New Mexico trails (SERTPO) NM', L('12-yBi', lambda f, n, d, s: (n, MU) if 'Trail Type Existing' in V(d) and 'Paved' in d and re.search('Recreation Trail|Spring River|River ?walk|Riverwalk|Drive Trail|Avenue Trail|Ave Trail|Street Trail|Canal Path', n) and 'Proposed' not in n else None))
    go('good_neighbor_fl', 'Good Neighbor Trail FL', L('1ZX4uF', lambda f, n, d, s: ('Good Neighbor Trail', MU) if n == 'Good Neighbor Trail' else None))
    go('bridge_to_bay_mi', 'Bridge to Bay Trail MI', L('1rhTFl', lambda f, n, d, s: ('Bridge to Bay Trail', MU if n == 'Off Road Trail' else 'Side path' if n == 'Sidepath' and not re.search('construction|SIDEWALK', d) else SH if re.search('existing paved shoulder', d, re.I) else None) if f == 'Bikeways' else None))
    pt('1C0z40', lambda f, n, d, s: (B, 'Bike rack - ' + n, 'City of Biddeford, ME', None), 'City of Biddeford ME')
    pt('1ouKUi', lambda f, n, d, s: (R_, 'Bike repair stand' + re.sub(r'.*(#\d).*', r' \1', n) + ', Champaign-Urbana', None, None) if 'Repair Stand' in n else None, 'Champaign-Urbana IL repair stands')
    pt('1axrAA', lambda f, n, d, s: (B, n, 'City of Brighton, MI', None) if f == 'Bicycle Racks' else None, 'City of Brighton MI')
    pt('10jbqN', lambda f, n, d, s: (B, 'Bike rack - ' + n, 'City of Wilton Manors, FL', (re.search(r'(\d+)\s*(?:bikes|bicycles)', d) or [None, None])[1]), 'City of Wilton Manors FL')
    pt('1rGwGc', lambda f, n, d, s: (R_ if f.startswith('Maint') else B, n, 'Town of Scituate, MA', cap(d)) if not re.search('removed|private residence', d, re.I) else None, 'Scituate Bicycle Committee MA')
    pt('1eNXGY', lambda f, n, d, s: (B, 'Bike rack - ' + n, 'Borough of Red Bank, NJ', None), 'Borough of Red Bank NJ')
    pt('1oXSJk', lambda f, n, d, s: (B, 'Bike rack near Wing Luke Museum', None, None) if f == 'Bike parking' else None, 'Wing Luke Museum, Seattle WA')
    pt('1rhTFl', lambda f, n, d, s: (R_, 'Bike repair station - Bridge to Bay Trail', None, None) if n == 'Bike Repair Station' else None, 'Bridge to Bay Trail MI')
    b = 'https://ags.auroragov.org/aurora/rest/services/OpenData3/MapServer/69/query?where=1%3D1&outFields=*&outSR=4326&f=json'
    for x in json.load(urllib.request.urlopen(urllib.request.Request(b, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60))['features']:
        a = V(x['attributes']['ADDRESS']).split(', Aurora')[0]; point(x['geometry']['y'], x['geometry']['x'], {'amenity': B, 'bicycle_parking': 'stands', 'name': 'Bike rack - ' + (a or 'Aurora'), 'access': 'yes', 'source': 'City of Aurora CO open data (linked in a records reply), Dec 2026'})
    addpts()
