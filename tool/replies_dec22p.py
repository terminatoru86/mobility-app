"""22 Dec 2026: Salem OR (map named in the City Recorder's reply), SEWRPC off-street paths (Caledonia WI reply cites SEWRPC), MassGIS bike trails (Grafton MA)."""
import sys, json, gzip, glob, math
sys.path.insert(0, '/tmp/aud'); X = sys.argv[1:]; sys.argv = [sys.argv[0], 'x'] + X
from replies_dec22n import *
from replies_dec22 import dump
from ag import F
B = [(-123.4, 44.6, -122.6, 45.3), (-88.8, 42.4, -87.6, 43.7), (-73.6, 41.2, -69.8, 42.95)]
MINE = {'salem_or.json', 'sewrpc_wi_paths.json', 'massgis_bike_trails.json'}; base = Grid()
ok = lambda l: len(l) > 3 and any(b[0] < l[1] < b[2] and b[1] < l[0] < b[3] for b in B)
for r in json.load(gzip.open('/tmp/aud/trails.json.gz')):
    if r['kind'] in ('bicycle', 'mtb'): [base.add(LS(l)) for l in r['lines'] if ok(l)]
for f in glob.glob(U + '*.json'):
    if f.split('/')[-1] not in MINE: [base.add(LS(l)) for r in json.load(open(f)) for l in r['lines'] if ok(l)]
def go(fn, key, url, rule, src):
    R = []; tot = 0
    for x in F(url):
        a = {k: str(v).strip() if v is not None else '' for k, v in x['attributes'].items()}; v = rule(a)
        if not v: continue
        for p in (x.get('geometry') or {}).get('paths', []):
            if len(p) > 1: l = LineString([c[:2] for c in p]); tot += kmc(p); R.append((*v, l))
    R = uniq([r for r in R if base.cover(r[2], .0002) < .7]); print(fn, 'source', round(tot), 'new', round(sum(kmc(list(r[2].coords)) for r in R), 1), collections.Counter(r[1] for r in R).most_common(5))
    if 'LINES' in X and R: dump(fn, key, R, src)
K = {'BikeLanes': 'Bike lane', 'FamilyFriendlyBikeway': 'Neighborhood bikeway', 'SharedUsePath': 'Shared-use path', 'SharedLaneMarkings': 'Shared lane (sharrows)', 'Buffered Bike Lane': 'Buffered bike lane', 'CycleTrack': 'Cycle track', 'UnpavedPath': 'Unpaved path'}
nmk = lambda a, *k: next((a[q].title() for q in k if a.get(q) and a[q] not in ('None', ' ')), None)
go('salem_or.json', 'salemor', 'https://services.arcgis.com/kIA6yS9KDGqZL7U3/arcgis/rest/services/Transportation_System_Plan/FeatureServer/0', lambda a: (nmk(a, 'STREETNAME', 'STREET', 'NAME', 'FULLNAME') or 'Salem bikeway', K[a['FACILITYTYPE']]) if a['FIELD_STATUS'] == 'Existing' and a['TSP_STATUS'] == 'Existing/Funded' and a['FACILITYTYPE'] in K else None, 'City of Salem OR public GIS (bike facilities, field status existing), Dec 2026')
go('sewrpc_wi_paths.json', 'sewrpc', 'https://services3.arcgis.com/dZlu5nJgfmCUXRzB/arcgis/rest/services/Off%20Street%20Bicycle%20Paths/FeatureServer/0', lambda a: (nmk(a, 'NAME', 'Name', 'TRAIL_NAME', 'TrailName') or 'Off-street bicycle path', 'Shared-use path') if a['Status2019'] == 'Existing' else None, 'SEWRPC public GIS (off-street bicycle paths existing in 2019), Dec 2026')
go('massgis_bike_trails.json', 'massgis', 'https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/AGOL/Bike_Trails/FeatureServer/0', lambda a: (nmk(a, 'TRAIL_NAME', 'NAME', 'TRAILNAME', 'LOCAL_NAME', 'FAC_NAME', 'STREET') or 'Massachusetts bikeway', {'Bi/Ped Priority Roadway': 'Bike/walk priority street'}.get(a['FAC_TYPE_NAME'], a['FAC_TYPE_NAME'].capitalize())), 'MassGIS public GIS (Bike Trails: MassDOT / DCR inventory), Dec 2026')
