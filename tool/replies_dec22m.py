"""22 Dec 2026 (night): Village of Caledonia WI, Map 2.6 'Existing Public Trails and Bikeways: 2023' (Park and Open Space Plan sent with the records reply), georeferenced to streets."""
import sys, json, gzip, glob, math
if len(sys.argv) < 2: sys.argv.append('x')
from replies_dec22 import *
from shapely.geometry import LineString
from shapely.strtree import STRtree
src = open(__file__.replace('22m', '22i')).read(); exec(src[src.index('D = '):src.index('load([(')])
load([(-88.0, 42.7, -87.7, 42.9)], ('caledonia_wi.json',))
K = {'Off-street trail': ('Racine County trail', 'Shared-use path'), 'On-street bikeway': ('Racine County bikeway (on-street)', 'Bike route'), 'Lake Michigan Pathway': ('Lake Michigan Pathway', 'Shared-use path')}
r = fresh([(*K[k], LineString(l)) for k, ls in json.load(open('/tmp/mf/cal.json'))['lines'].items() for l in ls if kmc(l) > .1])
if 'LINES' in sys.argv: dump('caledonia_wi.json', 'caledoniawi', r, 'Village of Caledonia WI records reply (Park and Open Space Plan, Map 2.6, routes as of 2023, georeferenced to streets), Dec 2026')
