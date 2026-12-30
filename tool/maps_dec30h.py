"""30 Dec 2026: public layers named in the afternoon replies: Iron Ore Heritage Trail MI (racks, toolkits), Boulder CO trailheads with bike spaces. Only what the app does not have is added.
    python3 tool/maps_dec30h.py <folder of linked_layers> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30b.py')).read().split("\nif __name__ ==")[0]
exec(_h)
import urllib.request
def Q(u, w='1=1'):
    for t in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u + '/query?' + urllib.parse.urlencode(dict(where=w, outFields='*', outSR=4326, f='json')), headers={'User-Agent': 'Mozilla/5.0'}), timeout=60))['features']
        except Exception as e: err = e
    raise err
I = 'https://services5.arcgis.com/nUxAV0FX4QWjQUiw/arcgis/rest/services/'; S = 'Iron Ore Heritage Recreation Authority public map (named in a records reply), Dec 2026'
for x in Q(I + 'Bike_Racks/FeatureServer/19'):
    n = V(x['attributes']['BikeRackName']); print('rack', n, x['geometry'])
    rack(x['geometry']['y'], x['geometry']['x'], 'Bike rack, ' + (n if n and 'rack' not in n.lower() else 'Iron Ore Heritage Trail'), 'Iron Ore Heritage Recreation Authority', S)
L = json.load(urllib.request.urlopen(urllib.request.Request(I + 'Toolkits/FeatureServer?f=json', headers={'User-Agent': 'Mozilla/5.0'}), timeout=60))['layers'][0]['id']
for x in Q(I + f'Toolkits/FeatureServer/{L}'):
    if x['attributes']['ToolkitStatus'] != 'Complete': continue   # not confirmed as installed
    point(x['geometry']['y'], x['geometry']['x'], {'amenity': 'bicycle_repair_station', 'name': 'Bike repair station, Iron Ore Heritage Trail', 'operator': 'Iron Ore Heritage Recreation Authority', 'access': 'yes', 'source': S})
for x in Q('https://gis.bouldercolorado.gov/ags_svr2/rest/services/osmp/TrailsNEW/MapServer/0'):
    a = x['attributes']; c = a.get('BIKESPACES') or 0
    if c and 0 < int(float(c)) < 200 and x.get('geometry'):
        point(x['geometry']['y'], x['geometry']['x'], {'amenity': 'bicycle_parking', 'bicycle_parking': 'stands', 'name': 'Bike rack, ' + V(a['ACCESSNAME']) + ('' if re.search('trailhead|access', V(a['ACCESSNAME']), re.I) else ' trailhead'), 'operator': 'City of Boulder Open Space and Mountain Parks', 'capacity': str(int(float(c))), 'access': 'yes', 'source': 'City of Boulder CO trailhead layer (named in a records reply), Dec 2026'})
addpts()
# Highlands County FL: the layer is roads marked 'shared' (US 27 among them) and the county itself points to the state trail layer, so it is left out.
