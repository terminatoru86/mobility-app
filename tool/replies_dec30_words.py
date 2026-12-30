"""30 Dec 2026: racks, repair stations and motorcycle spaces that offices described in words ("behind the library", "at the pool").
Address -> US Census geocoder; named place -> OpenStreetMap (Nominatim). A road, a town centre or a place in another town is refused.
Nothing is added when the app already has the same kind of place within 80 m.
    python3 tool/replies_dec30_words.py [write]"""
import collections, hashlib, json, math, os, re, sys, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); UA = {'User-Agent': 'MOBIlity-app/1.0'}
B, F, M = 'bicycle_parking', 'bicycle_repair_station', 'motorcycle_parking'
# town, state | kind | query (address, place or lat,lon) | name | spaces | operator
P = [l.split('|') for l in """
Birdsboro, PA|B|@40.253250,-75.813542|Bike rack, Birdsboro Watershed (Rustic Park)||Borough of Birdsboro
Birdsboro, PA|F|@40.253250,-75.813542|Bike repair station, Birdsboro Watershed (Rustic Park)||Borough of Birdsboro
Birdsboro, PA|B|@40.266638,-75.806069|Bike rack, Schuylkill River Trail trailhead||Schuylkill River Greenways
Birdsboro, PA|F|@40.266638,-75.806069|Bike repair station, Schuylkill River Trail trailhead||Schuylkill River Greenways
Winooski, VT|F|@44.490070909933266,-73.1850857623903|Bike repair station, Winooski||City of Winooski
Kountze, TX|B|@30.458334,-94.387404|Bike rack, Big Thicket Visitor Center||National Park Service
South Elgin, IL|F|SEBA Park|Bike repair station, SEBA Park||Village of South Elgin
Webster, MA|B|Chester C. Corbin Library|Bike rack, Webster library||Town of Webster
Lombard, IL|B|York Center Park|Bike racks, York Center Park||York Center Park District
Evangeline Township, MI|B|Kim Park|Bike rack, Kim Park|8|Evangeline Township
Evangeline Township, MI|B|Glenwood Beach|Bike rack, Glenwood Beach Park|8|Evangeline Township
Frankfort, IL|B|Commissioners Park|Bike rack, Commissioners Park||Frankfort Park District
Frankfort, IL|B|Jackson Creek Park|Bike rack, Jackson Creek Park||Frankfort Park District
Frankfort, IL|B|Indian Boundary Park|Bike rack, Indian Boundary Park||Frankfort Park District
Frankfort, IL|B|Michele Bingham Park|Bike rack, Michelle Bingham Park||Frankfort Park District
Syracuse, KS|B|102 W Avenue C|Bike rack, Hamilton County Library||City of Syracuse
Howard City, MI|B|117 W Williams St|Bike rack, Reynolds Township Library||Reynolds Township
Carlyle, IL|B|1096 Lake Rd|Bike rack, Carlyle Community Pool||City of Carlyle
Carlyle, IL|B|951 6th St|Bike rack, Carlyle Grade School||City of Carlyle
Carlyle, IL|B|General Dean Suspension Bridge|Bike rack, General Dean Suspension Bridge||City of Carlyle
Adams, MA|B|3 Hoosac St|Bike rack, Adams Visitor Center||Town of Adams
Montevideo, MN|B|Windom Park|Bike racks, Windom Park pool||City of Montevideo
Mosier, OR|B|Totem Park|Bike rack, Totem Park||City of Mosier
Grand County, UT|B|Arches Visitor Center|Bike rack, Arches Visitor Center||National Park Service
Mountain View, MO|B|Mountain View Public Library|Bike rack, Mountain View library||City of Mountain View
Colby, WI|B|505 W Spence St|Bike racks, 505 W Spence St|20|City of Colby
Rockland, ME|F|Tillson Avenue toilets|Bike repair station, Tillson Ave||City of Rockland
Prior Lake, MN|B|Sand Point Beach|Bike rack, Sand Point Beach||City of Prior Lake
Prior Lake, MN|B|Lakefront Park|Bike rack, Lakefront Park||City of Prior Lake
Prior Lake, MN|B|Oakland Beach|Bike rack, Oakland Beach||City of Prior Lake
Prior Lake, MN|B|Memorial Park|Bike rack, Memorial Park||City of Prior Lake
Prior Lake, MN|B|Willows Park|Bike rack, Willows Park||City of Prior Lake
Prior Lake, MN|B|Cardinal Ridge Park|Bike rack, Cardinal Ridge Park||City of Prior Lake
Prior Lake, MN|B|Green Oaks|Bike rack, Green Oaks Park||City of Prior Lake
Prior Lake, MN|B|Trillium Cove Park|Bike rack, Trillium Cove Park||City of Prior Lake
Prior Lake, MN|B|Summit Ridge|Bike rack, Summit Ridge Park||City of Prior Lake
Barnet, VT|F|147 Church St|Bike repair station, Barnet Public Library||Town of Barnet
Quogue, NY|B|172 Dune Rd|Bike rack, Quogue Village Beach||Village of Quogue
Darien, IL|B|Smart Oaks Park|Bike rack, Smart Oaks Park|8|Darien Park District
Darien, IL|B|7901 Cass Ave|Bike rack, Lindenwood Park|8|Darien Park District
Darien, IL|B|Westwood Park|Bike rack, Westwood Park|6|Darien Park District
Darien, IL|B|7301 Fairview Ave|Bike rack, Darien Park District Community Center|4|Darien Park District
Sycamore, IL|B|Sycamore Park District Community Center|Bike racks, Sycamore Community Center||Sycamore Park District
Proctorsville, VT|B|Proctorsville Green|Bike rack, Proctorsville Green||Town of Cavendish
Posen, IL|B|Memorial Park|Bike rack, Memorial Park|6|Posen Park District
Posen, IL|B|14701 S Sacramento Ave|Bike rack, Commissioners Park|6|Posen Park District
Fairfield, ID|B|Camas County Public Library|Bike rack, Camas County library||Camas County
Cambridge, VT|B|Cambridge Junction|Bike rack, Cambridge Junction rail trail park||Town of Cambridge
Brodhead, WI|B|Putnam Park|Bike racks, Brodhead Municipal Pool||City of Brodhead
Fitzgerald, GA|B|201 E Central Ave|Bike rack, 201 E Central Ave||City of Fitzgerald
Garden City, UT|B|Garden City Park|Bike rack, Garden City Park||Garden City
Ferdinand, IN|B|Ferdinand Old Town Lake|Bike racks, Old Town Lake||Town of Ferdinand
Ferdinand, IN|B|Forest Park High School|Bike rack, Forest Park High School gym||Town of Ferdinand
Sweet Home, OR|B|3225 Main St|Bike rack, Sweet Home City Hall||City of Sweet Home
Sweet Home, OR|F|3225 Main St|Bike repair station, Sweet Home City Hall||City of Sweet Home
Frazeysburg, OH|B|120 E 3rd St|Bike rack, Frazeysburg Elementary School||Village of Frazeysburg
Belfast, NY|B|1 King St|Bike racks, Belfast Central School||Town of Belfast
Atkinson, IL|B|298 W Center St|Bike rack, Atkinson park||Village of Atkinson
Irvington, NY|B|Irvington Public Library|Bike rack, Irvington Public Library||Village of Irvington
Irvington, NY|B|Irvington Station|Bike racks, Irvington train station||Village of Irvington
Greenville, MI|B|9322 S Greenville Rd|Bike rack, Eureka Township Hall|3|Eureka Charter Township
Assonet, MA|B|Hathaway Park|Bike rack, Hathaway Park||Town of Freetown
Assonet, MA|B|James White Memorial Library|x||x
Adel, IA|F|Rotary Plaza|Bike repair station, Rotary Plaza (Raccoon River Valley Trail)||City of Adel
Mayville, NY|F|15 W Lake Rd|Bike repair station, 13 W Lake Rd||Village of Mayville
Fairfield, ME|B|Mill Island Park|Bike rack, Mill Island Park||Town of Fairfield
Fairfield, ME|B|61 Water St|Bike rack, Fairfield Community Center||Town of Fairfield
Fairfield, ME|B|33 Lawrence Ave|Bike rack, Lawrence Public Library||Town of Fairfield
Fairfield, ME|B|Monument Park|Bike rack, Monument Park||Town of Fairfield
Stanley, ID|B|510 Eva Falls Ave|Bike rack, Stanley city office||City of Stanley
Auburn, MA|B|203 Pakachoag St|Bike racks, Pappas Recreational Complex||Town of Auburn
Wamego, KS|B|500 Ash St|Bike rack, Wamego Aquatic Center||City of Wamego
Wamego, KS|B|599 6th St|Bike rack, Wamego depot||City of Wamego
Wamego, KS|B|431 Lincoln Ave|Bike rack, Wamego library||City of Wamego
Jackson, MO|B|Jackson Civic Center|Bike rack, Jackson Civic Center||City of Jackson
Dayton, WA|B|Dayton City Park|Bike racks, City Park||City of Dayton
Dayton, WA|B|214 E Main St|Bike rack, Chamber of Commerce||City of Dayton
Egg Harbor Township, NJ|B|Tony Canale Park|Bike rack, Tony Canale Park||Egg Harbor Township
Egg Harbor Township, NJ|B|Egg Harbor Township Nature Reserve|Bike rack, Nature Reserve||Egg Harbor Township
Egg Harbor Township, NJ|B|Egg Harbor Township Community Center|Bike rack, Community Center||Egg Harbor Township
Ida Grove, IA|B|311 Barnes St|Bike rack, Ida Grove Recreation Center||City of Ida Grove
Ida Grove, IA|B|100 E 2nd St|Bike rack, Ida Grove library||City of Ida Grove
Ida Grove, IA|B|403 Barnes St|Bike rack, Ida Grove Elementary School||City of Ida Grove
Ida Grove, IA|B|900 John Montgomery Dr|Bike rack, Ida Grove High School||City of Ida Grove
Fairlee, VT|B|Fairlee Public Library|Bike rack, Fairlee library||Town of Fairlee
Fairlee, VT|B|Fairlee Town Hall|Bike rack, Fairlee Town Hall||Town of Fairlee
Melrose, MN|B|225 1st St NE|Bike rack, Melrose City Center||City of Melrose
Melrose, MN|B|105 E Main St|Bike shelter, Lake Wobegon Trail (near Coborn's)||City of Melrose
Worthington, MA|B|147 Huntington Rd|Bike rack, R. H. Conwell School||Town of Worthington
Dalworthington Gardens, TX|B|3299 Elkins Dr|Bike rack, Pappy Elkins Park||City of Dalworthington Gardens
Hinsdale, NH|B|Millstream Park|Bike rack, Millstream Park||Town of Hinsdale
Nashville, MI|B|Putnam Park|x||x
Diamondville, WY|B|Town Park|Bike rack, Diamondville Park||Town of Diamondville
Brookfield, WI|B|Marx Park|Bike racks, Marx Park||Town of Brookfield
Brookfield, WI|B|Wray Park|Bike racks, Wray Park||Town of Brookfield
Carrabelle, FL|B|312 SE 3rd St|Bike rack, 312 SE 3rd St||City of Carrabelle
Carrabelle, FL|B|700 Marine St|Bike rack, 700 Marine St||City of Carrabelle
Carlisle, MA|B|8 Lowell St|Bike rack, Ferns Country Store||Town of Carlisle
Carlisle, MA|B|83 School St|Bike rack, Carlisle Public School||Town of Carlisle
Carlisle, MA|B|22 Bedford Rd|Bike rack, Gleason Public Library||Town of Carlisle
Carlisle, MA|B|66 Westford St|Bike rack, Carlisle Town Hall||Town of Carlisle
Wilber, NE|B|204 S High St|Bike rack, Saline County Courthouse||Saline County
Keedysville, MD|B|Taylor Park|Bike rack, Taylor Park||Town of Keedysville
Pepperell, MA|B|Nashua River Rail Trail parking|Bike rack, Railroad Square (Nashua River Rail Trail)||Town of Pepperell
Pepperell, MA|F|Nashua River Rail Trail parking|Bike repair station, Railroad Square (Nashua River Rail Trail)||Town of Pepperell
Livingston, TN|B|140 S Spring St|Bike rack, Central Park||Town of Livingston
Littleton, NC|B|Post Office|Bike rack, Littleton post office||Town of Littleton
Boxborough, MA|B|29 Middle Rd|Bike rack, Boxborough Town Hall||Town of Boxborough
Boxborough, MA|B|Sargent Memorial Library|Bike rack, Sargent Memorial Library||Town of Boxborough
Pleasant Valley, MO|B|6500 Royal St|Bike rack, Hanson Park||City of Pleasant Valley
Silver Cliff, CO|B|612 E Main St|Bike rack, Silver Cliff Town Hall||Town of Silver Cliff
Silver Cliff, CO|B|1011 Butler St|Bike rack, Town Park||Town of Silver Cliff
Leslie, MI|B|Leslie Library|Bike rack, Leslie library||City of Leslie
Forest Hill, LA|B|Wanda Johnson Memorial Park|Bike rack, Wanda Johnson Memorial Park||Village of Forest Hill
Arundel, ME|B|257 Limerick Rd|Bike racks, Arundel Municipal Building||Town of Arundel
Hayward, WI|B|Shues Pond Park|Bike rack, Shue's Pond Park||City of Hayward
Hayward, WI|B|Hayward City Beach|Bike rack, City Beach||City of Hayward
Lake Fork, ID|B|76 E Lake Fork Rd|Bike rack, Valley County Pickleball Courts||Valley County
Gresham, NE|B|Gresham Park|Bike rack, Gresham park||Village of Gresham
Baldwinsville, NY|B|7350 Canton St|Bike rack, Van Buren Central Park pool||Town of Van Buren
Medford, MN|B|Medford Swimming Pool|Bike rack, Medford swimming pool||City of Medford
Medford, MN|F|Medford Central Park|Bike repair station, Central Park pavilion||City of Medford
Midlothian, IL|B|14500 Kostner Ave|Bike rack, Midlothian Athletic and Recreation Center|17|Midlothian Park District
Midlothian, IL|B|Bremen Heights Park|Bike rack, Bremen Heights Park|9|Midlothian Park District
Midlothian, IL|B|Memorial Park|Bike rack, Memorial Park|4|Midlothian Park District
Midlothian, IL|B|Kostner Park|Bike rack, Kostner Park|5|Midlothian Park District
Indian River Shores, FL|B|Beachcomber Lane beach access|Bike rack, Beachcomber Lane beach access|4|Town of Indian River Shores
Huntsville, UT|F|Huntsville Town Park|Bike repair station, Huntsville||Town of Huntsville
Thomaston, GA|B|335 Parkway Dr|Bike corral, Weaver Park|8|City of Thomaston
Lawrence, IL|B|Harvey Community Park|x||x
Gray, ME|B|24 Main St|Bike rack, Gray town campus|8|Town of Gray
Hanover, PA|B|Hanover Market House|Bike rack, Hanover Market House||Borough of Hanover
Hanover, PA|B|Guthrie Memorial Library|Bike rack, Hanover library||Borough of Hanover
Hanover, PA|F|Fat Bat Brewing|Bike repair station, Fat Bat Brewing Company||Fat Bat Brewing Company
Worth, IL|B|11601 S Pulaski Rd|Bike rack, Worth Township building||Worth Township
Arcadia, WI|B|Memorial Park|Bike racks, Memorial Park||City of Arcadia
Seminole, FL|B|9199 113th St|Bike rack, Seminole City Hall||City of Seminole
Eldorado, IL|F|901 4th St|Bike repair station, bike path near City Hall||City of Eldorado
Penn Valley, CA|B|Western Gateway Park|Bike racks, Western Gateway Park||Western Gateway Recreation and Park District
Cincinnati, OH|B|Clepper Park|Bike rack, Clepper Park||Union Township
Cincinnati, OH|B|Veterans Memorial Park|Bike rack, Veterans Memorial Park||Union Township
Hastings, MN|B|901 Maple St|Bike rack, Hastings Family Aquatic Center||City of Hastings
Hastings, MN|B|Roadside Park|Bike racks, Roadside Park courts||City of Hastings
Hastings, MN|F|Depot Park|Bike repair station, Depot Park||City of Hastings
Hastings, MN|B|Depot Park|Bike rack, Depot Park||City of Hastings
Riverdale Park, MD|F|Riverdale Park Town Center|Bike repair station, Town Center||Town of Riverdale Park
Verona, NY|B|6600 Germany Rd|Bike rack, Erie Canalway Trail||Town of Verona
Fridley, MN|B|6101 University Ave NE|x||x
Lockport, IL|S|1826 S Jefferson St|Skate and bike park, Lockport||Lockport Park District
Pittsfield, VT|S|40 Village Green|Pump track, Pittsfield||Town of Pittsfield
Beatrice, NE|S|102 S 24th St|Pump track, Beatrice||City of Beatrice
""".strip().split('\n')]
P = [p for p in P if p[3] != 'x']
hv = lambda a, b, c, d: math.hypot((a - c) * 110540, (b - d) * 111320 * math.cos(math.radians(a)))
def get(u):
    for t in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40))
        except Exception: time.sleep(3 * (t + 1))
    return None
