"""Cuts the bike routes (data/trails/trails.json.gz) into small 1° pieces the app downloads by area.

  python3 tool/trails_tiles.py            -> data/trails/tiles/t_<lat>_<lon>.json.gz + index.json

Each piece is a list of routes: [id, name, kind, km, operator, from, to, website, lines, sights]
  kind  : bicycle / mtb / motorcycle
  lines : the route's pieces in riding order, each a flat [lat, lon, lat, lon, ...] list (simplified to ~30 m)
  sights: what riders see along the way, [[km from the start, 'L' | 'R' | 'on', name, kind, lat, lon], ...] (canyons, waterfalls,
          peaks, lakes, bridges, lighthouses, monuments, statues, museums, viewpoints), from tool/bike_paths.py
The same route published twice (same name, length and start) is kept once; routes named only with a code
(\"Nfst-2925720\", \"10\") are left out: a rider can't tell what they are.
"""
import glob
import gzip
import json
import math
import os
import re
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EPS = 0.0003  # ~30 m
K = 0.75  # longitude squeeze at US latitudes
# not for riders: canoe / kayak / water trails, horses, snowmobiles, skis, walking-only names
NOT_RIDE = re.compile(r'\b(canoe|kayak|paddl\w*|water\s*trail|portage|equestrian|bridle|horse\s*(trail|path|camp|loop|mapseg)|horse/|/horse|snowmobile|ski\s*trail|nordic|'
                      r'snowshoe|nature\s*walk|walking\s*(trail|path|tour)|hiking\s*only|foot\s*path|interpretive\s*walk)\b', re.I)
STREET = re.compile(r'^(path|bikeway) (from|off) |\b(canoe|kayak|bridle)\b.*\b(rd|road|st|street|ave|avenue|dr|drive|ln|lane|pkwy|parkway|blvd|way|ct|cir)( [nsew]{1,2})?( path)?$', re.I)  # 'Old Canoe Creek Rd' is a street
CODE = re.compile(r'^(?!\d{2,5} [NSEW]$)(nfst|nfsr|fsr|fs|nf|tr|trail|route|rte)?[\s#._-]*[\d\W]*[a-z]?$', re.I)


def dp(pts, eps=EPS):
    """Douglas-Peucker without recursion depth problems."""
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        ax, ay = pts[a][1] * K, pts[a][0]
        bx, by = pts[b][1] * K, pts[b][0]
        dx, dy = bx - ax, by - ay
        ll = dx * dx + dy * dy
        best, bi = -1.0, -1
        for i in range(a + 1, b):
            px, py = pts[i][1] * K, pts[i][0]
            if ll == 0:
                d = math.hypot(px - ax, py - ay)
            else:
                t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / ll))
                d = math.hypot(px - ax - t * dx, py - ay - t * dy)
            if d > best:
                best, bi = d, i
        if best > eps:
            keep[bi] = True
            stack += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]


def gap(p, q):
    return math.hypot((p[1] - q[1]) * K, p[0] - q[0])


def order(segs):
    """Puts the pieces of a route one after the other (nearest end next), flipping them when needed."""
    if len(segs) < 2:
        return segs
    left = sorted(segs, key=len, reverse=True)
    # start from the piece whose start is farthest from everything else (one end of the route)
    chain = [left.pop(0)]
    while left:
        end, start = chain[-1][-1], chain[0][0]
        best = None
        for i, s in enumerate(left):
            for where, flip, d in (('end', False, gap(end, s[0])), ('end', True, gap(end, s[-1])),
                                   ('start', True, gap(start, s[0])), ('start', False, gap(start, s[-1]))):
                if best is None or d < best[0]:
                    best = (d, i, where, flip)
        _, i, where, flip = best
        s = left.pop(i)
        if flip:
            s = s[::-1]
        if where == 'end':
            chain.append(s)
        else:
            chain.insert(0, s)
    return chain


SG = 0.05  # sight grid cell (deg)


def load_sights():
    """Sights from tool/bike_paths.py ([lat, lon, name, kind, seen_from_m]) in a grid."""
    f = os.path.join(ROOT, 'data', 'trails', 'sights.json.gz')
    if not os.path.exists(f):
        return None
    grid = {}
    for sgt in json.load(gzip.open(f)):
        grid.setdefault((math.floor(sgt[0] / SG), math.floor(sgt[1] / SG)), []).append(sgt)
    print(f'sights: {sum(len(v) for v in grid.values())}')
    return grid


