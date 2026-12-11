"""National Park Service public points of interest: bike racks, bike-share stations, bicycle trailheads -> user_official points.
    python3 -I tool/nps_pois.py
"""
import sys, json, urllib.parse, subprocess
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool')
import add_pts
U = 'https://mapservices.nps.gov/arcgis/rest/services/NationalDatasets/NPS_Public_POIs_Geographic/FeatureServer/0/query?'
W = "POITYPE IN ('Bike Rack','Bicycle Rack','Bicycle - Sharing Station')"
d = json.loads(subprocess.check_output(['curl', '-s', '-m', '90', U + urllib.parse.urlencode({'where': W, 'outFields': 'POINAME,POITYPE,UNITNAME', 'outSR': 4326, 'f': 'json'})]))
pts = []
for f in d['features']:
    a = f['attributes']; g = f['geometry']; la, lo = round(g['y'], 6), round(g['x'], 6)
    t = a['POITYPE']
    tg = {'amenity': 'bicycle_rental', 'name': a['POINAME'] or 'Bike share station'} if 'Sharing' in t else \
         ({'amenity': 'bicycle_parking', 'name': a['POINAME'] or 'Bike rack'} if 'Rack' in t else {'highway': 'trailhead', 'bicycle': 'yes', 'name': a['POINAME'] or 'Bike trailhead'})
    tg['operator'] = a['UNITNAME'] or 'National Park Service'; tg['source'] = 'National Park Service public POIs (national dataset), Dec 2026'
    pts.append([add_pts.hid('nps_poi', t + str(a['POINAME']), la, lo), la, lo, tg])
print(len(pts), add_pts.add(pts, 15))