C = '/tmp/words_cache.json'; cache = json.load(open(C)) if os.path.exists(C) else {}
def find(town, q):
    if q[0] == '@': a, o = map(float, q[1:].split(',')); return a, o, 'coordinates from the office'
    k = town + '|' + q
    if k in cache: return cache[k]
    r = None
    if q[0].isdigit():
        j = get('https://geocoding.geo.census.gov/geocoder/locations/onelineaddress?' + urllib.parse.urlencode(dict(address=q + ', ' + town, benchmark=4, format='json')))
        for m in ((j or {}).get('result') or {}).get('addressMatches', [])[:1]:
            z = m['matchedAddress']
            if z.split()[0] == q.split()[0] and not ({'N', 'S', 'E', 'W'} & set(z.split(',')[0].split()) ^ {'N', 'S', 'E', 'W'} & set(q.split())): r = (m['coordinates']['y'], m['coordinates']['x'], z)
    if not r:
        time.sleep(1.1); j = get('https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode(dict(q=q + ', ' + town, format='json', limit=3, addressdetails=1, countrycodes='us')))
        for m in j or []:
            if m['class'] in ('highway', 'boundary', 'place') and m['type'] not in ('house',): continue
            if (m.get('address') or {}).get('ISO3166-2-lvl4', 'US-' + town[-2:]) != 'US-' + town[-2:]: continue   # same name in another state
            r = (float(m['lat']), float(m['lon']), m['class'] + '/' + m['type'] + ' ' + m['display_name'][:110]); break
    cache[k] = r; json.dump(cache, open(C, 'w')); return r
u = json.load(open(ROOT + '/data/user_official.json')); g = collections.defaultdict(list)
for f in (u, json.load(open(ROOT + '/data/city_pts.json')), json.load(open(ROOT + '/data/public_maps.json'))):
    for r in f: g[(int(r[1] * 100), int(r[2] * 100))].append(r)
n = 0; bad = []; ride = []
for town, k, q, name, cap, op in P:
    z = find(town, q)
    if not z: bad.append((town, q)); continue
    a, o, w = z; am = {'B': B, 'F': F, 'M': M}.get(k)
    if k == 'S': ride.append((name, town, a, o, op, w)); print('ride', name, round(a, 5), round(o, 5), w); continue
    near = [x for i in (-1, 0, 1) for j in (-1, 0, 1) for x in g.get((int(a * 100) + i, int(o * 100) + j), ()) if x[3].get('amenity') == am and hv(a, o, x[1], x[2]) < 80]
    W = {x for x in re.findall(r'[a-z]{4,}', name.lower())} - {'bike', 'rack', 'racks', 'park', 'repair', 'station', 'public', 'library', 'city', 'town', 'hall', 'school', 'center', 'elementary', 'high', 'community', 'memorial'}
    if not near and W: near = [x for i in (-1, 0, 1) for j in (-1, 0, 1) for x in g.get((int(a * 100) + i, int(o * 100) + j), ()) if x[3].get('amenity') == am and hv(a, o, x[1], x[2]) < 900 and W & set(re.findall(r'[a-z]{4,}', (x[3].get('name') or '').lower()))]
    if near: print('HAVE', name, town, '|', near[0][3].get('name'), near[0][3].get('source', '')[:40]); continue
    t = {'amenity': am, 'name': name, 'operator': op, 'access': 'yes', 'source': f'{op} records reply, Dec 2026', 'note': 'Coordinates sent by the office' if q[0] == '@' else 'Position from the address or the place name, not surveyed'}
    if am == B: t['bicycle_parking'] = 'stands'
    if cap: t['capacity'] = cap
    r = ['usr/' + hashlib.sha1(f'{a:.6f},{o:.6f},{am}'.encode()).hexdigest()[:10], round(a, 6), round(o, 6), t]
    u.append(r); g[(int(a * 100), int(o * 100))].append(r); n += 1; print('new ', name, '|', town, '|', round(a, 5), round(o, 5), '|', w[:100])
print('ADDED', n, 'NOT FOUND', len(bad), bad)
if 'write' in sys.argv: json.dump(u, open(ROOT + '/data/user_official.json', 'w'), separators=(',', ':'), ensure_ascii=False)
