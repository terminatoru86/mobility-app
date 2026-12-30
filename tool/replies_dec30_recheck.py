"""30 Dec 2026: second pass over every place that offices described in words (all replies_dec30_words*.py lists together).
The first pass left out a rack when another rack within 900 m had one word in common with it ("100 North Main Street" / "223 Lake Street").
Now a rack is left out only if one stands within 80 m, or one with the same name within 900 m.
    python3 tool/replies_dec30_recheck.py [write]"""
import glob, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); s = open(H + '/replies_dec30_words13.py').read()
L = []
for f in sorted(glob.glob(H + '/replies_dec30_words*.py')):
    t = open(f).read(); m = re.search(r'for l in """(.*?)"""', t, re.S)
    if m: L += m[1].strip().split('\n')
L += open(H + '/replies_dec30_words14.txt').read().strip().split('\n')
NO = ('Weston Community Center', 'Gill Town Hall', '701 Fitness', 'Eldorado city hall', 'Ellington Town Hall')   # wrong town, or the same rack under another name
P = []
for l in L:
    p = l.split('|')
    if len(p) == 6 and p not in P and not any(n in p[3] for n in NO): P.append(p)
a = s.index('P = [l.split'); b = s.index("P = [p for p in P if p[3] != 'x']")
s = s[:a] + s[b:]
i = s.index('    W = {x for x'); j = s.index('    if near: print(')
s = s[:i] + "    K = lambda n: re.sub(r'[^a-z0-9]', '', re.sub(r'bike|bicycle|racks?|parking|repair|station|public|city of|town of', '', (n or '').lower()))\n    if not near and K(name): near = [x for i in (-1, 0, 1) for j in (-1, 0, 1) for x in g.get((int(a * 100) + i, int(o * 100) + j), ()) if x[3].get('amenity') == am and hv(a, o, x[1], x[2]) < 900 and K(x[3].get('name')) == K(name)]\n" + s[j:]
s = s.replace("print('HAVE'", "0 and print('HAVE'")
print(len(P), 'places'); __file__ = H + '/x.py'; exec(s)
