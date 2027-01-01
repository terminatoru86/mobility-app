"""Jan 2027, links audit: bicycle lanes whose public layer has no street name (NCDOT, Delaware, Collier County FL, Portage County WI, Myrtle Beach SC), named after the street under them in the
Census TIGER/Line 2025 roads.   python3 tool/links_audit_streets.py <folder> <geojson folder> <kml folder> write"""
import sys, os, zipfile, io, urllib.request, collections
GJ, KM = sys.argv[2], sys.argv[3]
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec31h.py')).read(); exec(_s[_s.index('import sys, os'):_s.index("NP = 'Position")])
import geopandas as gpd, shapely, numpy as np
CO = gpd.read_file('/home/claude/v2/county.zip').to_crs(4326); CT = shapely.STRtree(CO.geometry.values)
GEO = 'GEOID'; RD = {}
def tiger(fips):
    if fips not in RD:
        p = f'/tmp/tiger_{fips}.zip'
        if not os.path.exists(p): urllib.request.urlretrieve(f'https://www2.census.gov/geo/tiger/TIGER2025/ROADS/tl_2025_{fips}_roads.zip', p)
        d = gpd.read_file(p); d = d[d.FULLNAME.notna()]; RD[fips] = (shapely.STRtree(d.geometry.values), d.geometry.values, d.FULLNAME.values, d.MTFCC.values)
    return RD[fips]
def name(c):
    L = shapely.LineString(c); ms = [L.interpolate(f, normalized=True) for f in (.15, .5, .85)]; i = CT.query(ms[1], predicate='within'); V = collections.Counter(); H = collections.defaultdict(set)
    if not len(i): return None
    t, g, n, m = tiger(CO[GEO].values[i[0]])
    for q in ms:
        for j in t.query(q.buffer(.0003), predicate='intersects'):
            if m[j] in ('S1100', 'S1630') and len(c) < 0: continue
            V[n[j]] = V[n[j]] + 1 - g[j].distance(q) / .0004; H[n[j]].add(ms.index(q))
    return V.most_common(1)[0][0] if V and len(H[V.most_common(1)[0][0]]) > 1 else None
def F(h): return json.load(open(f'{GJ}/{h}.geojson'))['features']
def parts(f): g = f['geometry']; return [[(q[0], q[1]) for q in l] for l in ([g['coordinates']] if g['type'] == 'LineString' else g['coordinates']) if len(l) > 1]
def pieces(l, m=1.2):  # about a kilometre each, so that a long line gets the name of every street it follows
    o = [[l[0]]]; d = 0
    for a, b in zip(l, l[1:]):
        o[-1].append(b); d += math.hypot((b[0] - a[0]) * 92, (b[1] - a[1]) * 110.5)
        if d > m: o.append([b]); d = 0
    return [q for q in o if len(q) > 1]
def do(fn, src, feats, kind, suf=''):
    rows = []; no = 0
    for f in feats:
        k = kind(f['properties'])
        if not k or not f.get('geometry'): continue
        for c in (q for l in parts(f) for q in pieces(l)):
            n = name(c)
            if n: rows.append((n + (' path' if k == 'Shared-use path' else ''), k, c))
            else: no += 1
    print(fn, len(rows), 'named', no, 'no street'); go(fn, src, rows); sys.stdout.flush()
NCK = {'bike lane': 'Bike lane', 'bike lanes': 'Bike lane', 'shared lane markings': 'Shared lane markings', 'bike route': 'Bike route', 'multi-use path': 'Shared-use path'}
do('collier_county_fl_lanes', 'Collier MPO FL', [{'properties': {'t': n}, 'geometry': {'type': 'LineString', 'coordinates': [tuple(map(float, q.split(',')[:2])) for q in c.split()]}} for fo in open(f'{KM}/1wxr44WtN36eB7L2pyADkJ0gyryDpOR4.kml').read().split('<Folder>')[1:3] for p in re.findall(r'<Placemark>(.*?)</Placemark>', fo, re.S) for n in re.findall('<name>(.*?)</name>', p)[:1] for c in re.findall(r'<coordinates>(.*?)</coordinates>', p, re.S)], lambda p: {'Bike Lane': 'Bike lane', 'Paved Shoulder': 'Paved shoulder', 'SUP': 'Shared-use path', 'Greenway': 'Shared-use path', 'Sharrow': 'Shared lane markings', 'Bike Lane/SUP': 'Shared-use path'}.get(p['t']))
do('delaware_bike_lanes', 'DelDOT, Delaware bicycle lanes', F('9a347c0cb7f3'), lambda p: 'Bike lane')
do('ncdot_lanes', 'NCDOT pedestrian and bicycle network (many sources, for finding routes, not for navigation)', F('cbd8d621846a'), lambda p: None if 'oldsboro' in str(p) else NCK.get(str(p.get('Existing_Facility')).lower()))
