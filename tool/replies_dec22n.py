"""22 Dec 2026: corrections after an independent inspection of the day's import (position of traced maps, repeated lines, wrong names, wrong points)."""
import sys, json, glob, re, math, gzip, collections, subprocess
sys.argv = [sys.argv[0], 'x'] + sys.argv[1:]
from replies_dec22h import Grid, uniq, kmc
from shapely.geometry import LineString
U = '/home/claude/mob2/data/trails_user/'
rd = lambda f: json.load(open(U + f + '.json'))
LS = lambda l: LineString(list(zip(l[1::2], l[::2])))
def wr(f, d):
    for r in d: r['km'] = round(sum(kmc(list(zip(l[1::2], l[::2]))) for l in r['lines']), 2)
    d = [r for r in d if r['lines']]; json.dump(d, open(U + f + '.json', 'w'), ensure_ascii=False, separators=(',', ':')); return round(sum(r['km'] for r in d), 1)
def dedupe(f, other=(), drop=None, base=None):
    d = rd(f); a = sum(kmc(list(zip(l[1::2], l[::2]))) for r in d for l in r['lines'])
    rows = [(i, j, LS(l)) for i, r in enumerate(d) if not (drop and drop.search(r['name'] or '')) for j, l in enumerate(r['lines']) if len(l) > 3]
    if base: rows = [r for r in rows if base.cover(r[2], .0002) < .85]
    keep = {(i, j) for i, j, _ in uniq(rows, other)}
    for i, r in enumerate(d): r['lines'] = [l for j, l in enumerate(r['lines']) if (i, j) in keep]
    print(f, round(a, 1), '->', wr(f, d))
def shift(f, east, north):
    d = rd(f)
    for r in d:
        for l in r['lines']:
            for i in range(0, len(l), 2): k = math.cos(math.radians(l[i])); l[i] = round(l[i] + north / 110940, 6); l[i + 1] = round(l[i + 1] + east / (111320 * k), 6)
    print(f, 'moved', wr(f, d))
if __name__ == '__main__':
    shift('ardmore_ok', -50, 60); shift('byron_mn', 60, -50); shift('kerman_ca', 15, 15)
    d = rd('rolla_mo')
    for r in d: r['lines'] = [l for l in r['lines'] if not any(abs(a - 37.92017) < .0004 and abs(b + 91.80648) < .0004 for a, b in zip(l[::2], l[1::2]))]
    print('rolla', wr('rolla_mo', d))
    d = [r for r in rd('jackson_county_or_bike') if not re.search(r'interstate|\bI-?5\b', r['name'] or '', re.I)]; print('jackson', wr('jackson_county_or_bike', d)); dedupe('jackson_county_or_bike')
    base = Grid(); n = 0
    for r in json.load(gzip.open('/tmp/aud/trails.json.gz')):
        if r['kind'] in ('bicycle', 'mtb'):
            for l in r['lines']:
                if len(l) > 3 and 43.4 < l[0] < 49.5 and -97.3 < l[1] < -89.4: base.add(LS(l)); n += 1
    print('base lines', n)
    mn = [LS(l) for f in ('saint_paul_mn', 'carver_scott_mn_trails', 'stearns_county_mn', 'byron_mn', 'medford_mn') if glob.glob(U + f + '.json') for r in rd(f) for l in r['lines'] if len(l) > 3]
    dedupe('minnesota_mndot', mn, re.compile(r'proposed|superior hiking|mini-?golf|\bski\b|snowmobile|snowshoe', re.I), base)
    for f in ('peoria_az_gis', 'redlands_ca', 'san_rafael_ca'):
        if glob.glob(U + f + '.json'): dedupe(f)
    for f in glob.glob(U + '*.json'):
        d = json.load(open(f)); c = 0
        for r in d:
            if (r['name'] or '').strip().lower() in ('', 'nan', '<null>', 'none') or re.match(r'None-\d', r['name'] or ''):
                r['name'] = (r['tags'].get('bike_facility') or 'Bike route').split(' (')[0]; c += 1
        if c: wr(f.split('/')[-1][:-5], d); print('names', f.split('/')[-1], c)
