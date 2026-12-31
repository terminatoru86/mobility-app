"""Link every point of data/user_official.json to its ZIP code (Census 2020 ZCTA areas, nearest one within 500 m) as addr:postcode, and list points that lie far from the town their source names.
python3 tool/zip_link.py <folder with zcta.zip place.zip cousub.zip county.zip> [write] -> <folder>/town_check.json"""
import sys, json, re, collections, geopandas as g, numpy as np
from shapely import union_all
W = sys.argv[1].rstrip('/') + '/'; p = 'data/user_official.json'; D = json.load(open(p))
P = g.GeoDataFrame({'i': range(len(D))}, geometry=g.points_from_xy([r[2] for r in D], [r[1] for r in D]), crs=4326).to_crs(5070)
Z = g.read_file(W + 'zcta.zip')[['ZCTA5CE20', 'geometry']].to_crs(5070)
j = g.sjoin(P, Z, predicate='within').drop_duplicates('i').set_index('i')['ZCTA5CE20'].to_dict()
m = P[~P.i.isin(j)]; q = g.sjoin_nearest(m, Z, max_distance=500).drop_duplicates('i').set_index('i')['ZCTA5CE20'].to_dict(); j.update(q)
print('points', len(D), 'with ZIP', len(j), 'nearest', len(q))
for i, z in j.items(): D[i][3]['addr:postcode'] = z
T = collections.defaultdict(list)
for f in ('place', 'cousub', 'county'):
    d = g.read_file(W + f + '.zip').to_crs(5070)
    for n, s, x in zip(d.NAME, d.STUSPS, d.geometry): T[(re.sub(r'[^a-z]', '', n.lower().replace('saint', 'st')), s, f)].append(x)
S = '|'.join(sorted({k[1] for k in T})); bad = []; ok = un = 0; seen = {}
for i, r in enumerate(D):
    s = r[3].get('source') or ''
    m = re.match(r"(?:City data: |City of |Town of |Village of |Township of |Borough of |Charter Township of )?([A-Z][\w.'’ -]+?),? (?:(County|Parish|Township|Twp),? )?(%s)\b" % S, s)
    if not m: un += 1; continue
    k = (m[1], m[2], m[3])
    if k not in seen:
        n = re.sub(r'[^a-z]', '', m[1].lower().replace('saint', 'st')); seen[k] = [x for f in (('county',) if m[2] in ('County', 'Parish') else ('place', 'cousub')) for x in T.get((n, k[2], f), [])]
    if not seen[k]: un += 1; continue
    d = min(x.distance(P.geometry.iloc[i]) for x in seen[k])
    if d > 2500: bad.append([r[0], r[1], r[2], r[3].get('name'), s[:120], round(d / 1000, 1), r[3].get('addr:postcode')])
    else: ok += 1
print('town checked ok', ok, 'far', len(bad), 'not named', un); json.dump(bad, open(W + 'town_check.json', 'w'))
c = collections.Counter(b[4] for b in bad)
for k, n in c.most_common(60): e = [b for b in bad if b[4] == k]; print(n, k, '| km', min(b[5] for b in e), '-', max(b[5] for b in e), '|', e[0][3], e[0][6])
if 'write' in sys.argv: json.dump(D, open(p, 'w'), separators=(',', ':'), ensure_ascii=False)
