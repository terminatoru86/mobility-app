"""22 Dec 2026: Loveland CO lines marked Proposed (and their blank twins); Redlands lines already in the San Bernardino County file."""
src = open(__file__.replace('22t', '22s')).read(); exec(src[:src.index("prop = like(")])
prop = like('BicycleTransportation/Bikeways/MapServer/2', lambda a: S(a, 'TRAIL_TYPE') == 'Proposed'); drop('loveland_co', prop)
g = grid([l for r in rd('san_bernardino_county_ca') for l in r['lines'] if len(l) > 3 and 33.95 < l[0] < 34.15 and -117.3 < l[1] < -117.05]); drop('redlands_ca', lambda r, l: len(l) > 3 and g.cover(l) >= .85)
