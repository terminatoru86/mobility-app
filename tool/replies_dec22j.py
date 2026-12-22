"""Records replies 22 Dec 2026 (j): Lewiston ME trails and paths map, Florence OR bike-friendly park routes."""
import json, sys
from shapely.geometry import LineString
from replies_dec22g import dump, km, DEC
a = json.load(open('/tmp/mf/lew.json'))['lines']
KIND = {'Riverside Greenway': 'Paved shared-use path', 'East Coast Greenway': 'East Coast Greenway route', 'College Area Recreational Route': 'Striped bike/ped lanes'}
le = [(f'Lewiston - {k}', KIND[k], LineString(l)) for k, ls in a.items() for l in ls if km(l) > .08]
fl = [('Florence bike-friendly park route', 'Bike-friendly route', LineString(l)) for l in json.load(open('/tmp/mf/flo_l.json')) if km(l) > .08]
for r in (le, fl): print(len(r), round(sum(km(list(x[2].coords)) for x in r), 1))
if 'LINES' in sys.argv:
    dump('lewiston_me.json', 'lewistonme', le, 'City of Lewiston ME records reply (map, georeferenced to streets)' + DEC)
    dump('florence_or.json', 'florenceor', fl, 'City of Florence OR records reply (Public Works bike map, georeferenced to streets)' + DEC)
