"""22 Dec 2026 (night): official GIS layers found from the replies of Peoria AZ (Trail System map), Olathe KS (city trails + Johnson County AIMS trails + bike lanes), Newcastle WA (GIS portal)."""
import sys, json, gzip, glob, re, math
if len(sys.argv) < 2: sys.argv.append('x')
from replies_dec22 import *
from shapely.geometry import LineString
from shapely.strtree import STRtree
src = open(__file__.replace('22l', '22i')).read(); exec(src[src.index('D = '):src.index('load([(')])
L = json.load(open(D + 'mob_layers_dec22n.json'))
load([(-112.4, 33.5, -112.1, 34.0), (-95.1, 38.7, -94.55, 39.1), (-122.25, 47.45, -122.05, 47.65)], ('peoria_az_gis.json', 'olathe_johnson_county_ks.json', 'newcastle_wa.json'))
def lines(k, f):
    out = []
    for a, g in L[k]['F']:
        r = f({x: (v.strip() if isinstance(v, str) else v) for x, v in a.items()})
        if r: out += [(r[0], r[1], LineString(p)) for p in g or [] if len(p) > 1]
    print(k, len(out), round(sum(kmc(list(x[2].coords)) for x in out), 1)); return fresh(out)
surf = lambda s: 'Paved shared-use path' if re.search('Paved|Asph|Concr|Hard', s or '') else 'Multi-use trail'
def peo(a):
    if a['Status'] != 'Open' or 'Yes' not in (a['RoadBike'], a['MtnBike']) or 'HOA' in (a['AgencyName'] or ''): return
    return (a.get('TrailName') or a.get('SharedName') or a.get('SystemName') or 'Peoria trail', surf(a['TrlSurface']) if a['RoadBike'] == 'Yes' else 'Mountain bike trail')
def olat(a):
    t = a['TRL_DISPLA'] or ''; n = a['TRL_NAME'] or ''
    if a['LIFECYCLE'] != 'IN SERVICE': return
    if t == 'Bike Lane' or a['SUBTYPE'] == 'Bike Lane': return (n or 'Olathe bike lane', 'Bike lane')
    if t == 'Share The Road Signage': return (n or 'Olathe signed bike route', 'Signed bike route')
    if t in ('Shared Use Path', 'Paved Trail', 'Lime Screenings Trail') and a.get('BIKE_USE') not in ('No', 'N'): return (n or 'Olathe trail', 'Shared-use path')
def jc(a):
    if a['Status'] != 'Open' or a['AgencyType'] in ('Private', 'Private - NP', 'School') or (a['UseComment'] or '').startswith('residents'): return
    if a['TRL_TYPE'] == 'Mtn Bike Trail': return (a['TrailName'] or 'Mountain bike trail', 'Mountain bike trail')
    if a['TRL_TYPE'] == 'Shared Use Path': return (a['TrailName'] or a['SharedName'] or f"{a['CityMuni']} shared-use path", 'Shared-use path')
def olb(a):
    if a['Status'] == 'Open': return ((a.get('ROAD_NAME') or 'Olathe') + ' bike lane', 'Bike lane')
def nc(a):
    if a['Trail_Use'] in ('PedBike', 'PedBikeEqu') and a['Legend_Tra'] in ('Trail (Official)', 'Path', 'Secondary Trails') and a['Trail_Type'] != 'Proposed': return (a['FULLNAME'] or 'Newcastle trail', 'Paved shared-use path' if a['Trail_Surf'] == 'Paved' else 'Multi-use trail')
def ck(k, f): print(k, collections.Counter(str(a.get(f)) for a, g in L[k]['F']).most_common(8))
ck('ola_t', 'BIKE_USE'); ck('ola_t', 'TRL_DISPLA'); ck('nc_n', 'Trail_Use')
p = lines('peo_trails', peo); o = lines('ola_t', olat); own += [r[2] for r in o]; o2 = lines('jc', jc); own += [r[2] for r in o2]; o3 = lines('ola_b', olb); n = lines('nc_n', nc)
if 'LINES' in sys.argv:
    dump('peoria_az_gis.json', 'peoriaaz', p, 'City of Peoria AZ (Trail System map linked in the records reply), Dec 2026')
    dump('olathe_johnson_county_ks.json', 'olatheks', o + o2 + o3, 'City of Olathe KS and Johnson County KS AIMS (public trail layers), Dec 2026')
    dump('newcastle_wa.json', 'newcastlewa', n, 'City of Newcastle WA (GIS data portal linked in records reply 26-147), Dec 2026')
