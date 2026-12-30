"""30 Dec 2026: racks dated 2014 or earlier wait until somebody confirms them. Here each one is looked up in OpenStreetMap (current, open data):
if a bike rack is mapped within 35 m it is added.   python3 tool/old_points_osm.py <waiting.csv> <sedona layer 75 json> [write]"""
import csv, json, hashlib, math, sys, time, os, urllib.request, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = [(float(x['Latitudine']), float(x['Longitudine']), x['Harta'], 'Bike rack', x['An vechi']) for x in csv.DictReader(open(sys.argv[1], encoding='utf-8-sig')) if x['Rezultat'].startswith(('fără poze', 'poze recente')) and x['Tip'] == 'rastel']
W += [(f['geometry']['y'], f['geometry']['x'], 'City of Sedona AZ public GIS viewer', 'Bike rack, ' + f['attributes']['PLACE'], f['attributes']['UPDATED'][:4]) for f in json.load(open(sys.argv[2]))['features'] if f['attributes']['UPDATED'][:4] <= '2014']
u = json.load(open(ROOT + '/data/user_official.json')); n = 0; hv = lambda a, b, c, d: math.hypot((a - c) * 111000, (b - d) * 111000 * math.cos(math.radians(a)))
for a, o, src, name, yr in W:
    q = urllib.parse.urlencode({'q': '[bicycle_parking]', 'viewbox': f'{o-.0006},{a+.0005},{o+.0006},{a-.0005}', 'bounded': 1, 'format': 'json', 'limit': 10})
    for t in range(4):
        try: j = json.load(urllib.request.urlopen(urllib.request.Request('https://nominatim.openstreetmap.org/search?' + q, headers={'User-Agent': 'MOBIlity-app/1.0'}), timeout=40)); break
        except Exception: time.sleep(5); j = []
    time.sleep(1.5); j = [r for r in j if r['type'] == 'bicycle_parking' and hv(a, o, float(r['lat']), float(r['lon'])) < 35]
    if not j: continue
    if any(r[3].get('amenity') == 'bicycle_parking' and abs(r[1] - a) < .001 and hv(a, o, r[1], r[2]) < 30 for r in u): print('HAVE', name, src, a, o); continue
    u.append(['usr/' + hashlib.sha1(f'{a:.6f},{o:.6f},osm'.encode()).hexdigest()[:10], round(a, 6), round(o, 6), {'amenity': 'bicycle_parking', 'bicycle_parking': 'stands', 'name': name, 'access': 'yes', 'source': f'{src} ({yr}), confirmed in OpenStreetMap, Dec 2026'}]); n += 1; print('ADD', name, src, yr, a, o, flush=True)
print('checked', len(W), 'added', n)
if 'write' in sys.argv: json.dump(u, open(ROOT + '/data/user_official.json', 'w'), separators=(',', ':'), ensure_ascii=False)
