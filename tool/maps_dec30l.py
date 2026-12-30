"""30 Dec 2026: links in the replies not opened before: Wheaton IL bike racks,
Plainfield IL racks and paths, Carol Stream IL paths, Fillmore CA bikeways, Highlands County FL bikeways. What the app has already is skipped.   python3 tool/maps_dec30l.py <folder of linked_layers> [fit|write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30j.py')).read().split("\ns_ = 72")[0]
exec(_h)
import urllib.parse
U = ''
def Q(u, w_='1=1'):
    out = []; o = 0
    while True:
        j = json.load(urllib.request.urlopen(urllib.request.Request(u + '/query?' + urllib.parse.urlencode(dict(where=w_, outFields='*', outSR=4326, f='json', resultOffset=o)), headers={'User-Agent': 'Mozilla/5.0'}), timeout=90)); F = j.get('features', []); out += F; o += len(F)
        if not F or not j.get('exceededTransferLimit'): return out
def ln(F, fn): return [(*fn(x['attributes']), [(c[0], c[1]) for c in p]) for x in F if fn(x['attributes']) for p in (x.get('geometry') or {}).get('paths', []) if len(p) > 1]
S = 'City of Wheaton IL public bike rack map (GIS), linked in the records reply, Dec 2026'
for x in Q('https://services2.arcgis.com/YyIQHvpylgCY7DEY/arcgis/rest/services/Parks_and_Grounds/FeatureServer/0', 'FNG_TYPE_CD = 2'):
    a = x['attributes']; g = x.get('geometry')
    if not g: continue
    n = V(a['FNG_LOCATION']) or (V(a['FNG_ADR_BDG']) + ' ' + TT(V(a['FNG_ADR_STR']).title())).strip(); c = V(a['FNG_USER4']); n = re.sub(r'^On ', '', n).rstrip('.')
    t = {'amenity': 'bicycle_parking', 'bicycle_parking': 'stands', 'name': 'Bike rack, ' + n, 'operator': 'City of Wheaton', 'access': 'yes', 'source': S}
    if c.isdigit() and 0 < int(c) < 60: t['capacity'] = c
    point(g['y'], g['x'], t)
P_ = 'https://utility.arcgis.com/usrsvcs/servers/'
for x in Q(P_ + '569e06d0da904644a02a7f9c44ed7ebd/rest/services/Plainfield/BikeRacks/MapServer/0'):
    m = re.match(r'(\d+)', V(x['attributes']['Notes'])); point(x['geometry']['y'], x['geometry']['x'], {'amenity': 'bicycle_parking', 'bicycle_parking': 'stands', 'name': 'Bike racks, downtown Plainfield', 'operator': 'Village of Plainfield', 'access': 'yes', 'source': 'Village of Plainfield IL public map, linked in the records reply, Dec 2026', **({'description': m.group(1) + ' racks'} if m else {})})
E_ = 'https://services.arcgis.com/EvoDJUhOjLz994BU/arcgis/rest/services/Bike_Paths/FeatureServer/'
for x in Q(E_ + '0'): point(x['geometry']['y'], x['geometry']['x'], {'amenity': 'bicycle_parking', 'bicycle_parking': 'lockers', 'name': 'Bike lockers, Fillmore', 'operator': 'City of Fillmore', 'access': 'yes', 'source': 'City of Fillmore CA public map, linked in the records reply, Dec 2026'})
addpts()
go('plainfield_il', 'Village of Plainfield IL', ln(Q(P_ + '90fc964936b446368489cc6dd015e086/rest/services/Public/BikePathsandSidewalks/MapServer/0'), lambda a: ('', MU) if a['Type'] == 'Bike' or a['Type'] == 'Path' and V(a['Width']) in ("Over 8'", "10'") and V(a['Owner']) in ('VOP', 'PPD', 'WCFPD', 'OPD', 'Joliet') else None), True)
go('carol_stream_il', 'Village of Carol Stream IL', ln(Q('https://gis.carolstream.org/server/rest/services/AGOLProject/AGOL_VCS_Project_StandardLayers/MapServer/50'), lambda a: (V(a['NAME']), MU) if V(a['LIFECYCLESTATUS']) == 'ACTIVE' and V(a['MAINTAINED']) != 'PRIVATE' and V(a['BIKEWAYTYPE']) == 'SHAREDUSEDPATH' and V(a['NAME']) else None))
go('fillmore_ca', 'City of Fillmore CA', ln(Q(E_ + '1'), lambda a: {'C-1': ('', MU), 'C-3': ('', RT)}.get(V(a['Type']))), True)
# left out on purpose: shared roads, US 27 among them (see maps_dec30h.py)
# go('highlands_county_fl', 'Highlands County FL, existing bikeways', ln(Q('https://services2.arcgis.com/xEhz4K4uxbjGXOPE/arcgis/rest/services/Bikeway_view/FeatureServer/0'), lambda a: ('', SH) if V(a['STATUS']) == 'EXISTING' else None), True)