def sights_along(segs, grid, most=12):
    """What riders see along the route, from its start: [[km, side, name, kind], ...], side L (left) / R (right) /
    on (the route passes it). Each piece is turned to run away from the start (so left / right are true for a rider
    going start -> end), and km counts only the ridden pieces, not the jumps between them."""
    if not segs or len(segs[0]) < 2:
        return []
    k = math.cos(math.radians(segs[0][0][0]))
    def xy(p):
        return (p[1] * k * 111320, p[0] * 110540)
    s0 = xy(segs[0][0])
    pieces, offset = [], 0.0
    for gi, sg in enumerate(segs):
        pts = [xy(p) for p in sg]
        if gi and math.dist(pts[-1], s0) < math.dist(pts[0], s0):
            pts = pts[::-1]
        cum = [0.0]
        for i in range(1, len(pts)):
            cum.append(cum[-1] + math.dist(pts[i], pts[i - 1]))
        pieces.append((pts, cum, offset))
        offset += cum[-1]
    allp = [p for sg in segs for p in sg]
    la = [p[0] for p in allp]
    lo = [p[1] for p in allp]
    cand = []
    for i in range(math.floor((min(la) - 0.05) / SG), math.floor((max(la) + 0.05) / SG) + 1):
        for j in range(math.floor((min(lo) - 0.06) / SG), math.floor((max(lo) + 0.06) / SG) + 1):
            cand += grid.get((i, j), [])
    out, seen = [], set()
    for lat, lon, name, kind, far in cand:
        if name in seen:
            continue
        px, py = xy((lat, lon))
        best = None
        for pts, cum, off in pieces:
            for i in range(1, len(pts)):
                ax, ay = pts[i - 1]
                bx, by = pts[i]
                dx, dy = bx - ax, by - ay
                ll = dx * dx + dy * dy
                t = 0.0 if ll == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / ll))
                d = math.hypot(px - ax - t * dx, py - ay - t * dy)
                if best is None or d < best[0]:
                    best = (d, off + cum[i - 1] + t * (cum[i] - cum[i - 1]), dx * (py - ay) - dy * (px - ax))
        if best is None or best[0] > far:
            continue
        d, m, cross = best
        seen.add(name)
        side = 'on' if d < 40 else ('L' if cross > 0 else 'R')
        out.append((far >= 1500, -d, round(m / 1000, 1), side, name, kind, lat, lon))
    out.sort(key=lambda x: (not x[0], -x[1]))  # landmarks seen from far first, then the nearest
    keep = sorted(out[:most], key=lambda x: x[2])
    return [[x[2], x[3], x[4], x[5], x[6], x[7]] for x in keep]


