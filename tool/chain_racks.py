#!/usr/bin/env python3
"""Bike racks at chain stores and restaurants (McDonald's, Walmart, Target, Starbucks ...).

1. Chain locations: Overture Maps places in the US that carry a brand (CDLA-Permissive-2.0), via DuckDB on the public S3;
   brands with at least MIN_STORES locations.
2. Racks: every bicycle_parking pin in the app tiles (OpenStreetMap, city lists, records replies, Mapillary street-photo
   detections). Each rack goes to the nearest branded location within MAXD metres (a rack between two stores goes to the
   nearer one only).
Writes data/chain_racks_summary.json (per brand: locations, locations with a rack, racks, by source) and
data/chain_racks.json ({rack id: [brand, distance m]}) so the app can say "at Target".
    python3 tool/chain_racks.py
"""
import glob, gzip, json, os, collections, math
import numpy as np
from scipy.spatial import cKDTree
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIN_STORES, MAXD = 150, 80
import duckdb
cat = json.load(__import__('urllib.request', fromlist=['x']).urlopen('https://stac.overturemaps.org/catalog.json'))
release = (cat.get('latest') or sorted(l['href'].split('/')[1] for l in cat['links'] if l.get('rel') == 'child')[-1]).strip('./').split('/')[0]
con = duckdb.connect(); con.execute("INSTALL httpfs; LOAD httpfs; SET s3_region='us-west-2';")
rows = con.execute(f"""
  SELECT brand.names.primary AS b, (bbox.ymin + bbox.ymax) / 2 AS lat, (bbox.xmin + bbox.xmax) / 2 AS lon
  FROM read_parquet('s3://overturemaps-us-west-2/release/{release}/theme=places/type=place/*', hive_partitioning=1)
  WHERE bbox.xmin BETWEEN -170 AND -65 AND bbox.ymin BETWEEN 17 AND 72 AND addresses[1].country = 'US'
    AND brand.names.primary IS NOT NULL AND confidence >= 0.6""").fetchall()
print('branded places', len(rows), release, flush=True)
cnt = collections.Counter(r[0].strip() for r in rows)
keep = {b for b, n in cnt.items() if n >= MIN_STORES}
S = [(r[0].strip(), r[1], r[2]) for r in rows if r[0].strip() in keep]
print('brands', len(keep), 'locations', len(S), flush=True)
lat0 = 0
def xy(la, lo): return np.c_[np.radians(lo) * 6371000 * np.cos(np.radians(la)), np.radians(la) * 6371000]
SX = xy(np.array([s[1] for s in S]), np.array([s[2] for s in S])); T = cKDTree(SX)
racks = []
for f in glob.glob(os.path.join(ROOT, 'assets/osm/tiles/t_*.json.gz')):
    for p in json.load(gzip.open(f)):
        t = p[3]
        if t.get('amenity') != 'bicycle_parking': continue
        n = len({(round(x[1], 5), round(x[2], 5)) for x in t['_m']}) if t.get('_m') else 1
        src = 'Mapillary' if 'Mapillary' in str(t.get('source', '')) else ('OpenStreetMap' if p[0].startswith(('n/', 'w/', 'r/', 'osm')) else 'oficial/alte')
        racks.append((p[0], p[1], p[2], n, src, t.get('access', '')))
RX = xy(np.array([r[1] for r in racks]), np.array([r[2] for r in racks]))
d, i = T.query(RX, distance_upper_bound=MAXD)
by = collections.defaultdict(lambda: {'locations': 0, 'with_rack': set(), 'racks': 0, 'src': collections.Counter()})
for b, n in cnt.items():
    if b in keep: by[b]['locations'] = n
tag = {}
for (rid, la, lo, n, src, acc), dd, ii in zip(racks, d, i):
    if not math.isfinite(dd): continue
    b = S[ii][0]; by[b]['with_rack'].add(int(ii)); by[b]['racks'] += n; by[b]['src'][src] += n
    tag[rid] = [b, int(dd)]
out = []
for b, v in by.items():
    out.append({'brand': b, 'locations': v['locations'], 'locations_with_rack': len(v['with_rack']),
                'share': round(len(v['with_rack']) / max(v['locations'], 1), 4), 'racks': v['racks'], 'by_source': dict(v['src'])})
out.sort(key=lambda x: -x['locations_with_rack'])
json.dump({'release': release, 'maxd_m': MAXD, 'racks_total': len(racks), 'racks_at_chains': len(tag), 'brands': out},
          open(os.path.join(ROOT, 'data/chain_racks_summary.json'), 'w'), indent=0)
json.dump(tag, open(os.path.join(ROOT, 'data/chain_racks.json'), 'w'), separators=(',', ':'))
print('racks at chains', len(tag), 'of', len(racks))
# LEED-certified buildings from public lists (cities, counties, a USGBC export of large buildings, Esri): which have a mapped rack
L = json.load(open(os.path.join(ROOT, 'data/leed_public.json')))
LX = xy(np.array([x[0] for x in L]), np.array([x[1] for x in L]))
dl, _ = cKDTree(RX).query(LX, distance_upper_bound=MAXD)
withr = int(np.isfinite(dl).sum())
json.dump({'buildings': len(L), 'with_rack_80m': withr, 'without_rack': [x for x, dd in zip(L, dl) if not math.isfinite(dd)]},
          open(os.path.join(ROOT, 'data/leed_racks.json'), 'w'), separators=(',', ':'))
print('LEED buildings', len(L), 'with a mapped rack within 80 m', withr)
for x in out[:40]: print(x['brand'], x['locations'], x['locations_with_rack'], x['share'], x['racks'])
