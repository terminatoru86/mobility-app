"""30 Dec 2026: City of Mountlake Terrace WA GIS (records release C000537-121626): existing bike lanes and routes, active park trails. Left out: future, proposed, removed, stairs, boardwalks, native-soil footpaths, apartment paths. The rack plans in the same release (Main Street phase 2, Mountlake Village, Veterans Park) are for work not confirmed as built, so no rack is taken from them.
python3 tool/maps_dec30ae.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nR_ = lambda n, op")[0]
exec(_h)
G = '/home/claude/gq/mlt/'
def rd(f):
    for r in gpd.read_file(G + f).to_crs(4326).itertuples():
        g = r.geometry
        if g is None or g.is_empty: continue
        for l in ([g] if g.geom_type == 'LineString' else g.geoms): yield r, [(c[0], c[1]) for c in l.coords]
S = 'City of Mountlake Terrace WA GIS files (records release C000537-121626), Dec 2026'
P = {'Interurban Trail': MU, 'Lakeview Trail': MU, 'Terrace Creek Park': 'Park path', 'Jack Long Park': 'Park path', 'Terrace Ridge Park': 'Park path', 'Veterans Park': 'Park path'}
X = [(r.Name if 'Trail' in r.Name else r.Name + ' Trail', P[r.Name], l) for r, l in rd('Trails_Paths.shp') if r.Type == 'Existing Trail' and r.STATUS == 'ACTIVE' and r.Name in P and not re.search('(?i)stair|native|removed|gravel', s_(r.Comments))]
go('mountlake_terrace_wa', S, X)
def nm(r):
    n = s_(r.Street_Nam)
    if n == 'Interurban': return None
    if re.fullmatch(r'\d+(ST|ND|RD|TH)', n):
        k = int(re.sub(r'\D', '', n)); return n.lower() + (' St SW' if k >= 200 else ' Ave W')
    return {'CEDARWAY': 'Cedar Way', 'Van Ry Blvd': 'Van Ry Blvd', 'Lakeview Dr': 'Lakeview Dr'}.get(n)
go('mountlake_terrace_wa_lanes', S, [(nm(r), MU if 'CLASS I ' in r.Layer else 'Bike lane' if 'CLASS II ' in r.Layer else RT, l) for r, l in rd('Bike_Lanes_July2023.shp') if r.STATUS == 'EXIST' and nm(r)])
