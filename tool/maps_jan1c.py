"""1 Jan 2027: places named in the Moorpark CA reply (release 26-335), located by address.   python3 tool/maps_jan1c.py <folder> write"""
import sys, os
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec31h.py')).read(); exec(_s[_s.index('import sys, os'):_s.index("NP = 'Position")])
S = 'City of Moorpark CA records release 26-335, Dec 2026'; NP = 'Position from the address, not surveyed'
for n, ad in (('Moorpark Metrolink Station', '300 High St'), ('Moorpark City Library', '699 Moorpark Ave'), ('Arroyo Vista Recreation Center', '4550 Tierra Rejada Rd'), ('Ruben Castro Human Services Center', '612 Spring Rd'), ('Tierra Rejada Park', '11900 Mountain Trail St'), ('Miller Park', '4530 Miller Pkwy'), ('Mammoth Highlands Park', '7000 Elk Run Loop'), ('Poindexter Park', '500 Poindexter Ave')):
    c = {'Moorpark Metrolink Station': (34.284925, -118.878239), 'Miller Park': (34.273271, -118.861694), 'Mammoth Highlands Park': (34.300347, -118.867382), 'Poindexter Park': (34.283734, -118.887877)}.get(n) or cen(ad + ', Moorpark, CA 93021')
    print(n, c)
    if not c: continue
    P(*c, 'rack', 'Bike rack, ' + n, S, note=NP)
    if 'Metrolink' in n: P(c[0] + .0001, c[1], 'motorcycle_parking', 'Motorcycle parking, ' + n, S, note=NP)
    if 'Tierra' in n: P(c[0] + .0001, c[1], 'fix', 'Bike repair station, ' + n, S, note=NP)
addpts()
