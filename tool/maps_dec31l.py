"""31 Dec 2026, replies of the afternoon: racks named by Mount Zion IL, Abbotsford WI, Hastings MN, Arches National Park and Thornton CO.   python3 tool/maps_dec31l.py <folder>"""
import sys, os
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec31h.py')).read(); exec(_s[_s.index('import sys, os'):_s.index("NP = 'Position")])
NP = {'note': 'Position from the address or the place name, not surveyed'}
for a, b, n, c, s, x in (
    (39.765306, -88.873199, 'Bike rack, Fletcher Park', '12', 'Mount Zion Township, IL', {}), (39.768045, -88.876079, 'Bike racks, Mt. Zion Junior-Senior High School', '52', 'Mount Zion Township, IL', {'note': 'School rack. Position from the place name, not surveyed'}),
    (39.774203, -88.879187, 'Bike racks, Mt. Zion Grade School', '30', 'Mount Zion Township, IL', {'note': 'School rack. Position from the address, not surveyed'}), (39.769564, -88.872125, 'Bike rack, Mt. Zion District Library', '9', 'Mount Zion Township, IL', {}),
    (44.947315, -90.319553, 'Bike rack, Municipal Building and Public Library', '9', 'Abbotsford, WI', {}), (44.736891, -92.859771, 'Bike racks, Hastings Family Aquatic Center', '20', 'Hastings, MN', {}),
    (38.782928, -109.595084, 'Bike rack, Devils Garden Trailhead', None, 'Arches National Park, UT', {}), (38.687113, -109.536636, 'Bike rack, The Windows Trailhead', None, 'Arches National Park, UT', {}),
    (39.867121, -104.958789, 'Bike racks, Thornton Community Center', None, 'Thornton, CO', {})):
    t = R_(n, None, s + ' records reply, 31 Dec 2026', c, 'stands'); t.update(NP); t.update(x); point(a, b, t)
addpts()