class ForestRules:
    """National Forest trails closed to bicycles, all year or in a season (data/forest_bike_rules.json.gz, from the Forest Service register)."""

    def __init__(self):
        try:
            import numpy, scipy.spatial  # noqa: F401
        except ImportError:
            import subprocess
            subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'numpy', 'scipy'], check=True)
        import numpy as np
        from scipy.spatial import cKDTree
        self.np = np
        j = json.load(gzip.open(os.path.join(ROOT, 'data', 'forest_bike_rules.json.gz')))
        self.closed = cKDTree(np.concatenate([self.xyz(self.pts(l)) for l in j['closed']]))
        self.unbuilt = cKDTree(np.concatenate([self.xyz(self.pts(l)) for l in j['unbuilt']]))  # stretches of a trail still to be built
        S = [(t, self.xyz(self.pts(l))) for t, l in j['season']]
        self.season = cKDTree(np.concatenate([w for _, w in S]))
        self.text = [t for t, w in S for _ in w]

    def pts(self, flat, step=25):
        np = self.np
        a = np.asarray(flat, float).reshape(-1, 2)
        d = np.hypot(np.diff(a[:, 0]), np.diff(a[:, 1]) * math.cos(math.radians(a[0][0]))) * 111320
        c = np.r_[0, np.cumsum(d)]
        if c[-1] == 0:
            return a[:1]
        t = np.linspace(0, c[-1], max(2, int(c[-1] / step) + 1))
        return np.c_[np.interp(t, c, a[:, 0]), np.interp(t, c, a[:, 1])]

    def xyz(self, a):
        np = self.np
        la, lo = np.radians(a[:, 0]), np.radians(a[:, 1])
        return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)] * 6371000

    def apply(self, lines):
        """(lines a bicycle may ride, season text or None); no lines = closed to bicycles"""
        np = self.np
        W = [self.pts(l) for l in lines]
        X = np.concatenate([self.xyz(w) for w in W])
        shut = np.isfinite(self.closed.query(X, distance_upper_bound=30)[0])
        soon = np.isfinite(self.unbuilt.query(X, distance_upper_bound=30)[0])
        soon = soon.sum() > 10 and soon  # 250 m or more
        shut = shut | soon
        d, k = self.season.query(X, distance_upper_bound=30)
        ok, c, text = np.isfinite(d) & ~shut, {}, None
        if ok.sum() >= .6 * max(1, (~shut).sum()):
            for i in k[ok]:
                c[self.text[i]] = c.get(self.text[i], 0) + 1
            text = max(c, key=c.get) if c else None
        if shut.mean() >= .7:
            return [], None
        if shut.mean() >= .3 or np.any(soon):  # only a part is closed: the rest stays, in pieces of 300 m or more
            keep, at = [], 0
            for w in W:
                m, at = shut[at:at + len(w)], at + len(w)
                i = 0
                while i < len(w):
                    j = i
                    while j + 1 < len(w) and m[j + 1] == m[i]:
                        j += 1
                    if not m[i] and (j - i) * 25 >= 300:
                        keep.append([round(float(v), 5) for q in w[i:j + 1] for v in q])
                    i = j + 1
            return keep, text
        return lines, text


ROAD = re.compile(r'\b(road|rd|street|st|avenue|ave|highway|hwy|drive|lane|fr|fsr) ?#?\d*$|\b(forest service road|fs road|jeep road) ?\d*', re.I)  # a road beside a closed trail is not the trail


def km_of(lines):
    return sum(math.hypot(l[i + 2] - l[i], (l[i + 3] - l[i + 1]) * math.cos(math.radians(l[i]))) * 111.32
               for l in lines for i in range(0, len(l) - 2, 2))


def dense(lines):
    for l in lines:
        for i in range(0, len(l) - 3, 2):
            a, b, c, d = l[i:i + 4]
            n = max(1, int(max(abs(c - a), abs(d - b)) / 0.0004))
            for k in range(n):
                yield a + (c - a) * k / n, b + (d - b) * k / n


def covered_km(lines, others):
    cells = {(int(a / 0.0006), int(b / 0.0008)) for ls in others for a, b in dense(ls)}
    pts = [(int(a / 0.0006), int(b / 0.0008)) for a, b in dense(lines)]
    hit = sum(any((x + i, y + j) in cells for i in (-1, 0, 1) for j in (-1, 0, 1)) for x, y in pts)
    return km_of(lines) * hit / max(1, len(pts))


