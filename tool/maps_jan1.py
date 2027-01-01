"""1 Jan 2027, replies over the New Year: Assateague Island National Seashore MD, Ambridge PA.   python3 tool/maps_jan1.py <folder> write"""
import sys, os
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec31h.py')).read(); exec(_s[_s.index('import sys, os'):_s.index("NP = 'Position")])
NP = 'Position from the address or the place name, not surveyed'
for a, b, n, s in ((38.247603, -75.154502, 'Bike rack, Assateague Island Visitor Center', 'Assateague Island National Seashore, MD'), (38.198007, -75.159079, 'Bike rack, Life of the Forest nature trail', 'Assateague Island National Seashore, MD'),
    (38.200395, -75.162857, 'Bike rack, Old Ferry Landing', 'Assateague Island National Seashore, MD'), (38.198884, -75.156693, 'Bike rack, Life-Saving Service exhibit', 'Assateague Island National Seashore, MD'), (40.585864, -80.226737, 'Bike rack, 5th Street Park', 'Ambridge, PA')):
    P(a, b, 'rack', n, s + ' records reply, Jan 2027', note=NP)
addpts()
