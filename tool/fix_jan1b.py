"""1 Jan 2027, after the check of maps_jan1b/c: pieces already in the OpenStreetMap or official layers (within 25 m) dropped, St. Michael MN names only from a street within 30 m, unsure city trails marked,
Moorpark CA and Boulder County CO points corrected.   python3 tool/fix_jan1b.py"""
import json, gzip, glob, hashlib, zipfile, collections, numpy as np, geopandas as gpd, shapely
T = 'data/trails_user/'; F = ['port_townsend_city_wa', 'yountville_ca', 'lenawee_county_mi', 'greece_parkway_ny', 'st_croix_falls_wi', 'st_michael_mn']
D = {f: json.load(open(f'{T}{f}_links.json')) for f in F}
xy = lambda l: [(l[i + 1], l[i]) for i in range(0, len(l), 2)]
B = {f: shapely.box(*[g(c) for g, c in zip((min, min, max, max), (*(2 * [[q for r in d for l in r['lines'] for q in l[1::2]], [q for r in d for l in r['lines'] for q in l[0::2]]]),))]).buffer(.01) for f, d in D.items()}
OLD = collections.defaultdict(list)
def load(p):
    d = json.load(gzip.open(p) if p.endswith('gz') else open(p)); d = d if isinstance(d, list) else d.get('trails') or d.get('routes') or list(d.values())
    for r in d:
        if not isinstance(r, dict): continue
        for l in r.get('lines') or []:
            if len(l) < 4: continue
            for f, b in B.items():
                x0, y0, x1, y1 = b.bounds
                if any(x0 < l[i + 1] < x1 and y0 < l[i] < y1 for i in range(0, len(l), 2)): OLD[f].append(shapely.LineString(xy(l)))
for p in glob.glob('data/trails_osm/*.json.gz') + glob.glob('data/trails/*.json.gz') + [q for q in glob.glob(T + '*.json') if not any(f in q for f in F)]:
    try: load(p)
    except Exception as e: print('skip', p, e)
def km(l): return sum(np.hypot((a[0] - b[0]) * 111.32 * np.cos(np.radians(a[1])), (a[1] - b[1]) * 110.57) for a, b in zip(l, l[1:]))
R = gpd.read_file('/tmp/tiger_27171.zip'); R = R[R.FULLNAME.notna()]
for f, d in D.items():
    e = gpd.GeoSeries(OLD[f], crs=4326).estimate_utm_crs() if OLD[f] else 32615; U = gpd.GeoSeries(OLD[f], crs=4326).to_crs(e).buffer(25).union_all() if OLD[f] else shapely.Point()
    G = R.to_crs(e) if f == 'st_michael_mn' else None; G = G.set_geometry(G.geometry) if G is not None else None
    N = collections.defaultdict(list); k0 = k1 = 0
    for r in d:
        for l in r['lines']:
            s = gpd.GeoSeries([shapely.LineString(xy(l))], crs=4326).to_crs(e)
            if f == 'greece_parkway_ny': s = s.translate(5, -25)
            k0 += s.length.iloc[0] / 1000; q = s.iloc[0].difference(U)
            for p in getattr(q, 'geoms', [q]):
                if p.is_empty or p.length < 80: continue
                n = r['name']
                if f == 'st_michael_mn':
                    m = [p.interpolate(t, normalized=True) for t in (.1, .3, .5, .7, .9)]; c = G.iloc[G.sindex.query(p.buffer(60))]; best = None
                    for nm, h in c.groupby('FULLNAME'):
                        u = h.geometry.union_all(); z = float(np.median([u.distance(a) for a in m])); best = min(best or (1e9, ''), (z, nm))
                    n = best[1] + ' trail' if best and best[0] <= 30 else 'St. Michael city trail'
                if n in ('Tecumseh city trail', 'Hudson city trail'): n += ' (bike access not confirmed)'
                w = gpd.GeoSeries([p], crs=e).to_crs(4326).iloc[0]; N[(n, r['tags']['bike_facility'])].append(list(w.coords)); k1 += p.length / 1000
    o = [dict(d[0], id='a/' + hashlib.sha1(f'{f}|{n}|{k}'.encode()).hexdigest()[:12], name=n, tags={'bike_facility': k}, km=round(sum(map(km, ls)), 2), lines=[[v for q in l for v in (round(q[1], 5), round(q[0], 5))] for l in ls]) for (n, k), ls in sorted(N.items())]
    print(f, 'old lines', len(OLD[f]), f'{k0:.1f} -> {k1:.1f} km', [(r['name'], r['km']) for r in o][:14])
    D[f] = o; p = f'{T}{f}_links.json'
    import os
    json.dump(o, open(p, 'w'), separators=(',', ':')) if o else os.remove(p)
p = 'data/user_official.json'; u = json.load(open(p)); ID = lambda a, o, k: 'usr/' + hashlib.sha1(f'{a:.6f},{o:.6f},{k}'.encode()).hexdigest()[:10]; has = {r[3].get('name') for r in u}
for r in u:
    if r[0] == 'usr/98db007a0c': r[1], r[2] = 34.27326, -118.89074; r[3]['note'] = 'Position of the park, not of the rack'
S = 'City of Moorpark CA records release 26-335, Dec 2026'; NP = 'Position on the street of the park, not surveyed'
for a, o, t in ((34.26342, -118.90634, {'amenity': 'bicycle_parking', 'bicycle_parking': 'stands', 'name': 'Bike rack, Tierra Rejada Park', 'access': 'yes', 'source': S, 'note': NP, 'addr:postcode': '93021'}),
                (34.26352, -118.90634, {'amenity': 'bicycle_repair_station', 'name': 'Bike repair station, Tierra Rejada Park', 'service:bicycle:tools': 'yes', 'access': 'yes', 'source': S, 'note': NP, 'addr:postcode': '93021'}),
                (40.017064, -105.276449, {'amenity': 'bicycle_parking', 'bicycle_parking': 'shed', 'name': 'Bike-n-Ride shelter, Downtown Boulder Station, Walnut and 14th', 'access': 'permissive', 'covered': 'yes', 'capacity': '140', 'source': 'Boulder County CO Bike-n-Ride shelters GIS (linked from Commuting Solutions), Jan 2027', 'note': 'Locked shelter, access card needed (free application, Commuting Solutions or Boulder County)', 'addr:postcode': '80302'})):
    if t['name'] not in has: u.append([ID(a, o, t['amenity']), a, o, t]); print('added', t['name'])
json.dump(u, open(p, 'w'), separators=(',', ':'), ensure_ascii=False)
