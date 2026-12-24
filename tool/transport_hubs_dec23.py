"""Bike racks at airports and ferry terminals that were missing on the map, and rented city bike lockers, read on the
operators' own websites on 23 Dec 2026. The point is the terminal, garage or lot, not the surveyed rack.
Adds to data/user_official.json, by fixed id, so it can run again. python3 tool/transport_hubs_dec23.py"""
import json, os, hashlib
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'user_official.json')
W = 'Washington State Ferries'; SS = 'Seastreak'
RACK = [  # name, lat, lon, operator, spaces, note
 ('Coupeville ferry terminal', 48.159131, -122.672715, W, 6, 'One rack.'),
 ('Southworth ferry terminal', 47.512448, -122.496379, W, 8, 'One rack.'),
 ('Port Townsend ferry terminal', 48.111106, -122.759022, W, 12, 'One rack.'),
 ('Mare Island ferry terminal', 38.101244, -122.268941, 'San Francisco Bay Ferry', 0, 'Few spaces.'),
 ('Highlands ferry terminal', 40.40875, -73.996518, SS, 0, ''),
 ('Nantucket ferry terminal', 41.285607, -70.096097, SS, 0, ''),
 ('San Diego Airport Rental Car Center', 32.736986, -117.181642, 'San Diego International Airport', 0, 'On the south side of the building.'),
 ('Tampa Airport Rental Car Center', 27.962965, -82.534759, 'Tampa International Airport', 0, 'Covered, near ground transportation.'),
 ('Minneapolis-Saint Paul Airport Terminal 2', 44.874077, -93.228227, 'Metropolitan Airports Commission', 0, 'At the light rail station and the Ground Transport Center.'),
]
CS = dict(operator='City of Colorado Springs, Mountain Metro', phone='719-385-7433', email='Metro.Rides@coloradosprings.gov'); CSN = '$30 for 6 months plus a $45 key deposit.'
TC = dict(operator='City of Traverse City Parking', phone='231-922-0241', email='parking@traversecitymi.gov'); TCN = '$10 a month or $100 a year. 16 lockers in the two city garages.'
LOCK = [
 ('Woodmen Park-n-Ride', 38.931613, -104.815116, CS, 0, CSN), ('Tejon Park-n-Ride', 38.81502, -104.824498, CS, 0, CSN + ' At I-25 exit 140, southeast corner.'),
 ('City Parking Garage, Colorado Ave and Nevada Ave', 38.832404, -104.821687, CS, 0, CSN),
 ('Larry C. Hardy Parking Garage', 44.763312, -85.617532, TC, 0, TCN), ('Old Town Parking Garage', 44.759959, -85.622498, TC, 0, TCN),
 ('West Chicago Metra permit lot', 41.88114, -88.198887, dict(operator='City of West Chicago', phone='630-293-2200'), 0, '$10 a year plus a $10 key deposit.'),
]
def main():
    d = json.load(open(P, encoding='utf-8')); by = {r[0]: r for r in d}; n = len(d)
    def put(key, la, lo, t):
        i = 'usr/' + hashlib.md5(('hub|' + key).encode()).hexdigest()[:10]
        if i in by: by[i][1:] = [la, lo, t]
        else: d.append([i, la, lo, t]); by[i] = d[-1]
    for nm, la, lo, op, c, note in RACK:
        t = {'amenity': 'bicycle_parking', 'bicycle_parking': 'stands', 'name': 'Bike rack, ' + nm, 'operator': op, 'access': 'yes', 'source': op + ' official website, checked Dec 2026'}
        if c: t['capacity'] = str(c)
        if note: t['description'] = note
        put('rack' + nm, la, lo, t)
    for nm, la, lo, o, c, note in LOCK:
        put('lock' + nm, la, lo, {'amenity': 'bicycle_parking', 'bicycle_parking': 'lockers', 'name': 'Bike lockers, ' + nm, 'description': 'Rented: ' + note, 'fee': 'yes', 'access': 'customers', **o, 'source': o['operator'] + ' official website, checked Dec 2026'})
    m = by.get('usr/40c9d03f02')
    if m: m[3].update(capacity='10', description='Lease from the Village of Park Forest: $30 a year or $15 for half a year.')
    json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(n, '->', len(d))
if __name__ == '__main__': main()
