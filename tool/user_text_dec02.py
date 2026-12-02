"""Racks / repair stations named in the text of the 2 Dec 2026 records replies (geocoded) -> data/user_official.json"""
import sys, os, json, time, hashlib, collections, urllib.request, urllib.parse
REPO = '/home/claude/mob2'
sys.path.insert(0, '/home/claude'); import add_pts
GCF = '/home/claude/mail2/geocache.json'
GC = json.load(open(GCF)) if os.path.exists(GCF) else {}


def geo(q):
    if q not in GC:
        u = 'https://photon.komoot.io/api/?' + urllib.parse.urlencode({'q': q, 'limit': 1})
        try:
            f = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'MOBIlity-data/1.0'}), timeout=20))['features']
        except Exception as e:
            print('geocoder error', q, e); return None
        GC[q] = [f[0]['geometry']['coordinates'][1], f[0]['geometry']['coordinates'][0],
                 ' '.join(str(f[0]['properties'].get(k) or '') for k in ('name', 'street', 'city', 'state'))] if f else None
        time.sleep(1.0); json.dump(GC, open(GCF, 'w'), indent=0)
    return GC[q]


# (place, state, geocoder query, name, amenity, extra tags, town centre for sanity check)
ROWS = [
    ('Huntington Woods', 'MI', 'Gillham Recreation Center, Huntington Woods, Michigan', 'Gillham Recreation Center bike racks', 'bicycle_parking', {}),
    ('Heath', 'MA', '18 Jacobs Road, Heath, Massachusetts', 'Heath municipal building bike rack', 'bicycle_parking', {}),
    ('Heath', 'MA', 'Sawyer Hall, Heath, Massachusetts', 'Sawyer Hall bike rack', 'bicycle_parking', {}),
    ('Lewistown', 'IL', '222 South Main Street, Lewistown, Illinois', 'Bike corral', 'bicycle_parking', {}),
    ('Hartland', 'VT', 'Hartland Public Library, Hartland, Vermont', 'Hartland Public Library bike rack', 'bicycle_parking', {}),
    ('Manitowish Waters', 'WI', 'Manitowish Waters Town Hall, Wisconsin', 'Town Hall bike racks (seasonal)', 'bicycle_parking', {}),
    ('Manitowish Waters', 'WI', 'Koller Park, Manitowish Waters, Wisconsin', 'Koller Park bike racks (seasonal)', 'bicycle_parking', {}),
    ('Cortland', 'OH', 'Willow Park, Cortland, Ohio', 'Willow Park bike rack', 'bicycle_parking', {}),
    ('East Montpelier', 'VT', '40 Kelton Road, East Montpelier, Vermont', 'Municipal office bike rack', 'bicycle_parking', {}),
    ('Paw Paw Township', 'MI', '114 North Gremps Street, Paw Paw, Michigan', 'Township office bike rack', 'bicycle_parking', {}),
    ('Perry', 'MI', 'Perry City Hall, Perry, Michigan', 'City Hall bike rack', 'bicycle_parking', {}),
    ('Perry', 'MI', 'Perry Community Library, Perry, Michigan', 'Library bike rack', 'bicycle_parking', {}),
    ('Lovelock', 'NV', '400 Dartmouth Avenue, Lovelock, Nevada', 'Public bike rack', 'bicycle_parking', {}),
    ('Lovelock', 'NV', '1115 Central Avenue, Lovelock, Nevada', 'Public bike rack', 'bicycle_parking', {}),
    ('Griswold', 'IA', '505 Main Street, Griswold, Iowa', 'Public library bike rack', 'bicycle_parking', {}),
    ('Stuttgart', 'AR', '321 South Main Street, Stuttgart, Arkansas', 'Pocket Park bike racks', 'bicycle_parking', {}),
    ('Sylvan Beach', 'NY', '808 Marina Drive, Sylvan Beach, New York', 'Village Municipal Building bike racks', 'bicycle_parking', {}),
    ('Sylvan Beach', 'NY', '601 Main Street, Sylvan Beach, New York', 'Main Street bike rack', 'bicycle_parking', {}),
    ('Sylvan Beach', 'NY', '301 Park Avenue, Sylvan Beach, New York', 'Amusement park entrance bike rack', 'bicycle_parking', {}),
    ('Exeter', 'WI', 'Exeter Park, Belleville, Wisconsin', 'Exeter Park bike rack', 'bicycle_parking', {}),
    ('Gold Bar', 'WA', '107 5th Street, Gold Bar, Washington', 'City Hall bike rack', 'bicycle_parking', {}),
    ('Woodstock', 'IL', '90 Church Street, Woodstock, Illinois', 'Train Depot bike racks', 'bicycle_parking', {}),
    ('Woodstock', 'IL', '414 West Judd Street, Woodstock, Illinois', 'Woodstock Public Library bike repair station (air pump)', 'bicycle_repair_station', {'service:bicycle:pump': 'yes'}),
    ('Woodstock', 'IL', '414 West Judd Street, Woodstock, Illinois', 'Woodstock Public Library bike and e-scooter rack (charging)', 'bicycle_parking', {'charging': 'yes'}),
    ('Quincy', 'IL', '614 Vermont Street, Quincy, Illinois', 'North 6th & Vermont bike rack', 'bicycle_parking', {}),
    ('Quincy', 'IL', '120 North 6th Street, Quincy, Illinois', 'North 6th & Hampshire bike rack', 'bicycle_parking', {}),
    ('West Peoria', 'IL', 'West Peoria City Hall, Illinois', 'City Hall bike rack', 'bicycle_parking', {}),
    ('Electric City', 'WA', '15 Western Avenue, Electric City, Washington', 'City park bike rack', 'bicycle_parking', {}),
    ('Leicester', 'VT', 'Leicester Town Office, Leicester, Vermont', 'Town Office bike rack', 'bicycle_parking', {}),
    ('Cunningham', 'KS', '100 West Fourth Street, Cunningham, Kansas', 'School bike rack', 'bicycle_parking', {}),
    ('Blackfoot', 'ID', 'Jensen Grove, Blackfoot, Idaho', 'Jensen Grove bike rack', 'bicycle_parking', {}),
    ('La Plata', 'MO', 'City Park, La Plata, Missouri', 'City park bike rack (north end, by the stage)', 'bicycle_parking', {}),
    ('Loup City', 'NE', 'Swimming Pool, Loup City, Nebraska', 'Swimming pool bike racks', 'bicycle_parking', {}),
    ('Howard', 'KS', '541 South Pennsylvania Avenue, Howard, Kansas', 'City swimming pool bike rack', 'bicycle_parking', {}),
    ('Searsmont', 'ME', 'Searsmont Town Office, Searsmont, Maine', 'Town office bike rack', 'bicycle_parking', {}),
    ('Westford', 'MA', 'Westford Town Common, Westford, Massachusetts', 'Town Common bike rack', 'bicycle_parking', {}),
    ('Haysi', 'VA', '215 Main Street, Haysi, Virginia', 'Haysi bike rack', 'bicycle_parking', {}),
    ('Haysi', 'VA', '215 Main Street, Haysi, Virginia', 'Haysi bike charging and repair station', 'bicycle_repair_station', {'charging': 'yes'}),
    ('Churchville', 'NY', '23 East Buffalo Street, Churchville, New York', 'Village Office bike rack', 'bicycle_parking', {}),
    ('Hammond', 'WI', 'Hammond Community Library, Hammond, Wisconsin', 'Public library bike rack', 'bicycle_parking', {}),
    ('Chariton', 'IA', 'Courthouse Square, Chariton, Iowa', 'Downtown square bike racks (corners)', 'bicycle_parking', {}),
    ('Truth or Consequences', 'NM', 'Ralph Edwards Park, Truth or Consequences, New Mexico', 'Ralph Edwards Park skate park bike rack', 'bicycle_parking', {}),
    ('Truth or Consequences', 'NM', 'Healing Waters Plaza, Truth or Consequences, New Mexico', 'Healing Waters Plaza bike rack', 'bicycle_parking', {}),
    ('Truth or Consequences', 'NM', 'Civic Center, Truth or Consequences, New Mexico', 'Civic Center bike rack', 'bicycle_parking', {}),
    ('Grand Junction', 'IA', 'Grand Junction Public Library, Grand Junction, Iowa', 'Library bike rack', 'bicycle_parking', {}),
    ('Grand Junction', 'IA', 'Grand Junction Pool, Grand Junction, Iowa', 'Pool bike rack', 'bicycle_parking', {}),
    ('Walton', 'NY', 'Walton Theatre, Gardiner Place, Walton, New York', 'Walton Theatre bike rack', 'bicycle_parking', {}),
    ('Osceola', 'NE', 'Osceola Public Library, Osceola, Nebraska', 'Library bike rack and scooter parking', 'bicycle_parking', {}),
    ('Osceola', 'NE', 'Ball Park, Osceola, Nebraska', 'Ball park bike rack and scooter parking', 'bicycle_parking', {}),
    ('Scottsville', 'NY', 'Johnson Park, Scottsville, New York', 'Johnson Park bike rack', 'bicycle_parking', {}),
    ('Scottsville', 'NY', 'Canawaugus Park, Scottsville, New York', 'Canawaugus Park bike rack', 'bicycle_parking', {}),
    ('Scottsville', 'NY', 'Canawaugus Park, Scottsville, New York', 'Canawaugus Park bike repair station', 'bicycle_repair_station', {}),
]
pts, miss = [], []
for city, st, q, nm, amen, extra in ROWS:
    c = geo(f'{city}, {st}')
    g = geo(q)
    if not g or not c or abs(g[0] - c[0]) > 0.12 or abs(g[1] - c[1]) > 0.15:
        miss.append(f'{city} {st}: {nm}'); continue
    t = {'amenity': amen, 'name': nm, **extra, 'source': f'City data: {city} {st} (public records reply, Dec 2026)'}
    pts.append(['usr/' + hashlib.sha1(f'{city}|{q}|{amen}'.encode()).hexdigest()[:10], round(g[0], 6), round(g[1], 6), t])
