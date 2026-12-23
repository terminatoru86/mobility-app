"""22 Dec 2026: Lewis-Clark Valley bike map (2018), named in the reply of Lewiston ID (request 26-1922); drawn from the vector PDF, fitted on seven street crossings."""
import sys
X = sys.argv[1:]
from replies_dec22n import *
from replies_dec22 import dump
base = Grid(); b = (-117.4, 46.2, -116.7, 46.6)
def ok(l): return len(l) > 3 and b[0] < l[1] < b[2] and b[1] < l[0] < b[3]
for r in json.load(gzip.open('/tmp/aud/trails.json.gz')):
    if r['kind'] in ('bicycle', 'mtb'): [base.add(LS(l)) for l in r['lines'] if ok(l)]
for f in glob.glob(U + '*.json'):
    if 'lewis_clark_valley' not in f: [base.add(LS(l)) for r in json.load(open(f)) for l in r['lines'] if ok(l)]
K = {'Bicycle Route': ('Lewis-Clark Valley bicycle route', 'Bike route'), 'Paved path': ('Lewis-Clark Valley paved path', 'Paved shared-use path'), 'Trail': ('Lewis-Clark Valley multi-use trail', 'Multi-use trail')}
R = [(*K[k], LineString(l)) for k, ls in json.load(open('/tmp/mf/lcv.json'))['lines'].items() if k in K for l in ls if len(l) > 1]
a = sum(kmc(list(r[2].coords)) for r in R); R = uniq([r for r in R if base.cover(r[2], .0002) < .85]); print('map', round(a, 1), 'new', round(sum(kmc(list(r[2].coords)) for r in R), 1), len(R))
if 'LINES' in X: dump('lewis_clark_valley.json', 'lcvmpo', R, 'Lewis-Clark Valley MPO bike map of 2018 (named in the records reply of Lewiston ID, georeferenced to streets), Dec 2026')
