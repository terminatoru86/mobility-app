"""22 Dec 2026 (night): corrections after the independent check: planned / private / no-bikes records, repeated lines, blank names."""
import sys, json, re, math; sys.path.insert(0, '/tmp/crawl')
from cov import km; from shapely.geometry import LineString, Point; from shapely.strtree import STRtree
T = '/home/claude/mob2/data/trails_user/'; A = '/tmp/crawl/agd/'
g = lambda r, *k: ' | '.join(str(r.get(x)) for x in k if r.get(x) not in (None, '', ' '))
own = lambda r: any(re.search(r'own|manag|maint|juris', k, re.I) and re.fullmatch(r'\s*(private.*|hoa)\s*', str(v), re.I) for k, v in r.items())
note = lambda r, rx: any(re.search(r'comm|note|remark|restr|descr|class|season', k, re.I) and re.search(rx, str(v), re.I) for k, v in r.items())
def wau(r): return not ((g(r, 'Bike_Facility_1') not in ('', 'None')) or r.get('Signed_Bike_Route') == 'Yes' or r.get('Bike_Route_Num'))
def car(r): return own(r) or note(r, r'winter only|planned|proposed|future') or re.search('turf|mow', str(r.get('TrlSurface')), re.I) or (r.get('RoadBike') == 'No' and r.get('MtnBike') == 'No' and not re.search('asphalt|concrete|bitum|paved', str(r.get('TrlSurface')), re.I))
B = {'wausau_wi_gis': ('c73f4cfa6fd8', wau), 'carver_scott_mn_gis': ('a81eca1094f3', car), 'metc_mn_gis': ('732f5b7ad4d1', lambda r: re.search('proposed', str(r.get('TRAILNAME')), re.I)),
     'orange_county_ca_parks_gis': ('8732d8426511', lambda r: any('Hiking Only' in str(v) for v in r.values())), 'draper_ut_gis': ('2497def28d14', lambda r: 'No Bikes' in str(r.get('Restriction')) and 'Equestrian' in str(r.get('Name'))),
     'duluth_mn_gis': ('ce023faabd90', lambda r: str(r.get('PROPOSED') or '').strip() and str(r.get('YEAR_IMPL') or '0').strip() in ('0', '')), 'central_ohio_morpc_gis': ('cde77d6f16d0', lambda r: own(r) or note(r, r'proposed|^\s*sidewalk')),
     'central_iowa_trails_2026_gis': ('53710f33538d', lambda r: own(r) or any('Proposed Shared' in str(v) for v in r.values())), 'nps_bike_trails_gis': ('79ea02f88966', lambda r: 'Rend Trail' in str(r.get('TRLNAME'))),
     'volusia_fl_unpaved_gis': ('0224057f36bd', lambda r: 'Boardwalk' in g(r, 'TrailName', 'Name')), 'champaign_urbana_il_gis': ('032985aa483d', own), 'redmond_wa_trails_gis': ('56afb2678447', lambda r: r.get('d_Owner') == 'Private')}
def ls(x): return [LineString([c[:2] for c in p]) for p in (x.get('geometry') or {}).get('paths') or [] if len(p) > 1]
import glob, subprocess
new = subprocess.run(['git', 'diff', '--name-only', '--diff-filter=A', '98374c94', 'HEAD', '--', 'data/trails_user'], cwd='/home/claude/mob2', capture_output=True, text=True).stdout.split()
tot = 0
for p in new:
    k = p.split('/')[-1][:-5]; D = json.load(open(T + k + '.json')); b0 = sum(r['km'] for r in D); bad = good = None
    if k in B:
        d = json.load(open(A + B[k][0] + '.json')); bl = [l for x in d['f'] if B[k][1](x['attributes']) for l in ls(x)]; bad = STRtree(bl)
    seen = set(); O = []
    for r in D:
        L = []
        if r['name'].strip() in ('', 'bikeway', 'trail'): r['name'] = {'scag': 'Southern California bikeway', 'dakota': 'Dakota County trail'}.get(k.split('_')[0], 'Bikeway')
        elif re.fullmatch(r'\d{1,3}|[A-Z]\d?|Up|Vc', r['name'].strip()): r['name'] = {'scag': 'Southern California bikeway', 'nps': 'Park trail', 'orange': 'Orange County bikeway', 'texas': 'State park trail'}.get(k.split('_')[0], r['name'])
        r['name'] = re.sub(r'\b(\d+)(St|Nd|Rd|Th)\b', lambda m: m[1] + m[2].lower(), r['name'])
        if '(Construction)' in r['name']: continue
        for l in r['lines']:
            if bad is not None:
                m = LineString([(l[i + 1], l[i]) for i in range(0, len(l), 2)])
                if any(bl[j].buffer(.000035).covers(m) for j in bad.query(m)): continue
            pr = [tuple(l[i:i + 2]) for i in range(0, len(l), 2)]; key = tuple(min(pr, pr[::-1])) + ((r['name'],) if k == 'pennsylvania_bike_routes_gis' else ())
            if key in seen: continue
            seen.add(key); L.append(l)
        if L: r['lines'] = L; r['km'] = round(sum(km(l) for l in L), 2); O.append(r)
    b1 = sum(r['km'] for r in O); tot += b0 - b1
    if abs(b0 - b1) > .3: print(k, round(b0, 1), '->', round(b1, 1))
    if sum(r['km'] for r in O) < 1: print('  removed', k); import os; os.remove(T + k + '.json')
    else: json.dump(O, open(T + k + '.json', 'w'), separators=(',', ':'))
import os
if os.path.exists(T + 'good_neighbor_trail_fl.json'): os.remove(T + 'good_neighbor_trail_fl.json')
U = '/home/claude/mob2/data/user_official.json'; P = json.load(open(U)); n = len(P); P = [x for x in P if 'IttyBitty' not in str(x[3].get('name'))]; json.dump(P, open(U, 'w'), separators=(',', ':')); print('points', n, len(P)); print('removed km', round(tot))
