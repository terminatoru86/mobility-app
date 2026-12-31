"""30 Dec 2026: City of Georgetown TX trails, public GIS named in the records release G040676-112526. Left out: Garey Park (riding and walking trails), nature trails, 'foot traffic only' and Twin Springs preserve.
python3 tool/maps_dec30z.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nR_ = lambda n, op")[0]
exec(_h)
N_ = {'RANDY MORROW TRL': 'Randy Morrow Trail', 'PICKETT TRL': 'Pickett Trail', 'SAN GABRIEL PARK LOOP': 'San Gabriel Park Loop', 'SOUTH SAN GABRIEL RIVER TRAIL': 'South San Gabriel River Trail', 'KATY CROSSING LOOP TRL': 'Katy Crossing Loop Trail'}
def gt(p):
    n, d, o = s_(p['NAME']), s_(p['DESC_']), s_(p['NOTES'])
    if 'Foot Traffic' in o: return None
    if n == 'BERRY SPRINGS TRL': return ('Berry Springs Trail', MU) if d in ('CONCRETE TRAIL', 'GRANITE TRAIL', 'YOUTH BIKE TRAIL') else None
    if n == 'GOODWATER TRL': return 'Goodwater Loop Trail', MTB
    if 'Wolf Ranch' in n: return 'Wolf Ranch Trail', MU
    return (N_[n], MU) if n in N_ else None
go('georgetown_tx', 'City of Georgetown TX trails public GIS (named in the records release G040676-112526), Dec 2026', LN('gt', gt))
