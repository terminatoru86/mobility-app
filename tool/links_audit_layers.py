"""Jan 2027, audit of every link in the offices' replies since 19 Nov: public map layers behind them, and the other bicycle layers of the same agency.
tool/links_audit_west.json / _east.json say, per layer, what to keep and how to name it.   python3 tool/links_audit_layers.py <folder> <folder with .geojson> west|east|test write [first] [last]"""
import sys, os
GJ, PART = sys.argv[2], sys.argv[3]
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec31h.py')).read(); exec(_s[_s.index('import sys, os'):_s.index("NP = 'Position")])
CF = json.load(open(f'tool/links_audit_{PART}.json')); nums = [int(a) for a in sys.argv[5:]]; CF = CF[nums[0]:nums[1]] if len(nums) > 1 else CF
ENV = {'re': re, 'str': str}
def EV(x, p): return eval(x, dict(ENV, p=p)) if x else None
for u in CF:
    f = f"{GJ}/{u['h']}.geojson"
    if not os.path.exists(f): print('no file', u['file']); continue
    rows = []; n = 0; w, nx, kx, px, cx = (compile(u[k], k, 'eval') if u.get(k) else None for k in ('where', 'name', 'kind_expr', 'planned', 'cap'))
    for F in json.load(open(f))['features']:
        p = F['properties']; g = F.get('geometry') or {}; c = g.get('coordinates')
        if not c: continue
        try:
            if w and not EV(w, p): continue
            nm = EV(nx, p); kd = (EV(kx, p) if kx else None) or u['kind']; pl = bool(EV(px, p)) if px else False; cap = EV(cx, p) if cx else None
        except Exception as e: print('  !', u['file'], e); continue
        if not nm: continue
        nm = re.sub(r'\s+', ' ', str(nm)).strip()
        if pl and '(planned)' not in nm and 'opening soon' not in nm: nm += ' (planned)'
        if g['type'] in ('LineString', 'MultiLineString'):
            for l in ([c] if g['type'] == 'LineString' else c):
                if len(l) > 1: rows.append((nm, kd, [(q[0], q[1]) for q in l]))
        elif kd in ('bicycle_parking', 'bicycle_repair_station', 'bicycle_rental', 'motorcycle_parking', 'compressed_air', 'moped_parking'):
            for q in ([c] if g['type'] == 'Point' else c):
                try: cap_ = str(int(float(cap))) if cap and float(cap) > 0 else None
                except Exception: cap_ = None
                P(q[1], q[0], {'bicycle_parking': 'rack', 'bicycle_repair_station': 'fix'}.get(kd, kd), nm, u['source'], **({'capacity': cap_} if cap_ else {})); n += 1
    if rows: go(u['file'], u['source'].replace(' public map (link in a records reply), Dec 2026', ''), rows)
    if n: print(u['file'], n, 'points')
    sys.stdout.flush()
addpts()
