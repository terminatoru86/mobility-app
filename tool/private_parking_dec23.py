"""23 Dec 2026: bike lockers, bike rooms and cages that need a rental, a permit, a card or a residence ("private parking"),
from the records replies (Norwalk, Burbank, Torrance, Arcata, Lincoln, Escondido, Round Rock) and the official pages of other
cities and agencies. Points are the station, the garage or the street corner named by the source, not a surveyed locker."""
import json, hashlib, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, 'data', 'user_official.json')
MT = dict(charge='$48 per year + $40 refundable deposit', phone='952-882-7500', operator='Minnesota Valley Transit Authority',
          website='https://www.metrotransit.org/bike-lockers')
PD = dict(charge='$50 for 3 months, $95 for 6 months + $95 refundable key deposit', operator='Portland Bureau of Transportation',
          website='https://www.portland.gov/transportation/walking-biking-transit-safety/services/apply-or-renew-your-bike-locker-rental')
rep = lambda c: f'{c} records reply, Dec 2026'
web = lambda c: f'{c} official website, checked Dec 2026'
# lat, lon, name, kind, count, fee, access, note, extra, source
R = [
 (33.916362, -118.059832, 'Bike lockers, Norwalk / Santa Fe Springs Metrolink', 'lockers', None, 'yes', 'customers', 'Rentals suspended until an upgrade. Lockers on the west and east sides of the station.',
  dict(charge='$24 for 6 months + $20 refundable deposit (when rentals are open)', phone='562-929-5550', operator='City of Norwalk', website='https://norwalk.org/city-hall/departments/norwalk-transit-system-nts/bicycle-lockers'), rep('City of Norwalk CA') + ' and city website'),
 (40.884393, -124.081806, 'Bike room, Hinarr Hu Moulik', 'building', None, None, 'private', 'Residents only.', {}, rep('City of Arcata CA')),
 (40.871755, -124.085349, 'Bike locker, Wildberries Marketplace', 'lockers', None, None, 'private', 'Employees only.', {}, rep('City of Arcata CA')),
 (33.119251, -117.090215, 'Bike lockers, Escondido Transit Center', 'lockers', None, None, 'customers', 'Ask at the transit center how to get a locker.', {}, rep('City of Escondido CA')),
 (40.812841, -96.704794, 'Bike corral, Center Park Garage (12th Street side)', 'building', None, 'yes', 'customers', 'Key card and signed agreement needed. No charge for monthly parkers of the City garages.',
  dict(charge='$20 key card fee', operator='City of Lincoln Park and Go', website='https://www.lincoln.ne.gov/City/Departments/Urban-Development/Park-and-Go/Bike-Storage'), web('City of Lincoln NE')),
 (40.81642, -96.713214, 'Bike lockers, Red 1 Garage (R Street side)', 'lockers', 18, 'yes', 'customers', 'Annual agreement with the City parking office.', dict(phone='402-441-7275', email='parking@lincoln.ne.gov', operator='City of Lincoln Park and Go', website='https://www.lincoln.ne.gov/City/Departments/Urban-Development/Park-and-Go/Bike-Storage'), rep('City of Lincoln NE') + ' and city website'),
 (33.552847, -117.674133, 'Bike lockers, Laguna Niguel / Mission Viejo Metrolink', 'lockers', 20, 'yes', 'customers', 'Rental agreement with the City.', dict(charge='$5 per month + $50 refundable key deposit', operator='City of Laguna Niguel', website='https://cityoflagunaniguel.org/1628/Bike-Locker-Permits'), web('City of Laguna Niguel CA')),
 (33.707938, -117.805992, 'Bike lockers, Tustin Metrolink', 'lockers', 8, 'yes', 'customers', 'Metrolink commuters only, 3-month agreement.', dict(charge='$16 per month, paid for 3 months', phone='714-573-3150', operator='City of Tustin', website='https://tustinca.org/1452/Rental-of-Bike-Lockers'), web('City of Tustin CA')),
 (34.094566, -117.648159, 'Bike lockers, Upland Metrolink', 'lockers', 16, 'yes', 'customers', '6-month rental, application and a bicycle license needed.', dict(charge='$25 deposit; ask the City for the rent', phone='909-291-2930', operator='City of Upland', website='https://uplandca.gov/bicycle-services'), web('City of Upland CA')),
 (33.867815, -118.356555, 'Bike lockers, Redondo Beach Transit Center', 'lockers', 12, 'yes', 'customers', 'Permit from the City; waitlist when full.', dict(charge='$24 for 6 months + $20 refundable deposit', phone='310-937-6660', operator='City of Redondo Beach', website='https://www.redondo.org/departments/community_services/transit/redondo_beach_transit_center/bike_lockers.php'), web('City of Redondo Beach CA')),
 (37.394612, -122.077106, 'Bike shelter, Downtown Mountain View Transit Center', 'shed', None, 'yes', 'customers', 'Access code after a rental agreement. The City bike lockers downtown have a waitlist.', dict(charge='$25 refundable deposit', operator='City of Mountain View', website='https://www.mountainview.gov/our-city/departments/public-works/roads-and-transportation/walking-and-bicycling-in-mountain-view'), web('City of Mountain View CA')),
 (41.989302, -88.116167, 'Bike lockers, Schaumburg Metra', 'lockers', 40, 'no', 'customers', 'Free lease with a signed agreement. 48 covered bike spaces at the station are open to all.', dict(charge='$75 refundable deposit', phone='847-923-3861', operator='Village of Schaumburg', website='https://villageofschaumburg.com/government/transportation/bicycles/bike-locker-rental-at-the-metra-station'), web('Village of Schaumburg IL')),
 (41.931143, -87.837092, 'Bike lockers, River Grove Metra', 'lockers', None, 'yes', 'customers', 'Lease from the Village.', dict(charge='$10 per month or $75 per year + $25 deposit', operator='Village of River Grove', website='https://rivergroveil.gov/367/Metra'), web('Village of River Grove IL')),
 (41.962503, -87.975135, 'Bike lockers, Wood Dale Metra', 'lockers', None, 'yes', 'customers', 'Rental agreement with the City.', dict(operator='City of Wood Dale', website='https://wooddale.com/about-wood-dale/commuter-resources/bike-locker-rental-program'), web('City of Wood Dale IL')),
 (41.498049, -87.702709, 'Bike lockers, Matteson Metra (Park Forest lot 2)', 'lockers', None, 'yes', 'customers', 'Lease from the Village of Park Forest.', dict(phone='708-748-1112', operator='Village of Park Forest', website='https://villageofparkforest.com/840/Metra-Station-Bike-Lockers'), web('Village of Park Forest IL')),
 (42.460368, -71.457738, 'Bike lockers, South Acton Station', 'lockers', None, 'yes', 'customers', 'Rented by the Town.', dict(charge='$100 per year or $14 per month', operator='Town of Acton', website='https://actonma.gov/677/Bike-Lockers'), web('Town of Acton MA')),
 (40.68157, -73.398141, 'Bike lockers, Copiague LIRR', 'lockers', 8, 'yes', 'customers', 'Rented by the Town of Babylon.', dict(charge='$60 per year + $40 refundable key deposit', operator='Town of Babylon', website='https://townofbabylonny.gov/256'), web('Town of Babylon NY')),
 (45.517858, -122.676935, 'Bike lockers, SW 4th & Yamhill', 'lockers', 30, 'yes', 'customers', 'All rented when checked; waitlist.', PD, web('City of Portland OR')),
 (45.513734, -122.675791, 'Bike lockers, SW 1st & Jefferson', 'lockers', 6, 'yes', 'customers', 'All rented when checked; waitlist.', PD, web('City of Portland OR')),
 (45.513604, -122.6781, 'Bike lockers, SW 3rd & Columbia', 'lockers', 5, 'yes', 'customers', 'All rented when checked; waitlist.', PD, web('City of Portland OR')),
 (45.513867, -122.679087, 'Bike lockers, SW 4th & Columbia', 'lockers', 7, 'yes', 'customers', 'All rented when checked; waitlist.', PD, web('City of Portland OR')),
 (45.519748, -122.681146, 'Bike room, 10th & Yamhill SmartPark garage', 'building', None, 'yes', 'customers', 'Permit and access card needed. Entrance on SW 9th Avenue. 32 bike racks inside; no cargo or long bikes.', dict(operator='City of Portland SmartPark', website='https://www.portland.gov/transportation/parking/bike-room'), web('City of Portland OR')),
 (44.720101, -93.178554, 'Bike lockers, 157th St. Station', 'lockers', None, 'yes', 'customers', 'Annual rental.', MT, web('Metro Transit MN')),
 (44.72561, -93.216635, 'Bike lockers, Apple Valley Transit Station', 'lockers', None, 'yes', 'customers', 'Annual rental.', MT, web('Metro Transit MN')),
 (44.764592, -93.219725, 'Bike lockers, Palomino Hills Park & Ride', 'lockers', None, 'yes', 'customers', 'Annual rental.', MT, web('Metro Transit MN')),
 (44.778913, -93.276148, 'Bike lockers, Burnsville Transit Station', 'lockers', None, 'yes', 'customers', 'Annual rental.', MT, web('Metro Transit MN')),
 (44.791451, -93.198526, 'Bike lockers, Blackhawk Park & Ride', 'lockers', None, 'yes', 'customers', 'Annual rental.', MT, web('Metro Transit MN')),
 (44.832162, -93.166505, 'Bike lockers, Eagan Transit Station', 'lockers', None, 'yes', 'customers', 'Annual rental.', MT, web('Metro Transit MN')),
 (48.751126, -122.475087, 'Bike lockers, Champion & Railroad (WTA station)', 'lockers', None, 'yes', None, 'Opened with the Movatic app, up to 10 days.', dict(charge='5 cents per hour', phone='360-778-7811', operator='City of Bellingham', website='https://cob.org/bike-lockers'), web('City of Bellingham WA')),
 (48.750548, -122.479445, 'Bike lockers, Commercial Street parking garage', 'lockers', None, 'yes', None, 'Opened with the Movatic app, up to 10 days.', dict(charge='5 cents per hour', phone='360-778-7811', operator='City of Bellingham', website='https://cob.org/bike-lockers'), web('City of Bellingham WA')),
 (40.588303, -105.078387, 'Bike cage, Civic Center parking garage (south end, lower level)', 'building', None, None, 'customers', 'For people with a parking garage permit.', dict(operator='City of Fort Collins', website='https://fcgov.com/bicycling/parking-instructions'), web('City of Fort Collins CO')),
 # open to everybody: not private parking, but learned in the same check
 (30.50747, -97.681029, 'Bike locker, Round Rock Transit Center', 'lockers', 4, 'no', 'yes', 'Space for 4 bikes, bring your own lock.', dict(operator='City of Round Rock'), rep('City of Round Rock TX')),
 (43.157921, -77.607238, 'Bike lockers, Mortimer Street Garage', 'lockers', None, 'no', 'yes', 'Free, first come first served, bring your own padlock.', dict(operator='City of Rochester', website='https://www.cityofrochester.gov/parking/bicycles'), web('City of Rochester NY')),
]
def dist(a, b, c, d): return math.hypot((a - c) * 111000, (b - d) * 111000 * math.cos(math.radians(a)))
def main():
    d = json.load(open(F, encoding='utf-8')); n0 = len(d); add = upd = 0
    # already on our map: give them the private-parking details from the same replies
    for r in d:
        t = r[3]; nm = t.get('name', '')
        if nm.startswith('Bike lockers (8), Mary K. Giordano'): t.update(bicycle_parking='lockers', capacity='8', access='customers', website='https://transit.torranceca.gov/what-s-new/torrance-transit-park-and-ride-regional-terminal'); upd += 1
        elif nm.startswith('Bike lockers - Burbank Airport-North'): t.update(access='customers', capacity='6', operator='City of Burbank', description='Ask the City how to get a locker.'); upd += 1
        elif nm.startswith('Bike room - Downtown Burbank Metrolink'): t.update(access='customers', operator='City of Burbank'); upd += 1
    for la, lo, nm, kind, cap, fee, acc, note, ex, src in R:
        i = 'usr/' + hashlib.md5(f'{nm}|{la}|{lo}'.encode()).hexdigest()[:10]
        t = {'amenity': 'bicycle_parking', 'bicycle_parking': kind, 'name': nm, 'description': note, 'source': src, **ex}
        if cap: t['capacity'] = str(cap)
        if fee: t['fee'] = fee
        if acc: t['access'] = acc
        if any(r[0] == i for r in d): continue
        near = [r for r in d if r[3].get('amenity') == 'bicycle_parking' and r[3].get('bicycle_parking') in ('lockers', 'building', 'shed') and abs(r[1] - la) < .002 and dist(la, lo, r[1], r[2]) < 60]
        if near: print('near, skipped:', nm, near[0][3].get('name')); continue
        d.append([i, la, lo, t]); add += 1
    json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False, **SEP)
    print('before', n0, 'added', add, 'updated', upd, 'now', len(d))
raw = open(F, encoding='utf-8').read(400)
SEP = {'separators': (',', ':')} if '",' in raw and '", ' not in raw else {}
if __name__ == '__main__': main()
