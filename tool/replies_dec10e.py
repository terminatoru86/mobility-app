"""Glendale AZ public records reply #13144 (webshare, 10 Dec 2026): Bike_Facilities_2019ATP shapefile.
Kept bike lanes (buffered or not) and signed bike routes; shoulder stripes (parking edge lines) left out.
    python3 -I tool/replies_dec10e.py
"""
import json, math, hashlib, collections, geopandas as gpd
OUT = '/home/claude/mob2/data/trails_user/'
SRC = 'City of Glendale AZ public records reply #13144 (Active Transportation Plan bike facilities GIS), Dec 2026'
def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))
d = gpd.read_file('/home/claude/d10e/bf/Bike_Facilities_2019ATP.shp').to_crs(4326)
LAB = {'Bike Lane - No Buffer': 'Bike lane', 'Bike Lane - Buffered or Protected': 'Buffered bike lane', 'Bike Route': 'Bike route'}
d = d[d.Type_New.isin(LAB)]
grp = collections.defaultdict(list)
for _, r in d.iterrows():
    g = r.geometry
    if g is None or g.is_empty: continue
    parts = [g] if g.geom_type == 'LineString' else list(g.geoms)
    grp[((r.Street_Nam if isinstance(r.Street_Nam, str) else '').strip().title(), LAB[r.Type_New])] += [[list(c)[:2] for c in p.coords] for p in parts if len(p.coords) > 1]
res = []
for (nm, lab), ls in sorted(grp.items()):
    res.append({'id': 'a/' + hashlib.sha1(f'glendale_az|{nm}|{lab}'.encode()).hexdigest()[:12], 'name': f'{nm} ({lab.lower()})' if nm else f'Glendale {lab.lower()}',
                'ref': None, 'kind': 'bicycle', 'network': None, 'operator': 'City of Glendale AZ', 'km': round(sum(km(x) for x in ls), 2),
                'tags': {'bike_facility': lab}, 'source': SRC, 'url': None, 'lines': [[v for c in x for v in (round(c[1], 5), round(c[0], 5))] for x in ls]})
json.dump(res, open(OUT + 'glendale_az.json', 'w'), separators=(',', ':'))
print('Glendale lines', len(res), 'km', round(sum(r['km'] for r in res), 1))
