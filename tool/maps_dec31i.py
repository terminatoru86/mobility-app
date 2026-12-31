"""31 Dec 2026, second release of portal files: Dona Ana County NM trails (existing ones), Cleveland Heights OH racks, repair stations and lanes, Romeoville IL trails and stations, Aberdeen WA repair stations.
Left out: proposed and planned lines, hiking-only and nature trails, roads.   python3 tool/maps_dec31i.py <folder> [write]"""
import sys, os
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec31h.py')).read(); exec(_s[_s.index('import sys, os'):_s.index("NP = 'Position")])
NP = 'Position from the address or the place name, not surveyed'; U = '/mnt/user-data/uploads/Downloads/'; X = ''; CH = '/home/claude/p31/x/ch/RecordsRequestMobility.gdb'
S = 'City of Cleveland Heights OH GIS (records release 26-908), Dec 2026'
for r, g in G(CH, layer='BikeRacks'): P(g.y, g.x, 'rack', 'Bike rack, ' + (street(' '.join(z_(r[k]) for k in ('ADDRESS', 'STREET')).strip()) or 'Cleveland Heights'), S)
for r, g in G(CH, layer='BikeRepairStations'): P(g.y, g.x, 'fix', 'Bike repair station, Cleveland Heights', S)
S = 'City of Aberdeen WA records reply PRR 26-361, Dec 2026'
P(46.965803, -123.79152, 'fix', 'Bike repair station, Pioneer Park', S, note=NP); P(46.944966, -123.84756, 'fix', 'Bike repair station, Bishop Athletic Complex (by the restrooms)', S, note=NP)
S = 'Village of Romeoville IL records reply 26-3782, Dec 2026'; P(41.645946, -88.098662, 'fix', 'Bike repair station, Lake Strini', S, note=NP)
addpts()
SD = 'Dona Ana County NM GIS (records release IPRA-2026-03338), Dec 2026'; fx = lambda v: z_(v).replace('DoÃ±a', 'Doña').replace('Multi Use', 'Multi-Use')
A = [(fx(r['Trail_Name']), MU, C(l)) for r, l in G(U + 'Dona_Ana_County_Trail_Database_April_2026.shp') if r['Status'] == 'Existing' and z_(r['Trail_Name'])]
A += [((n := fx(r['Trail_Name'])) + ('' if 'Trail' in n else ' path'), MU, C(l)) for r, l in G(U + 'MultiUse_Paths.shp') if z_(r['Trail_Name'])]
A += [(fx(r['ST_NAME']) + ' path', MU, C(l)) for r, l in G(U + 'Multi_use_trails.shp') if r['Status'] == 'Constructed' and z_(r['ST_NAME'])]
A += [('Tortugas Mountain trail ' + z_(r['Label']), MTB, C(l)) for r, l in G(U + 'Tortugas_trails.shp') if 'Biking' in z_(r['Public_Use']) and z_(r['Label'])]
A += [('Rio Grande Trail', MTB if 'Backcountry' in z_(r['Facility']) else MU, C(l)) for r, l in G(U + 'RioGrande_TrailAlignment_2022.shp') if z_(r['Status']) == 'Designated' and r['Facility'] in ('Shared Use Path', 'Sidepath', 'Unpaved Multi-Use Roadway', 'On-Levee', 'Urban Bikeway')]
go('dona_ana_nm', SD, A)
go('cleveland_heights_oh', 'City of Cleveland Heights OH GIS (records release 26-908), Dec 2026', [('', 'Protected bike lane' if r['TYPE'] == 'Protected' else BL, C(l)) for r, l in G(CH, layer='ExistingBikeInfrastructure')], True)
go('romeoville_il', 'Village of Romeoville IL trails map (linked in the records reply 26-3782), Dec 2026', [('', MU, l) for n, k, l in LN('romeo_t', lambda p: ('?', MU) if p['STATUS'] in ('Completed', 'Existing Path WC', 'Completed by Lewis U') else None)] + LN('romeo_f', lambda p: (p['Trail_Name'].strip(), MU) if p['Status'] == 'Existing' and p['Trail_Name'].strip() and 'Nature' not in p['Trail_Name'] and 'Woods' not in p['Trail_Name'] and p['Surface'] in ('Asphalt', 'Limestone Screenings') else None), True)
