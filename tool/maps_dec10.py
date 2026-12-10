"""Maps without coordinates sent in answer to our records requests (PDF / image), georeferenced against street
intersections (Esri geocoder), PLSS section labels (BLM) or TIGER roads, then points / lines read off the map.
Inputs: tool/georef/data/*.json  {key, src, pts:[[lat,lon,tags]], lines:[{name, lab, lines:[[[lon,lat],...]]}]}
Tools used to build them: /home/claude/geomap/tool/gref.py, vgeo.py (kept outside the repo).
    python3 -I tool/maps_dec10.py
"""
import sys, json, glob, math, hashlib, os
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool')
import add_pts
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = ROOT + '/data/trails_user/'
def km(ln): return sum(math.hypot((b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1])), (b[1] - a[1]) * 110.54) for a, b in zip(ln, ln[1:]))
allp = []
for f in sorted(glob.glob(ROOT + '/tool/georef/data/*.json')):
    d = json.load(open(f)); key = d['key']
    for la, lo, t in d.get('pts', []):
        t = dict(t); t.setdefault('source', d.get('src'))
        allp.append([add_pts.hid('georef_' + key, round(la, 5), round(lo, 5)), round(la, 6), round(lo, 6), t])
    if d.get('lines'):
        res = []
        for L in d['lines']:
            ls = [l for l in L['lines'] if len(l) > 1]
            if not ls: continue
            res.append({'id': 'a/' + hashlib.sha1(f"{key}|{L['name']}|{L['lab']}".encode()).hexdigest()[:12], 'name': L['name'], 'ref': None,
                        'kind': 'bicycle', 'network': None, 'operator': None, 'km': round(sum(km(l) for l in ls), 2),
                        'tags': {'bike_facility': L['lab'], 'position': 'read from map (approximate)'}, 'source': d['src'], 'url': None,
                        'lines': [[v for c in l for v in (round(c[1], 5), round(c[0], 5))] for l in ls]})
        json.dump(res, open(OUT + key + '.json', 'w'), separators=(',', ':'))
        print(key, [(r['name'], r['km']) for r in res])
print('points', len(allp), add_pts.add(allp, 10))
