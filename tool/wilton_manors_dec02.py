"""Wilton Manors FL bike racks (Google My Maps linked in the city's records reply, 2 Dec 2026).
    python3 -I tool/wilton_manors_dec02.py /home/claude/mail2/eve/wilton_manors_racks.kml
"""
import sys, re, hashlib, xml.etree.ElementTree as ET
sys.path.insert(0, '/home/claude'); import add_pts
ns = {'k': 'http://www.opengis.net/kml/2.2'}
pts = []
for pm in ET.parse(sys.argv[1]).getroot().iter('{http://www.opengis.net/kml/2.2}Placemark'):
    c = pm.find('.//k:Point/k:coordinates', ns)
    if c is None: continue
    lon, lat = map(float, c.text.strip().split(',')[:2])
    name = (pm.findtext('k:name', '', ns) or '').strip()
    pts.append(['usr/' + hashlib.sha1(f'wm|{lat:.6f}|{lon:.6f}'.encode()).hexdigest()[:10], round(lat, 6), round(lon, 6),
                {'amenity': 'bicycle_parking', **({'name': name} if name else {}), 'source': 'City of Wilton Manors bike rack map (records reply, Dec 2026; city notes last updated 2021)'}])
print('Wilton Manors racks', len(pts), add_pts.add(pts, maxd=12))
