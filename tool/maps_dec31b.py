"""31 Dec 2026: Tri-city Bike Rack Data (Bloomington, Richfield, Edina MN; dashboard linked in a records reply): racks and tool stations; bike supply boxes map given by St. Louis County MO as its bike repair stations (proposed ones left out).
python3 tool/maps_dec31b.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nS = 'City of Dublin")[0]
exec(_h)
import xml.etree.ElementTree as ET
S = 'Tri-city Bike Rack Data, Bloomington, Richfield and Edina MN (public dashboard linked in a records reply), Dec 2026'
TY = {'Wave': 'wave', 'Inverted U': 'stands', 'Post & Ring': 'stands', 'Wheelwell Secure': 'wall_loops', 'Locker': 'lockers'}
for x in L('tri_racks'):
    p = x['properties']; o, a = x['geometry']['coordinates'][:2]; ad = s_(p['address'])
    if p['indoor'] == 'Yes' or p['indoor_bike_rack_use'] == 'Private': continue
    n = TT(ad.title()) if re.match(r'\d+ \S+ ', ad) else p['city']; c = p['no_of_bikes']; ty = TY.get(s_(p['bike_rack_type']), 'stands')
    t = R_(('Bike lockers, ' if ty == 'lockers' else 'Bike rack, ') + n, None, S, str(c) if c else None, ty)
    if p['covered'] == 'Yes': t['covered'] = 'yes'
    point(round(a, 6), round(o, 6), t)
    if 'Tool' in s_(p['bike_rack_amenities']): point(round(a, 6), round(o, 6), F_('Bike repair station, ' + n, None, S))
S = 'Bike Supplies Map, given by St. Louis County MO as its bike repair stations (records reply 26-22168), Dec 2026'; k = '{http://www.opengis.net/kml/2.2}'
for q in ET.parse(W + 'stl_boxes.kml').iter(k + 'Placemark'):
    n = (q.findtext(k + 'name') or '').strip(); c = (q.findtext('.//' + k + 'coordinates') or '').strip().split(',')
    if 'Proposed' in n or len(c) < 2: continue
    t = F_('Bike supply box, ' + re.sub(r'^MTB( \(\+?[^)]*\))? Box', 'trail box', n), None, S); t['description'] = 'Self-service box with bike supplies, kept by volunteers.'
    point(round(float(c[1]), 6), round(float(c[0]), 6), t)
addpts()
