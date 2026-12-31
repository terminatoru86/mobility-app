"""Corrections after the first check of the 30 Dec imports (stray map labels and logo taken for paths, triple drawing, racks 10-26 m from one the app already has, names, facility types)."""
import json, os, re, math, glob
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = R + '/data/trails_user/'
hv = lambda a, b, c, d: math.hypot((a - c) * 110540, (b - d) * 111320 * math.cos(math.radians(a)))
km = lambda l: sum(hv(l[i], l[i + 1], l[i + 2], l[i + 3]) for i in range(0, len(l) - 3, 2)) / 1000
def ed(f, fn):
    p = T + f + '_links.json'; d = json.load(open(p)); o = []
    for r in d:
        r = fn(r)
        if r and r['lines']: r['km'] = round(sum(map(km, r['lines'])), 2); o.append(r)
    print(f, len(d), '->', len(o), round(sum(r['km'] for r in o), 2), 'km')
    if o: json.dump(o, open(p, 'w'), separators=(',', ':'), ensure_ascii=False)
    else: os.remove(p)
def lib(r):
    if r['id'] != 'a/4b956ec1b09f': return None
    r['lines'] = [l for l in r['lines'] if hv(l[0], l[1], 42.30077, -87.95473) < 5]; return r
ed('libertyville_il', lib)
ed('algonquin_il', lambda r: None if r['id'] == 'a/1c02f86178f7' else r)
def sch(r):
    bad = [(37.74091, -121.53109), (37.74091, -121.53062), (37.73272, -121.51933)]
    r['lines'] = [l for l in r['lines'] if not any(hv(l[0], l[1], *b) < 4 for b in bad)]; print('schulte parts', [(l[0], l[1], round(km(l), 2)) for l in r['lines']]); return r
ed('tracy_ca_schulte', sch)
NM = {'Tuahye Northsouth Trail': 'Tuhaye North South Trail', 'Tuhaye Eastwest Trail': 'Tuhaye East West Trail', 'Soldirer Hollow Trail System': 'Soldier Hollow Trail System', 'Gwt South Fork To Packard Cny': 'GWT South Fork to Packard Canyon'}
def was(r):
    if r['name'] in ('Line Ridge', 'Little Rabbit Long Ridge Loop', 'Pine Hollow-Minnie Creek'): return None
    if r['name'] in ('River Trail', 'Promontory Connector'): r['tags']['bike_facility'] = 'Shared-use path'
    r['name'] = NM.get(r['name'], r['name']); return r
ed('wasatch_county_ut', was)
ed('st_louis_county_mo', lambda r: None if r['id'] == 'a/49b2d9a67256' else r)
def dub(r): r['name'] = r['name'].replace('Eiterman Rd: Sr161-Bobcat Way', 'Eiterman Rd').replace('Ml "Red"', 'ML "Red"'); return r
ed('dublin_oh', dub)
def cot(r): r['name'] = r['name'].replace('Cotati', 'Cotati and Rohnert Park'); return r if 'and Rohnert Park and' not in r['name'] else None
ed('cotati_ca', cot)
P = R + '/data/user_official.json'; u = json.load(open(P)); n0 = len(u)
DEL = '''d7d45af2a0 b3a5d6f9c2 d7aa87beff 24273aeae8 7aa84e4fa2 d44c1e9f0b d65bb7e885 dc0a25b6d4 4022a33352 0a12071d73 b18da380fd 380b9eb01b 136b0033ea eabf51a05e 5860e70b74 ee776ff3cd 2063e238f2 5f2e86b2bb 4b19760856
cc4495dbb9 85c5d3e3f3 1a469cd002 704271f5cc 1dfa6a8aad 23ac31da7d 479590c25a'''.split()
SC = '045e90d472 4ef48681a5 a1dfe8d1da d344af7a52 13eba44b87'.split(); o = []; seen = set()
for r in u:
    k = r[0][4:]
    if r[0].startswith('usr/') and k in DEL: seen.add(k); continue
    t = r[3]; s = t.get('source', '')
    if s.startswith('Cape Cod Commission MA 2025 public bike rack'):
        t.pop('operator', None); t['name'] = t['name'].replace('Enterence', 'Entrance').replace('Marinia', 'Marina')
        if k in SC: t['name'] = t['name'].replace('Bourne', 'Sandwich')
        if k == 'ff1192fb7c': t['name'] = t['name'].replace('Yarmouth', 'Dennis')
    if s.startswith('City of Dublin OH public GIS') and t.get('name') == 'Bike rack, Dublin' and not t.get('capacity'): t.pop('operator', None); t.pop('access', None)
    o.append(r)
print('points', n0, '->', len(o), 'not found', set(DEL) - seen); json.dump(o, open(P, 'w'), separators=(',', ':'), ensure_ascii=False)
