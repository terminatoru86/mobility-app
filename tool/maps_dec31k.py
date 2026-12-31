"""31 Dec 2026: bike routes, lanes and shared-use paths of two regional layers named in records replies: the Southwestern Pennsylvania Commission (10 counties around Pittsburgh) and
Oakland County, MI (trails where the county allows bicycles).   python3 tool/maps_dec31k.py <folder> [write]"""
import sys, os
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec31h.py')).read(); exec(_s[_s.index('import sys, os'):_s.index("NP = 'Position")])
for key, f, src in (('SPC', 'spc_pa', 'Southwestern Pennsylvania Commission active transportation GIS (named in its records reply), Dec 2026'), ('OAK', 'oakland_county_mi_trails', 'Oakland County, MI trails GIS (named in its records reply), Dec 2026')):
    go(f, src, [(n, k, [(q[1], q[0]) for q in l]) for t, n, k, ls in json.load(open('tool/spc_oakland_routes.json')) if t == key for l in ls if len(l) > 1])
