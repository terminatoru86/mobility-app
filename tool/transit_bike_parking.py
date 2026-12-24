"""Bike racks, lockers and cages at transit places (bus stops, rail stations, transit centers, park and ride lots), nationwide,
read from the layers that agencies, states and regions publish themselves. Only places where the source says a rack or a
locker is there; the point is the stop or the station, not the surveyed rack. -> data/transit_bike_parking.json
    python3 tool/transit_bike_parking.py"""
import json, re, math, os, time, hashlib, collections, urllib.request, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'transit_bike_parking.json')
A = 'https://services%s.arcgis.com/%s/arcgis/rest/services/'
def get(u, t=90):
    for i in range(6):
        try:
            j = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 MOBIlity'}), timeout=t))
            if isinstance(j, dict) and j.get('error'):  # e.g. 429 too many requests: wait, never take it as an empty layer
                time.sleep(65 if j['error'].get('code') == 429 else 3); raise RuntimeError(j['error'])
            return j
        except Exception as e: err = e; time.sleep(3)
    raise err
yes = lambda v: str(v or '').strip().lower() in ('yes', 'y', '1', '1.0', 'checked', 'x')
def num(v):
    try: n = int(float(str(v).strip())); return n if 0 < n < 900 else 0
    except Exception: return 0
# layers.json (tool/transit_bike_layers.json): [{url, agency, date, place, name:[fields], rack, racks, spaces, locker, lockers, cage, where}]
def tidy(s):
    s = re.sub(r'\s+', ' ', str(s or '')).strip(' -,')
    up = bool(s) and s == s.upper()
    if up: s = re.sub(r"(?<![0-9])[A-Za-z][A-Za-z']*", lambda m: m[0] if len(m[0]) < 3 and m[0] in ('NB','SB','EB','WB','NE','NW','SE','SW','TC') else m[0].capitalize(), s)
    if up: s = re.sub(r'(?<=\d)(ST|ND|RD|TH)\b', lambda m: m[0].lower(), s)
    return s
def main():
    L = json.load(open(os.path.join(ROOT, 'tool', 'transit_bike_layers.json'), encoding='utf-8')); out = {}; rep = []
    try:
        import html
        p = urllib.request.urlopen(urllib.request.Request('https://bikelink.org/maps/list', headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read().decode()
        BL = [(float(x['latitude']), float(x['longitude'])) for x in json.loads(html.unescape(re.search(r'data-maps--list-locations-value="([^"]*)"', p)[1])) if x.get('latitude')]
    except Exception as e: BL = []; print('bikelink not read', e)
    print('BikeLink places', len(BL))
    for s in L:
        F = []; off = 0
        while True:
            j = get(s['url'] + '/query?' + urllib.parse.urlencode({'where': s.get('where', '1=1'), 'outFields': '*', 'outSR': 4326, 'resultOffset': off, 'resultRecordCount': 1000, 'f': 'json'}))
            f = j.get('features', []); F += f; off += len(f)
            if not f or not (j.get('exceededTransferLimit') or len(f) == 1000): break
        n = collections.Counter(); seen = {}
        for x in F:
            a = x['attributes']; g = x.get('geometry') or {}
            if not isinstance(g.get('x'), (int, float)): continue
            la, lo = round(g['y'], 6), round(g['x'], 6)
            if not (18 < la < 72 and -170 < lo < -65): continue
            st = ' '.join(str(v) for k, v in a.items() if re.search('status|inservice|discont|stop_in_use', k, re.I))
            if re.search(r'closed|inactive|removed|proposed|future|candidate|planned|discontinued|abandon', st, re.I): n['closed'] += 1; continue
            if any(k.lower() == 'inservice' and str(v) == '0' for k, v in a.items()): n['closed'] += 1; continue
            nr, nl = num(a.get(s.get('racks'))), num(a.get(s.get('lockers'))); sp = num(a.get(s.get('spaces')))
            txt = str(a.get(s.get('text')) or '').lower()
            rack = nr or sp or yes(a.get(s.get('rack'))) or 'rack' in txt or 'unsecured' in txt or s.get('all') == 'rack'
            lock = nl or yes(a.get(s.get('locker'))) or ('locker' in txt and 'and/or' not in txt) or s.get('all') == 'lockers'
            cage = yes(a.get(s.get('cage'))) or 'cage' in txt
            nv = [str(a[k]).strip() for k in s['name'] if str(a.get(k) or '').strip().lower() not in ('', 'undetermined', 'n/a', 'none')]
            nm = tidy(s.get('sep', ' / ').join(nv[:1] if s.get('first') else nv))[:80]
            for on, kind, word in ((rack, 'stands', 'Bike rack'), (lock, 'lockers', 'Bike lockers'), (cage, 'building', 'Secure bike room')):
                if not on: continue
                k = (kind, nm, round(la, 3), round(lo, 3))
                if k in seen:  # another rack of the same stop or station: one point, the spaces add up
                    n['twice'] += 1; q = seen[k]
                    if sp and kind == 'stands' and q: q['capacity'] = str(int(q.get('capacity', 0)) + sp)
                    continue
                seen[k] = None
                if kind != 'stands' and any(abs(la - p) < .0015 and abs(lo - q) < .002 for p, q in BL): n['on BikeLink'] += 1; continue
                t = {'amenity': 'bicycle_parking', 'bicycle_parking': kind, 'name': f'{word}, {nm}' if nm else f'{word} at {s["place"]}', 'operator': s['agency'], 'source': f'{s["agency"]} open data ({s["date"]})'}
                if kind == 'stands':
                    t['access'] = 'yes'; bits = [f'At {s["place"]}.'] + ([f'{nr} racks.'] if nr > 1 else [])
                    if sp: t['capacity'] = str(sp)
                else:
                    t['access'] = 'customers'; bits = [f'At {s["place"]}. Ask {s["agency"]} how to rent or get access.']
                    if nl and kind == 'lockers': t['capacity'] = str(nl)
                t['description'] = ' '.join(bits)
                i = 'usr/t' + hashlib.md5(f'{s["agency"]}|{kind}|{nm}|{la}|{lo}'.encode()).hexdigest()[:10]
                out[i] = [i, la, lo, t]; seen[k] = t; n[kind] += 1
        rep.append((s['agency'], len(F), dict(n))); print(s['agency'], '|', s['place'], '|', len(F), dict(n), '|', next((r[3]['name'] for r in reversed(out.values()) if r[3]['operator'] == s['agency']), ''), flush=True)
    json.dump(list(out.values()), open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('TOTAL', len(out), collections.Counter(r[3]['bicycle_parking'] for r in out.values()))
if __name__ == '__main__': main()
