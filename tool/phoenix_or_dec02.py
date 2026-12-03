"""Phoenix OR: ODOT CFEC multimodal inventory (attached to the city's records reply, 2 Dec 2026).
Bicycle_Routes_CFEC = bike lanes + paved shoulders.
    python3 -I tool/phoenix_or_dec02.py /path/ODOT_CFEC_MM_Phoenix_PedBike.gdb
"""
import sys, json, math, hashlib, collections
import pyogrio
REPO = '/home/claude/mob2'
df = pyogrio.read_dataframe(sys.argv[1], layer='Bicycle_Routes_CFEC').to_crs(4326)
def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))
grp = collections.defaultdict(list)
for _, r in df.iterrows():
    g = r.geometry
    if g is None: continue
    parts = list(g.geoms) if g.geom_type.startswith('Multi') else [g]
    lab = 'Bike lane' if r['CFEC_TYPE'] == 'Bike Lane' else 'Paved shoulder'
    grp[lab] += [list(p.coords) for p in parts if len(p.coords) > 1]
out = []
for lab, ls in grp.items():
    out.append({'id': 'a/' + hashlib.sha1(f'phoenix_or|{lab}'.encode()).hexdigest()[:12], 'name': f'Phoenix {lab.lower()}s', 'ref': None, 'kind': 'bicycle', 'network': None,
                'operator': 'City of Phoenix, OR', 'km': round(sum(km(l) for l in ls), 1), 'tags': {'bike_facility': lab},
                'source': 'ODOT CFEC multimodal inventory, Phoenix OR (records reply, Dec 2026)', 'url': None,
                'lines': [[v for c in l for v in (round(c[1], 5), round(c[0], 5))] for l in ls]})
json.dump(out, open(f'{REPO}/data/trails_user/phoenix_or.json', 'w'), separators=(',', ':'))
print([(o['name'], o['km']) for o in out])
