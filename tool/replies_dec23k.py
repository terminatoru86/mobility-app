"""23 Dec 2026 (night): Clark County WA bike map and trails, Santaquin UT trails (linked in the reply), Michigan bike-designated trails."""
import sys; YY = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
import replies_dec23i as H
from replies_dec23i import *
ncl = Near('clarkwa')
def clb(r, c):
    t = {1: 'Bike lane or wide shoulder', 2: 'Bike route (low traffic street)', 3: 'Bike route (wide outside lane)', 7: SUP, 8: 'Unpaved shared-use path'}.get(r['RouteType'])
    if t: return ((ncl(c) if r['RouteType'] < 4 else '') or ('Clark County multi-use path' if r['RouteType'] > 6 else 'Clark County bike route'), t)
def clt(r, c):
    n = V(r, 'TrailName')
    if r['Status'] != 'Open' or 'Yes' not in (r['MtnBike'], r['RoadBike']) or r['Motorized'] == 'Allowed' or 'Yes' in (r['ATV'], r['Motorcycle']) or 'Private' in V(r, 'AgencyType') or r['AgencyType'] == 'School District' or not n or M(NOT, n): return
    s = V(r, 'TrlSurface'); return (T(n), 'Paved trail' if s == 'Hard Surface' else MTB if s == 'Native Material' and r['RoadBike'] != 'Yes' else 'Trail open to bicycles')
def mich(r, c):
    n = V(r, 'Bike_Name'); 
    if M('propos', V(r, 'Comments')) or M('red pine|hemlock|pondside|north country(?!.*(north western|betsie))|union spring|horse trail', n) or 'Porcupine' in str(r): return    # proposed, or foot trails brought back by a 2017 layer
    if r['Status'] != 'Open' or r['Bike'] != 'Designated' or r['Use_Catego'] != 'Non-Motorized' or r['Owner'] == 'Private' or not n or n == 'Unspecified': return
    return (n, 'Paved trail' if r['Surface'] in ('Asphalt', 'Concrete') else MTB if 'Mount' in V(r, 'Bike_Recom') else 'Trail open to bicycles')
H.R[:] = [('clark_county_wa_bike_map', 'Clark County WA bike map GIS (public layer)', 'clbr', clb), ('clark_county_wa_trails', 'Clark County WA trails GIS, open and allowed for bicycles (public layer)', 'clat', clt),
 ('santaquin_ut_trails', 'City of Santaquin UT existing trails GIS (public layer)', 'sant', lambda r, c: V(r, 'Trail_Name') and (V(r, 'Trail_Name'), 'Paved trail' if r['Material'].startswith('Paved') else MTB)),
 ('michigan_bike_trails', 'Michigan DNR bike-designated trails (open, non-motorized; layer by West Michigan trail groups, 2017)', 'wmbt', mich)]
if __name__ == '__main__': H.Y[:] = YY; H.lines()
