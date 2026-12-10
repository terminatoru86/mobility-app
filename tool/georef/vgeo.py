"""Georeference a vector-PDF map against TIGER roads: labels give the initial N-S fit, x-offset by search, ICP refine."""
import sys, json, numpy as np
sys.path.insert(0, '/home/claude/geomap/tool'); import gref
def local(lon, lat, lon0, lat0): return np.c_[(np.asarray(lon) - lon0) * 111320 * np.cos(np.radians(lat0)), (np.asarray(lat) - lat0) * 110540]
def unlocal(x, y, lon0, lat0): return lon0 + np.asarray(x) / (111320 * np.cos(np.radians(lat0))), lat0 + np.asarray(y) / 110540
def run(P, bbox, labels=None, scale_guess=None, xy_guess=None):
    """P: Nx2 map points (pdf pts, y down) that lie on roads. labels: [(name, y_pdf)] horizontal street labels.
    Returns A (3x2 pdf->local m), lon0, lat0, med, p90."""
    roads = gref.tiger_roads(bbox)
    lon0, lat0 = (bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2
    R = gref.densify([local([p[0] for p in pth], [p[1] for p in pth], lon0, lat0).tolist() for _, pth in roads], 8)
    byname = {}
    for n, pth in roads: byname.setdefault(n, []).extend(pth)
    if labels:
        ys, ns = [], []
        for n, y in labels:
            m = [v for k, v in byname.items() if k.startswith(n.upper())]
            if m: ys.append(y); ns.append(np.median([p[1] for p in m[0]]))
        a, b = np.polyfit(ys, (np.array(ns) - lat0) * 110540, 1)   # m per pt (negative), offset
        s = -a
    else:
        s, b = scale_guess, 0
    best = None
    xs = np.linspace(-(bbox[2] - bbox[0]) / 2 * 111320 * np.cos(np.radians(lat0)), (bbox[2] - bbox[0]) / 2 * 111320 * np.cos(np.radians(lat0)), 80)
    cx = P[:, 0].mean()
    from scipy.spatial import cKDTree
    T = cKDTree(R)
    for tx in xs:
        A0 = np.array([[s, 0], [0, -s], [tx - s * cx, b]])
        Q = np.c_[P, np.ones(len(P))] @ A0
        d, _ = T.query(Q); sc = np.median(d)
        if best is None or sc < best[0]: best = (sc, A0)
    A, med, p90 = gref.icp(P, R, best[1])
    return A, lon0, lat0, med, p90
def to_ll(A, lon0, lat0, pts):
    Q = np.c_[np.asarray(pts, float), np.ones(len(pts))] @ A
    lo, la = unlocal(Q[:, 0], Q[:, 1], lon0, lat0); return list(zip(lo.tolist(), la.tolist()))
def plot(A, lon0, lat0, bbox, lines_by, dst, pts=None):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    roads = gref.tiger_roads(bbox)
    fig, ax = plt.subplots(figsize=(10, 10))
    for n, p in roads:
        a = np.array(p); ax.plot(a[:, 0], a[:, 1], color='0.6', lw=0.6)
    cols = ['blue', 'red', 'green', 'orange', 'purple', 'brown', 'cyan', 'magenta']
    allx = []
    for i, (k, ls) in enumerate(lines_by.items()):
        for l in ls:
            ll = np.array(to_ll(A, lon0, lat0, l)); ax.plot(ll[:, 0], ll[:, 1], color=cols[i % 8], lw=1.5); allx.append(ll)
    if pts:
        ll = np.array(to_ll(A, lon0, lat0, pts)); ax.plot(ll[:, 0], ll[:, 1], 'k^', ms=6); allx.append(ll)
    a = np.vstack(allx); pad = 0.002
    ax.set_xlim(a[:, 0].min() - pad, a[:, 0].max() + pad); ax.set_ylim(a[:, 1].min() - pad, a[:, 1].max() + pad)
    ax.set_aspect(1 / np.cos(np.radians(lat0))); fig.savefig(dst, dpi=90, bbox_inches='tight'); plt.close(fig)
def tiger_plot(bbox, dst, label=True, size=12):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    roads = gref.tiger_roads(bbox); lat0 = (bbox[1] + bbox[3]) / 2
    fig, ax = plt.subplots(figsize=(size, size)); seen = {}
    for n, p in roads:
        a = np.array(p); ax.plot(a[:, 0], a[:, 1], color='0.4', lw=0.7)
        if label and n and len(a) > 1:
            m = a[len(a) // 2]
            k = (n, round(m[0], 3), round(m[1], 3))
            if k not in seen and bbox[0] < m[0] < bbox[2] and bbox[1] < m[1] < bbox[3]: seen[k] = 1; ax.text(m[0], m[1], n.title(), fontsize=7, color='darkred', clip_on=True)
    ax.set_xlim(bbox[0], bbox[2]); ax.set_ylim(bbox[1], bbox[3]); ax.set_aspect(1 / np.cos(np.radians(lat0)))
    ax.grid(True, lw=0.3); ax.xaxis.set_major_locator(plt.MaxNLocator(12)); ax.yaxis.set_major_locator(plt.MaxNLocator(12))
    fig.savefig(dst, dpi=100); plt.close(fig)