pts.append(['usr/' + hashlib.sha1(b'churchville-24smain').hexdigest()[:10], 43.103514, -77.884552, {'amenity': 'bicycle_parking', 'name': 'Bike rack (parking lot south of 24 S Main St)', 'source': 'City data: Churchville NY (public records reply, Dec 2026)'}])
# Manchester MO gave coordinates
pts.append(['usr/' + hashlib.sha1(b'manchester-mo-aquatic').hexdigest()[:10], 38.587781, -90.513054, {'amenity': 'bicycle_parking', 'name': 'Aquatic Center bike rack', 'source': 'City data: Manchester MO (public records reply, Dec 2026)'}])
pts.append(['usr/' + hashlib.sha1(b'manchester-mo-aquatic-rep').hexdigest()[:10], 38.587781, -90.513054, {'amenity': 'bicycle_repair_station', 'name': 'Aquatic Center repair stand', 'source': 'City data: Manchester MO (public records reply, Dec 2026)'}])
SRC = {p[3]['source'] for p in pts}
uo = json.load(open(REPO + '/data/user_official.json')); uo = [r for r in uo if r[3].get('source') not in SRC or 'Dec 2026' not in r[3]['source']]
json.dump(uo, open(REPO + '/data/user_official.json', 'w'), separators=(',', ':'))
k, dup = add_pts.add(pts, maxd=40)
print('text points', len(pts), 'added', k, 'near an existing pin', dup); print('not geocoded:', miss)
