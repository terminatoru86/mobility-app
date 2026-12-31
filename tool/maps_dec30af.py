"""30 Dec 2026: Antares, Mountlake Terrace WA: bike rack on the as-built plan (Oct 2022) in records release C000537-121626, on 55th Ave W just south of 238th St SW.   python3 tool/maps_dec30af.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30x.py')).read(); exec(_h[:_h.index('def cut')])
c = cross((-122.32, 47.775, -122.29, 47.79), '55th Ave W', '238th St SW'); print(c)
o, a = c if c[0] < 0 else c[::-1]
point(round(a - 8.3 / 110540, 6), round(o - 5 / (111320 * .672), 6), {'amenity': 'bicycle_parking', 'bicycle_parking': 'stands', 'name': 'Bike rack, 55th Ave W at 238th St SW', 'operator': 'City of Mountlake Terrace', 'access': 'yes', 'source': 'City of Mountlake Terrace WA as-built plan (records release C000537-121626), Dec 2026'})
addpts()
