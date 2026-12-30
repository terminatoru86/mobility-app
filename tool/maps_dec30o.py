"""30 Dec 2026: Shepard State Park, Gautier MS: the trail map sent by the city (drawing), fitted on the park roads (Census). The city confirmed on 30 Dec that the trails are open to cyclists.
   python3 tool/maps_dec30o.py <folder> [fit|write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30l.py')).read().split("\nS = 'City of Wheaton")[0]
exec(_h)
I = pymupdf.open(sys.argv[1] + 'shepard.pdf')[0].get_pixmap(dpi=200); I = np.frombuffer(I.samples, 'u1').reshape(I.h, I.w, I.n)[:, :, :3]
B = [[9.38112622e-01, 7.06862763e-02], [-7.46501713e-02, -9.19137564e-01], [-1.02497455e+03, 5.18987719e+02]]   # metres from 30.37845,-88.63106; median error 7 m on Navaho and Cherokee roads, 21 m on the small roads
def f(x, y):
    a, b = np.array([x, y, 1]) @ np.array(B); return float(a / (111320 * math.cos(math.radians(30.377))) - 88.63106), float(b / 110540 + 30.37845)
C = dict(Alpha=(249, 199, 102), Charlie=(84, 162, 128), Delta=(196, 21, 28), Echo=(67, 129, 145), Golf=(6, 104, 57), Juliet=(106, 189, 69), Oscar=(104, 187, 151), Papa=(242, 107, 93), Romeo=(121, 123, 187), Tango=(106, 163, 157), Whiskey=(247, 164, 157), Zulu=(132, 104, 124))
k = 4 / 3; T = [(0, 380, 320, 1240), (1040, 830, 1650, 1275), (1030, 60, 1650, 315), (745, 670, 895, 825), (600, 280, 668, 320), (748, 236, 818, 275), (740, 400, 798, 432), (990, 392, 1070, 425), (598, 490, 682, 524), (845, 540, 886, 566), (1140, 464, 1198, 496), (718, 660, 774, 690),
    (625, 785, 694, 820), (998, 750, 1066, 782), (792, 880, 858, 914), (956, 1046, 1022, 1078), (1298, 664, 1362, 698), (425, 380, 485, 432), (596, 752, 642, 790), (458, 836, 500, 874), (520, 985, 570, 1040), (408, 1040, 432, 1090), (1190, 362, 1265, 386), (1200, 425, 1270, 455), (1115, 478, 1142, 512), (958, 540, 998, 592)]
# text and pictures drawn over the trails are bridged below when the hole is short
T = [tuple(int(v * k) for v in t) for t in T]; R = []
Z = dict(Oscar=(320, 640, 760, 1240), Tango=(860, 660, 1110, 880), Charlie=(850, 300, 1300, 600), Zulu=(150, 60, 890, 520), Echo=(640, 360, 1230, 640), Whiskey=(500, 360, 780, 640))   # close colours: where each trail is on the drawing
for n, c in C.items():
    L = trace(I, c, 22, T, 30)
    for l in L:
        mx, my = l[len(l) // 2][0] / k, l[len(l) // 2][1] / k; a0, b0, a1, b1 = Z.get(n, (0, 0, 9999, 9999))
        if not (a0 < mx < a1 and b0 < my < b1): continue
        nm = 'Kilo' if n == 'Echo' and l[0][0] < 800 * k else n
        R.append((nm + ' Trail, Shepard State Park', 'Unpaved trail', [f(*p) for p in l[::4] + [l[-1]]]))
R = [(a, b, list(LineString(c).simplify(.00003).coords)) for a, b, c in R]
s = {}
for a, _, c in R: s[a] = s.get(a, 0) + km(c)
print({a.split()[0]: round(v / 1.609, 2) for a, v in s.items()}, 'miles')
if 'fit' in sys.argv:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    plt.figure(figsize=(11, 8.5))
    for i, n in enumerate(sorted(s)):
        for a, _, c in R:
            if a == n: plt.plot(*zip(*c), c=plt.cm.tab20(i))
    plt.savefig('/tmp/sho.png', dpi=80); sys.exit()
go('shepard_state_park_ms', 'City of Gautier MS, Shepard State Park trail map (records reply), Dec 2026', R)
