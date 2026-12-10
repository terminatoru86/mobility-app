"""Records replies 10 Dec 2026: Leelanau County MI (Leelanau Trail shapefile from Equalization; Sleeping Bear Heritage Trail left out — county says under construction, NPS has the authoritative data),
Grosse Pointe MI street furniture inventory 2021 (bike loops by block on Kercheval Ave, placed at block intersections, approximate).
    python3 -I tool/replies_dec10f.py
"""
import sys, json, math, hashlib, time, urllib.request, urllib.parse
import geopandas as gpd
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool')
import add_pts
import user_text_dec02_geo as G0
OUT = '/home/claude/mob2/data/trails_user/'
def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))
g = gpd.read_file('/home/claude/d10f/lt/Leelanau_Trail.shp').to_crs(4326)
ls = []
for geom in g.geometry:
    parts = [geom] if geom.geom_type == 'LineString' else list(geom.geoms)
    ls += [[list(c)[:2] for c in p.coords] for p in parts if len(p.coords) > 1]
res = [{'id': 'a/' + hashlib.sha1(b'leelanau_mi|Leelanau Trail').hexdigest()[:12], 'name': 'Leelanau Trail (shared use path)', 'ref': None, 'kind': 'bicycle', 'network': None,
        'operator': 'TART Trails / Leelanau County MI', 'km': round(sum(km(x) for x in ls), 2), 'tags': {'bike_facility': 'Shared use path'},
        'source': 'Leelanau County MI Equalization Dept (public records reply), Dec 2026', 'url': None,
        'lines': [[v for c in x for v in (round(c[1], 5), round(c[0], 5))] for x in ls]}]
json.dump(res, open(OUT + 'leelanau_mi.json', 'w'), separators=(',', ':'))
print('Leelanau Trail km', res[0]['km'])
def geo(q):
    if G0.GC.get(q): return G0.GC[q]
    r = None
    try:
        u = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': q, 'format': 'json', 'limit': 1, 'countrycodes': 'us'})
        f = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'MOBIlity-data/1.0'}), timeout=20))
        if f: r = [float(f[0]['lat']), float(f[0]['lon']), f[0].get('display_name', '')[:80]]
        time.sleep(1.1)
    except Exception as e: print('nominatim err', q, e)
    G0.GC[q] = r; json.dump(G0.GC, open(G0.GCF, 'w'), indent=0)
    return r
pts = []
for q, cap in [('Kercheval Avenue & Saint Clair Avenue, Grosse Pointe, Michigan', 15), ('Kercheval Avenue & Neff Avenue, Grosse Pointe, Michigan', 6),
               ('Kercheval Avenue & Notre Dame Street, Grosse Pointe, Michigan', 7), ('Kercheval Avenue & Cadieux Road, Grosse Pointe, Michigan', 6)]:
    r = geo(q)
    if not r or not (42.3 < r[0] < 42.5): print('no geocode', q, r); continue
    pts.append([add_pts.hid('gpcity', q), round(r[0], 6), round(r[1], 6), {'amenity': 'bicycle_parking', 'capacity': str(cap), 'name': 'Bike loops, The Village (Kercheval Ave) - approx.',
               'source': 'City of Grosse Pointe MI street furniture inventory 2021 (public records reply, Dec 2026)'}])
print('Grosse Pointe', len(pts), add_pts.add(pts, 12))
