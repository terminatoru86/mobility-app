"""23 Dec 2026: racks named by address in the new replies (Posen Park District IL, Stanton CA)."""
import sys, json, urllib.request, urllib.parse; X = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
from replies_dec22 import rack, add_pts
from replies_dec21 import P, pts, bad
pts.clear()
def g(a):
    r = json.load(urllib.request.urlopen('https://geocoding.geo.census.gov/geocoder/locations/onelineaddress?' + urllib.parse.urlencode(dict(address=a, benchmark='Public_AR_Current', format='json')), timeout=40))['result']['addressMatches']
    return (r[0]['coordinates']['y'], r[0]['coordinates']['x'], r[0]['matchedAddress']) if r else None
for k, i, a, n, s in [('posenil', 'mem', '14200 S Campbell Ave, Posen, IL 60469', 'Bike rack at Memorial Park (about 6 bicycles)', 'Posen Park District IL records reply, Dec 2026'), ('posenil', 'com', '14701 S Sacramento Ave, Posen, IL 60469', 'Bike rack at Commissioners Park (about 6 bicycles)', 'Posen Park District IL records reply, Dec 2026'),
    ('stantonca', 'hall', '7800 Katella Ave, Stanton, CA 90680', 'Bike rack at Stanton City Hall', 'City of Stanton CA records reply, Dec 2026'), ('stantonca', 'frc', '11822 Santa Paula St, Stanton, CA 90680', 'Bike rack at Stanton Family Resource Center', 'City of Stanton CA records reply, Dec 2026'), ('stantonca', 'park', '10660 Western Ave, Stanton, CA 90680', 'Bike rack at Stanton Central Park', 'City of Stanton CA records reply, Dec 2026')]:
    v = g(a); print(n, v)
    if v: P(k, i, v[0], v[1], rack(s, n))
if 'ADD' in X: print('added, dup', add_pts.add(pts, 8))