def main():
    parts = sorted(glob.glob(os.path.join(ROOT, 'data', 'trails', 'trails*.json.gz')))  # the list is saved in parts under 100 MB
    out_dir = os.path.join(ROOT, 'data', 'trails', 'tiles')
    routes = [r for f in parts for r in json.load(gzip.open(f))]
    # + the named bike paths along the water (tool/waterfront.py), unless the same route is already there
    for extra_f in (os.path.join(ROOT, 'data', 'waterfront_paths.json'), os.path.join(ROOT, 'data', 'trails', 'paths.json.gz'),
                    os.path.join(ROOT, 'data', 'trails', 'city_routes.json')):
        if not os.path.exists(extra_f):
            continue
        have = {}
        for r in routes:
            if r.get('lines') and r.get('name'):
                have.setdefault(re.sub(r'[^a-z0-9]', '', r['name'].lower()), []).append(r['lines'])
        n_extra = 0
        for r in json.load(gzip.open(extra_f) if extra_f.endswith('.gz') else open(extra_f)):
            starts = have.get(re.sub(r'[^a-z0-9]', '', r['name'].lower()), [])
            p0 = r['lines'][0][:2]
            near = [ls for ls in starts if abs(ls[0][0] - p0[0]) < 0.05 and abs(ls[0][1] - p0[1]) < 0.07]
            if near and (km_of(r['lines']) < 0.8 or km_of(r['lines']) - covered_km(r['lines'], near) < 0.8):  # the same path; a short piece with the same name does not hide a longer trail
                continue
            routes.append(r)
            n_extra += 1
        print(f'{os.path.basename(extra_f)}: {n_extra} routes added')
    # + the OpenStreetMap paths without a name there, named after the street or park beside them (tool/osm_unnamed_paths.py, already without copies)
    ids = {r['id'] for r in routes}
    for f in sorted(glob.glob(os.path.join(ROOT, 'data', 'trails_osm', '*.json.gz'))):
        L = [r for r in json.load(gzip.open(f)) if r['id'] not in ids]
        ids.update(r['id'] for r in L)
        routes += L
        print(f'{os.path.basename(f)}: {len(L)} routes added')
    sight_grid = load_sights()
    rules = ForestRules()
    seen, tiles, left = set(), {}, {'code name': 0, 'twice': 0, 'no line': 0}
    fix = json.load(open(os.path.join(ROOT, 'data', 'trails_corrections.json'), encoding='utf-8'))  # what offices corrected
    for r in routes:
        name = fix['rename'].get(r['id']) or (r.get('name') or '').strip()
        if r['id'] in fix['remove']:
            left['closed to bikes'] = left.get('closed to bikes', 0) + 1
            continue
        if not name or CODE.match(name):
            left['code name'] += 1
            continue
        if NOT_RIDE.search(name) and not STREET.search(name):
            left['not for riders'] = left.get('not for riders', 0) + 1
            continue
        lines = [l for l in r.get('lines') or [] if len(l) >= 4]
        if not lines:
            left['no line'] += 1
            continue
        if r.get('kind') in (None, 'bicycle', 'mtb') and not ROAD.search(name):
            n0 = lines
            lines, season = rules.apply(lines)
            if not lines:
                left['closed to bicycles (Forest Service)'] = left.get('closed to bicycles (Forest Service)', 0) + 1
                continue
            if lines is not n0:
                left['closed part cut'] = left.get('closed part cut', 0) + 1
                r = {**r, 'km': round(km_of(lines), 1)}
            if season:
                name = f'{name} ({season})'
                left['season in the name'] = left.get('season in the name', 0) + 1
        key = (name.lower(), round(r.get('km') or 0), round(lines[0][0], 2), round(lines[0][1], 2))
        if key in seen:
            left['twice'] += 1
            continue
        seen.add(key)
        segs = order([dp([(l[i], l[i + 1]) for i in range(0, len(l), 2)]) for l in lines])
        flat = [[round(v, 5) for p in s for v in p] for s in segs]
        t = r.get('tags') or {}
        first = segs[0][0]
        tile = f'{math.floor(first[0])}_{math.floor(first[1])}'
        along = sights_along(segs, sight_grid) if sight_grid else []
        if along:
            left['with sights'] = left.get('with sights', 0) + 1
        tiles.setdefault(tile, []).append([
            r['id'], name, r.get('kind') or 'bicycle', r.get('km'), r.get('operator') or None,
            t.get('from') or None, t.get('to') or None, t.get('website') or t.get('contact:website') or None, flat, along])
    os.makedirs(out_dir, exist_ok=True)
    for f in os.listdir(out_dir):
        if f.startswith('t_'):
            os.remove(os.path.join(out_dir, f))
    size = 0
    for tile, lst in tiles.items():
        b = gzip.compress(json.dumps(lst, separators=(',', ':'), ensure_ascii=False).encode(), 9, mtime=0)
        size += len(b)
        open(os.path.join(out_dir, f't_{tile}.json.gz'), 'wb').write(b)
    kinds = {}
    for lst in tiles.values():
        for r in lst:
            kinds[r[2]] = kinds.get(r[2], 0) + 1
    total = sum(len(v) for v in tiles.values())
    json.dump({'at': datetime.now(timezone.utc).strftime('%Y-%m-%d'), 'total': total, 'kinds': kinds,
               'tiles': {k: len(v) for k, v in sorted(tiles.items())}},
              open(os.path.join(out_dir, 'index.json'), 'w'), separators=(',', ':'))
    print(f'{total} routes in {len(tiles)} pieces, {size / 1e6:.1f} MB · kinds {kinds} · left out {left}')


if __name__ == '__main__':
    sys.exit(main())
