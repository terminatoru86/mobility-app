"""30 Dec 2026: Peek-a-Boo Hill Trails, Cedarville MI (Clark Township brochure map: intermediate loop and black diamond mountain bike trails), traced from the map laid over Census crossings.   python3 tool/maps_dec30m.py <folder of linked_layers> [fit|write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30j.py')).read().split("\ns_ = 72")[0]
exec(_h)
B = (-84.42, 45.985, -84.34, 46.02)
if 'fit' in sys.argv:
    from collections import Counter
    for n in ('%State%', '%Blind%', '%129%', '%134%', '%Meridian%'): print(n, [[round(v, 4) for v in l.bounds] for l in roads(B, n)][:4])
D = '/home/claude/n1/a52/'
f = fitmap(B, [((925, 285), '%State Ave', '%Blind%'), ((912, 97), '%State Ave', '%129%'), ((921, 721), '%State Ave', '%134%')], 60)
P = lambda L: [f(620 + x / 4, 380 + y / 4) for x, y in L]
BLUE = [(1152, 76), (1127, 112), (1135, 135), (1105, 158), (1060, 156), (1005, 137), (978, 156), (832, 115), (775, 190), (700, 245), (667, 277), (595, 243), (530, 235), (477, 243), (445, 228), (418, 196), (404, 200), (374, 255), (362, 315), (320, 382), (298, 390), (215, 465), (145, 570), (110, 645), (47, 757), (70, 785), (113, 823), (172, 821), (208, 868), (255, 880), (298, 877), (322, 834), (365, 850), (450, 849), (487, 803), (520, 705), (526, 665), (487, 603), (490, 575), (575, 550), (590, 515), (592, 445), (605, 410), (652, 374), (650, 330), (667, 277)]
BLACK = [(537, 570), (545, 588), (566, 607), (573, 650), (565, 690), (578, 711), (594, 695), (598, 645), (630, 655), (637, 640), (618, 597), (645, 555), (655, 505), (668, 510), (660, 565), (640, 600), (650, 622), (668, 615), (680, 550), (685, 490), (712, 455), (745, 462), (780, 492), (825, 505), (852, 482), (885, 475), (895, 488), (880, 508), (853, 515), (845, 570), (820, 608), (765, 620), (738, 677), (690, 655), (650, 670), (632, 695), (640, 730), (678, 765), (660, 788), (640, 775), (602, 737), (583, 765), (545, 765), (528, 785), (505, 830), (500, 880), (470, 910), (445, 945), (425, 960), (405, 992), (392, 985), (440, 858)]
if 'fit' in sys.argv: print(round(km(P(BLUE)), 2), round(km(P(BLACK)), 2), P(BLUE)[0]); sys.exit()
S = 'Clark Township MI records reply (Peek-a-Boo Hill Trails brochure), Dec 2026'; a = P(BLUE)[0]
point(a[1], a[0], {'amenity': 'bicycle_repair_station', 'name': 'Bike repair station, Peek-a-Boo Hill Trails trailhead', 'operator': 'Clark Township', 'access': 'yes', 'source': S, 'note': '690 W State Ave, Cedarville; at the trailhead'})
addpts(); go('peek_a_boo_mi', 'Clark Township MI, Peek-a-Boo Hill Trails brochure (2025)', [('Peek-a-Boo Hill Trail, intermediate loop', MTB, P(BLUE)), ('Peek-a-Boo Hill Trail, Black Diamond', MTB, P(BLACK))])
