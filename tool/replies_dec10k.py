"""Camden NJ OPRA reply (10 Dec 2026) pointed to DVRPC's Circuit Trails map. Source: DVRPC public layer
Transportation/circuittrails (PA+NJ, 9-county Philadelphia region), downloaded to /home/claude/d10k/circuit.json.
Kept circuit='Existing' only (planned / in progress / pipeline left out); sidewalk segments left out.
    python3 -I tool/replies_dec10k.py
"""
import json, math, hashlib, collections
OUT = '/home/claude/mob2/data/trails_user/'
SRC = 'Delaware Valley Regional Planning Commission (DVRPC) Circuit Trails public GIS layer, via City of Camden NJ OPRA reply, Dec 2026'
def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))
grp = collections.defaultdict(list)
for f in json.load(open('/home/claude/d10k/circuit.json'))['features']:
    p = f['properties']; g = f.get('geometry')
    if not g or p.get('circuit') != 'Existing' or p.get('facility') == 'Sidewalk': continue
    nm = (p.get('main_trail') or p.get('name') or 'Circuit Trail').strip()
    lab = p.get('facility') or 'Multi-Use Trail'
    grp[(nm, lab)] += [x for x in ([g['coordinates']] if g['type'] == 'LineString' else g['coordinates']) if len(x) > 1]
res = [{'id': 'a/' + hashlib.sha1(f'circuit|{nm}|{lab}'.encode()).hexdigest()[:12], 'name': f'{nm} ({lab.lower()})', 'ref': None, 'kind': 'bicycle',
        'network': 'The Circuit Trails', 'operator': None, 'km': round(sum(km(x) for x in ls), 2), 'tags': {'bike_facility': lab}, 'source': SRC, 'url': None,
        'lines': [[v for c in x for v in (round(c[1], 5), round(c[0], 5))] for x in ls]} for (nm, lab), ls in sorted(grp.items())]
json.dump(res, open(OUT + 'circuit_trails_pa_nj.json', 'w'), separators=(',', ':'))
print('Circuit', len(res), round(sum(r['km'] for r in res), 1))
