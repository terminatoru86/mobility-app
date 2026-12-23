"""22 Dec 2026 (night): racks named in replies from Stanwood WA (request 26-178) and Camas County ID."""
import sys
if len(sys.argv) < 2: sys.argv.append('x')
from replies_dec22 import *
from replies_dec21 import geo2, pts, bad
R = lambda w, n: rack(f'{w} records reply (place named in the reply), Dec 2026', n)
geo2('26810 98th Ave NW', 'Stanwood, WA', 'stanwoodwa', R('City of Stanwood WA', 'Bike rack - Hamilton Landing Park')); geo2('9600 276th St NW', 'Stanwood, WA', 'stanwoodwa', R('City of Stanwood WA', 'Bike rack - Heritage Park'))
geo2('Camas County Public Library', 'Fairfield, ID', 'camascountyid', R('Camas County ID', 'Bike rack - Camas County Public Library'), poi=True)
W = 'Posen Park District IL'
geo2('14200 S Campbell Ave', 'Posen, IL', 'posenil', R(W, 'Bike rack - Memorial Park')); geo2('14701 S Sacramento Ave', 'Posen, IL', 'posenil', R(W, 'Bike rack - Commissioners Park'))
print(pts, bad)
if 'ADD' in sys.argv: print('added, dup', add_pts.add(pts, 8))
