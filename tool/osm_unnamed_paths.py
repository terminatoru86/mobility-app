#!/usr/bin/env python3
"""OpenStreetMap paths where bicycles are allowed and that have NO name (the named ones come from tool/bike_paths.py),
for one Geofabrik region, each named after what lies beside it: the street it runs along, the park, wood or campus it is in,
the river beside it, the two streets it joins, or the nearest street.

    osmium tags-filter region.osm.pbf w/highway w/leisure=park,... w/waterway=river,stream,canal -o near.osm.pbf   (the workflow)
    python3 tool/osm_unnamed_paths.py near.osm.pbf out.json.gz [report.txt]

Left out: sidewalks and crossings, private, planned or closed paths, golf paths, footways without a bicycle tag, what the app
already has (a stretch counts as known when a known route runs beside it within 25 m), pieces under 150 m.
Needs: osmium numpy scipy shapely
"""
import collections, glob, gzip, hashlib, json, math, os, re, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = 111320.0
OK = ('yes', 'designated', 'permissive')
ROADS = {'primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'living_street', 'trunk', 'pedestrian'}
SKIP_ST = {'06-02': 0}
BOXES = [(18.8, -161, 22.5, -154), (17.4, -68.2, 18.9, -65.0), (51, -180, 72, -129.9)]  # no Hawaii, Puerto Rico, Alaska
PARKS = {'park', 'nature_reserve', 'recreation_ground', 'common', 'garden'}


def wanted(t):
    """is it a path a bicycle may use, with no name"""
    hw, b = t.get('highway'), t.get('bicycle')
    if t.get('name') or t.get('access') in ('private', 'no', 'customers', 'permit') or b in ('no', 'dismount', 'private'):
        return False
    if t.get('footway') in ('crossing', 'sidewalk', 'traffic_island') or t.get('path') in ('crossing', 'sidewalk') or t.get('cycleway') in ('crossing', 'traffic_island'):
        return False
    if any(k in t for k in ('golf', 'golf_cart', 'construction', 'proposed', 'disused', 'abandoned', 'indoor')) or t.get('state') == 'proposed' or t.get('informal') == 'yes':
        return False
    if hw == 'cycleway':
        return True
    if hw in ('path', 'footway', 'bridleway', 'pedestrian'):
        return b in ('yes', 'designated') if hw != 'footway' else b == 'designated' or b == 'yes' and t.get('surface') in ('asphalt', 'paved', 'concrete', 'compacted', 'fine_gravel') and t.get('segregated') is not None
    if hw == 'track':
        return b == 'designated' and t.get('motor_vehicle') in ('no', 'private')
    return False


def xy(a, kx):
    a = np.asarray(a, float)
    return np.c_[a[:, 1] * kx, a[:, 0] * R]


def walk(p, step=20):
    d = np.hypot(*np.diff(p, axis=0).T)
    c = np.r_[0, np.cumsum(d)]
    if c[-1] == 0:
        return p[:1]
    k = np.linspace(0, c[-1], max(3, int(math.ceil(c[-1] / step)) + 1))
    return np.c_[np.interp(k, c, p[:, 0]), np.interp(k, c, p[:, 1])]


def length(p):
    return float(np.hypot(*np.diff(p, axis=0).T).sum())


def clean(n):
    n = re.sub(r'\s+', ' ', n.split(';')[0]).strip()
    for a, b in (('Street', 'St'), ('Avenue', 'Ave'), ('Road', 'Rd'), ('Drive', 'Dr'), ('Boulevard', 'Blvd'), ('Parkway', 'Pkwy'), ('Lane', 'Ln'), ('Highway', 'Hwy'), ('Court', 'Ct'), ('Place', 'Pl')):
        n = re.sub(r'\b' + a + r'\b(?=$| [NSEW]| (North|South|East|West))', b, n)
    return n


def read(pbf):
    """candidates; named streets, parks and waters in the 0.02 degree cells around them"""
    import osmium
    cell = lambda la, lo: (int(math.floor(la * 50)), int(math.floor(lo * 50)))
    P, near = [], set()

    class A(osmium.SimpleHandler):
        def way(self, w):
            t = w.tags
            if 'highway' not in t or not wanted(dict(t)):
                return
            try:
                g = [(round(n.lat, 6), round(n.lon, 6)) for n in w.nodes]
            except osmium.InvalidLocationError:
                return
            if len(g) < 2 or any(a <= g[0][0] <= c and b <= g[0][1] <= d for a, b, c, d in BOXES):
                return
            soft = t.get('surface') in ('dirt', 'ground', 'grass', 'unpaved', 'earth', 'mud', 'sand', 'woodchips') or 'mtb:scale' in t
            P.append((w.id, g, 'mtb' if 'mtb:scale' in t else 'soft' if soft else 'path', t.get('operator')))
            for la, lo in g[::4] + g[-1:]:
                i, j = cell(la, lo)
                near.update((i + a, j + b) for a in (-1, 0, 1) for b in (-1, 0, 1))
    A().apply_file(pbf, locations=True, idx='flex_mem')
    print('candidates', len(P), 'cells', len(near), flush=True)
    S, K, W = [], [], []

    class B(osmium.SimpleHandler):
        def way(self, w):
            t = w.tags
            n = t.get('name')
            if not n or len(n) < 3:
                return
            hw = t.get('highway')
            what = S if hw in ROADS else K if t.get('leisure') in PARKS or t.get('landuse') in ('recreation_ground', 'forest') or t.get('amenity') in ('university', 'college', 'school') or t.get('boundary') in ('protected_area', 'national_park') else W if t.get('waterway') in ('river', 'stream', 'canal') else None
            if what is None or t.get('access') == 'private':
                return
            try:
                g = [(q.lat, q.lon) for q in w.nodes]
            except osmium.InvalidLocationError:
                return
            if len(g) < 2:
                return
            if what is K:
                la, lo = [q[0] for q in g], [q[1] for q in g]
                a, b = cell(min(la), min(lo)), cell(max(la), max(lo))
                if (b[0] - a[0] + 1) * (b[1] - a[1] + 1) < 4000 and not any((i, j) in near for i in range(a[0], b[0] + 1) for j in range(a[1], b[1] + 1)):
                    return
            elif not any(cell(*q) in near for q in g):
                return
            what.append((n, g))
    B().apply_file(pbf, locations=True, idx='flex_mem')
    print('named streets', len(S), 'parks', len(K), 'waters', len(W), flush=True)
    return P, S, K, W


def known(box):
    """lines the app already has in the area"""
    from trails_merge import banned  # noqa: F401
    la0, lo0, la1, lo1 = box
    fs = glob.glob(os.path.join(ROOT, 'data', 'trails', 'trails*.json.gz')) + [os.path.join(ROOT, 'data', 'trails', 'paths.json.gz')] + glob.glob(os.path.join(ROOT, 'data', 'trails_user', '*.json'))
    for f in fs:
        for r in json.load(gzip.open(f) if f.endswith('.gz') else open(f, encoding='utf-8')):
            if r.get('kind') not in ('bicycle', 'mtb'):
                continue
            for l in r['lines']:
                if len(l) >= 4 and la0 < l[0] < la1 and lo0 < l[1] < lo1:
                    yield np.asarray(l, float).reshape(-1, 2)


def main(pbf, out, report=None):
    from scipy.spatial import cKDTree
    from shapely.geometry import LineString, Point, Polygon
    from shapely.strtree import STRtree
    from osm_routes import join
    P, S, K, W = read(pbf)
    a = np.array([p[1][0] for p in P])
    box = (*(a.min(0) - .3), *(a.max(0) + .3))
    zones = collections.defaultdict(lambda: [[], [], [], [], []])  # one flat zone per degree of latitude x 2 of longitude
    zone = lambda la, lo: (math.floor(la), math.floor(lo / 2))
    for p in P:
        zones[zone(*p[1][0])][0].append(p)
    for i, L in ((1, S), (2, K), (3, W)):
        for n, g in L:
            for z in {zone(la, lo) for la, lo in (g[0], g[len(g) // 2], g[-1])} | {zone(g[0][0] + d, g[0][1] + e) for d in (-.02, .02) for e in (-.02, .02)}:
                if z in zones:
                    zones[z][i].append((n, g))
    for l in known(box):
        for z in {zone(*q) for q in l[::20]} | {zone(*l[-1])}:
            if z in zones:
                zones[z][4].append(l)
    res, stat = [], collections.Counter()
    for z, (C, st, pk, wt, kn) in sorted(zones.items()):
        kx = R * math.cos(math.radians(z[0] + .5))
        flat = lambda g: [(lo * kx, la * R) for la, lo in g]
        ST, PK, WT = [], [], []
        for n, g in st:
            ST.append((n, LineString(flat(g))))
        for n, g in pk:
            if len(g) > 3 and g[0] == g[-1]:
                q = Polygon(flat(g)).buffer(0)
                if not q.is_empty:
                    PK.append((n, q))
        for n, g in wt:
            WT.append((n, LineString(flat(g))))
        TS, TP, TW = (STRtree([g for _, g in L]) if L else None for L in (ST, PK, WT))
        old = cKDTree(np.concatenate([walk(xy(l, kx)) for l in kn])) if kn else None

        def beside(t, w, r):
            hit = np.isfinite(t.query(w, distance_upper_bound=r)[0])
            if hit.any() and length(w) < r * 8:
                g = np.gradient(w, axis=0)
                g /= np.maximum(np.hypot(*g.T), 1e-9)[:, None]
                for i in np.where(hit)[0]:
                    v = t.data[t.query_ball_point(w[i], r)] - w[i]
                    hit[i] = (np.abs(v @ g[i]) <= 11).any()
            return hit

        def along(L, T, w, r):
            if T is None:
                return ''
            c = collections.Counter()
            for i in range(0, len(w), max(1, len(w) // 25)):
                d = w[min(i + 1, len(w) - 1)] - w[max(i - 1, 0)]
                n, q, best = np.hypot(*d), Point(w[i]), {}
                for j in T.query(q.buffer(r)):
                    g = L[j][1]
                    dd = g.distance(q)
                    if dd > r or not n:
                        continue
                    s = g.project(q)
                    e1, e2 = g.interpolate(max(s - 5, 0)), g.interpolate(min(s + 5, g.length))
                    e = np.array([e2.x - e1.x, e2.y - e1.y])
                    m = np.hypot(*e)
                    if m and abs(d @ e) / n / m > .85:
                        best[L[j][0]] = min(best.get(L[j][0], 99), dd)
                c[min(best, key=best.get) if best else ''] += 1
            n, k = c.most_common(1)[0]
            return n if n and k >= .5 * sum(c.values()) else ''

        def name(w, soft):
            n = name0(w, soft)
            n = re.sub(r'(?i)\b(trails?|greenway|path|bikeway) (path|trail)$', r'\1', n)
            n = n[:1].upper() + n[1:]
            return re.sub(r'\b(Number|No\.?|#) (?=(path|trail)$)', '', re.sub(r';[^;]*?(?=( path| trail|$))', '', n))

        def name0(w, soft):
            n = along(ST, TS, w, 35)
            if n:
                return clean(n) + ' path'
            if TP is not None:
                c, ar = collections.Counter(), {}
                pts = w[::max(1, len(w) // 12)]
                for q in pts:
                    q = Point(q)
                    for j in TP.query(q):
                        if PK[j][1].contains(q):
                            c[PK[j][0]] += 1
                            ar[PK[j][0]] = min(ar.get(PK[j][0], 1e18), PK[j][1].area)
                good = [n for n, k in c.items() if k >= .6 * len(pts) and not re.search(r'private|proposed|future|parcel|\bh\.?o\.?a\b|cemetery|golf|country club', n, re.I)]
                if good:
                    return re.sub(r'\s*#?\d+$', '', min(good, key=ar.get)) + (' trail' if soft else ' path')
            if TW is not None:
                g = LineString(w)
                c = collections.Counter()
                for q in w[::max(1, len(w) // 12)]:
                    b = min(((WT[j][1].distance(Point(q)), WT[j][0]) for j in TW.query(Point(q).buffer(120))), default=(999, ''))
                    c[b[1] if b[0] <= 120 else ''] += 1
                n, k = c.most_common(1)[0]
                if n and k >= .6 * sum(c.values()) and not re.match(r'(unnamed|drain|ditch|lateral)', n, re.I):
                    return n + (' trail' if soft else ' path')
            if TS is None:
                return ''
            what, o = 'Trail' if soft else 'Path', []
            for q in (w[0], w[-1]):
                b = min(((ST[j][1].distance(Point(q)), ST[j][0]) for j in TS.query(Point(q).buffer(90))), default=(999, ''))
                o.append(clean(b[1]) if b[0] <= 90 else '')
            if o[0] and o[1] and o[0] != o[1]:
                return f'{what} from {min(o)} to {max(o)}'
            if o[0] or o[1]:
                return f'{what} off {o[0] or o[1]}'
            g = LineString(w)
            b = min(((ST[j][1].distance(g), ST[j][0]) for j in TS.query(g.buffer(1500))), default=(9999, ''))
            return f'{what} near {clean(b[1])}' if b[0] <= 1500 else ''

        # pieces of one path joined end to end, a kind at a time
        by = collections.defaultdict(list)
        for _, g, k, _ in C:
            by[k].append(g)
        G, new = collections.defaultdict(list), []
        nt = [None, 0]
        for k in ('path', 'soft', 'mtb'):
            comp = collections.defaultdict(list)
            for g in by[k]:
                comp[(int(g[0][0] * 20), int(g[0][1] * 20))].append(g)  # only neighbours are tried
            for L in comp.values():
                for l in (join(L) if len(L) < 1500 else L):
                    w = walk(xy(l, kx))
                    d = length(w)
                    stat['km in OSM'] += d / 1000
                    ok = np.zeros(len(w), bool)
                    if old is not None:
                        ok |= beside(old, w, 25)
                    if new and not ok.all():
                        if len(new) - nt[1] > 60:
                            nt[0], nt[1] = cKDTree(np.concatenate(new)), len(new)
                        for t in [nt[0]] + ([cKDTree(np.concatenate(new[nt[1]:]))] if len(new) > nt[1] else []):
                            if t is not None:
                                ok |= beside(t, w, 12)
                    st_ = np.r_[0, np.cumsum(np.hypot(*np.diff(w, axis=0).T))]
                    if ok.mean() >= .65 or ok.all():
                        stat['km known'] += d / 1000
                        continue
                    i, runs = 0, []
                    while i < len(w):
                        if ok[i]:
                            i += 1
                            continue
                        j = i
                        while j + 1 < len(w):
                            nx = next((q for q in range(j + 1, min(len(w), j + 6)) if not ok[q]), None)
                            if nx is None:
                                break
                            j = nx
                        if st_[j] - st_[i] >= 150:
                            runs.append((i, j))
                        i = j + 1
                    for i, j in runs:
                        y = w[i:j + 1]
                        n = name(y, k != 'path')
                        if not n:
                            stat['km without any name'] += length(y) / 1000
                            continue
                        new.append(y)
                        q = LineString(y).simplify(4)
                        G[(n, k)].append([round(v, 5) for x_, y_ in q.coords for v in (y_ / R, x_ / kx)])
        km = lambda l: sum(math.hypot(l[i + 2] - l[i], (l[i + 3] - l[i + 1]) * math.cos(math.radians(l[i]))) for i in range(0, len(l) - 2, 2)) * 111.32
        for (n, k), L in G.items():
            # same name more than 1.5 km apart = different routes
            A = np.concatenate([np.asarray(l).reshape(-1, 2)[[0, len(l) // 4, -1]] * [R, kx] for l in L])
            par = list(range(len(L)))

            def f(i):
                while par[i] != i:
                    par[i] = par[par[i]]
                    i = par[i]
                return i
            for i, j in cKDTree(A).query_pairs(1500):
                par[f(i // 3)] = f(j // 3)
            H = collections.defaultdict(list)
            for i, l in enumerate(L):
                H[f(i)].append(l)
            for g in H.values():
                d = sum(map(km, g))
                if d < .2:
                    stat['km too short'] += d
                    continue
                stat['km new'] += d
                stat['routes'] += 1
                res.append({'id': 'u/' + hashlib.md5(f'{n}|{k}|{g[0][0]}|{g[0][1]}'.encode()).hexdigest()[:12], 'name': n, 'ref': None, 'kind': 'mtb' if k == 'mtb' else 'bicycle', 'network': None, 'operator': None,
                            'km': round(d, 2), 'tags': {'bike_facility': 'Mountain bike trail' if k == 'mtb' else 'Trail open to bicycles' if k == 'soft' else 'Shared-use path'}, 'source': 'OpenStreetMap', 'url': None, 'lines': g})
    seen, uniq = set(), []
    for r in res:
        if r['id'] not in seen:
            seen.add(r['id'])
            uniq.append(r)
    open(out, 'wb').write(gzip.compress(json.dumps(uniq, ensure_ascii=False, separators=(',', ':')).encode(), 9, mtime=0))
    txt = f'{os.path.basename(out)}: {len(uniq)} routes · ' + ' · '.join(f'{k} {v:,.0f}' for k, v in stat.items())
    print(txt)
    if report:
        open(report, 'w').write(txt + '\n')


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main(*sys.argv[1:])
