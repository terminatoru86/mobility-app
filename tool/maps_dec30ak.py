"""30 Dec 2026: places the offices named that are new or open soon, and Greer Park in Anna TX.
Anna: two racks, one on each side of Rosamond Pkwy (letter W008913-120926), placed at the two park entrances seen on the aerial photo.
Mountlake Terrace WA (release C000537-121626): Veterans Memorial Park trail and racks (2024 plan), Main Street phase 2 racks (stations 15+83 and 20+66 on 56th Ave W), Mountlake Village racks. Names say when it may not be open yet.
Edinburg TX and Johns Creek GA: trails marked under construction. Carlsbad CA: rack ordered in Dec 2026.   python3 tool/maps_dec30ak.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nR_ = lambda n, op")[0]
exec(_h)
def R(a, o, n, op, src, note, **k): point(a, o, {'amenity': 'bicycle_parking', 'bicycle_parking': 'stands', 'name': n, 'operator': op, 'access': 'yes', 'source': src, 'note': note, **k})
SA = 'City of Anna TX records reply (W008913-120926), Dec 2026'; near = 'Position approximate, from the office description'
R(33.366377, -96.570683, 'Bike rack, John Flavel Greer Park (north side)', 'City of Anna', SA, near)
R(33.364764, -96.570554, 'Bike rack, John Flavel Greer Park (south side)', 'City of Anna', SA, near)
SM = 'City of Mountlake Terrace WA plans (records release C000537-121626), Dec 2026'; MT = 'City of Mountlake Terrace'; soon = 'New project; may not be open yet'
P = lambda x, y: (round(47.786629 - (y - 942) * .5556 / 364700, 6), round(-122.311142 + (x - 1755) * .5556 / 245200, 6))
for x, y, n in ((642, 433, '60th Ave W'), (1222, 317, 'police station'), (1690, 1030, '58th Ave W')): R(*P(x, y), 'Bike rack, Veterans Memorial Park, ' + n, MT, SM, soon)
R(47.785474, -122.308541, 'Bike rack, 56th Ave W north of 236th St SW (opening soon)', MT, SM, soon)
R(47.786801, -122.308549, 'Bike rack, 56th Ave W north of 234th St SW (opening soon)', MT, SM, soon)
R(47.788500, -122.308670, 'Bike rack, Mountlake Village, 232nd St SW at 56th Ave W (opening soon)', MT, SM, soon)
R(47.788520, -122.309700, 'Bike rack, Mountlake Village, 232nd St SW at 57th Ave W (opening soon)', MT, SM, soon)
c = cross((-117.36, 33.14, -117.34, 33.16), 'Carlsbad Blvd', 'Sequoia Ave'); print('Sequoia', c)
if c: R(round(c[1] - 35 / 110900, 6), round(c[0] - 22 / 93200, 6), 'Bike rack, Carlsbad Blvd beach access south of Sequoia Ave (opening soon)', 'City of Carlsbad', 'City of Carlsbad CA work order 26-102 (records release R006821-113026), Dec 2026', soon)
addpts()
T = {'Veterans Memorial Park Transit Connection Trail': [[(560, 1480), (565, 1385), (620, 1275), (700, 1150), (790, 1065), (855, 965), (925, 915), (1000, 885), (1050, 840), (1060, 780), (1040, 690), (1045, 625), (1120, 597), (1200, 615), (1270, 710), (1305, 830), (1385, 950), (1500, 1020), (1600, 1035), (1690, 1000)]],
     'Veterans Memorial Park North Connector Trail': [[(600, 290), (640, 350), (700, 405), (770, 400), (830, 340), (930, 290), (1010, 255), (1080, 250), (1180, 285)]],
     'Veterans Memorial Park Campus Connector Trail': [[(1130, 290), (1190, 360), (1185, 450), (1165, 530), (1210, 590)]]}
go('mountlake_terrace_wa_new', SM, [(n, MU, [P(*q)[::-1] for q in l]) for n, L_ in T.items() for l in L_])
G = '/home/claude/gq/'
E_ = gpd.read_file(G + 'p5/EDINBURG_HIKE_N_BIKE_TRAILS_261210__1_.shp').to_crs(4326); E_ = E_[E_.PHASE == 'CONSTRUCTION']
go('edinburg_tx_new', 'City of Edinburg TX GIS files (records release R000239-120326), Dec 2026', [('Freddy Gonzalez Hike and Bike Trail (under construction)', MU, [(p[0], p[1]) for p in l.coords]) for g in E_.geometry for l in getattr(g, 'geoms', [g])])
J = gpd.read_file(G + 'jc/Bike/Sidewalk_Trails.shp').to_crs(4326); J = J[(J.BuildStatu == 'Under Construction') & (J.Type == 'Trail')]; print('Johns Creek under construction', len(J))
go('johns_creek_ga_new', 'City of Johns Creek GA GIS files (records release J000964-120326), Dec 2026', [('', 'Side path', [(p[0], p[1]) for p in l.coords]) for g in J.geometry for l in getattr(g, 'geoms', [g])], True)
