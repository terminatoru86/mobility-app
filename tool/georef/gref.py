"""Helpers to georeference raster maps: grid overlay for picking pixels, ESRI geocoding of intersections/addresses,
affine fit pixel->lon/lat, colour-blob detection."""
import json, subprocess, urllib.parse, numpy as np
from PIL import Image, ImageDraw
def grid(src, dst, step=100, crop=None, scale=1.0):
    im = Image.open(src).convert('RGB')
    if crop: im = im.crop(crop)
    ox, oy = (crop[0], crop[1]) if crop else (0, 0)
    d = ImageDraw.Draw(im)
    for x in range(0, im.width, step):
        d.line([(x, 0), (x, im.height)], fill=(255, 0, 255), width=1); d.text((x + 2, 2), str(x + ox), fill=(255, 0, 255))
    for y in range(0, im.height, step):
        d.line([(0, y), (im.width, y)], fill=(255, 0, 255), width=1); d.text((2, y + 2), str(y + oy), fill=(255, 0, 255))
    if scale != 1: im = im.resize((int(im.width * scale), int(im.height * scale)))
    im.save(dst)
def geocode(q, bbox=None):
    p = {'SingleLine': q, 'f': 'json', 'maxLocations': 1, 'outFields': 'Addr_type'}
    if bbox: p['searchExtent'] = ','.join(map(str, bbox))
    u = 'https://geocode.arcgis.com/arcgis/rest/services/World/GeocodeServer/findAddressCandidates?' + urllib.parse.urlencode(p)
    d = json.loads(subprocess.check_output(['curl', '-s', '-m', '30', u]))
    c = (d.get('candidates') or [None])[0]
    return (c['location']['x'], c['location']['y'], c['score'], c['address'], c['attributes'].get('Addr_type')) if c else None
def fit(px, ll):
    """px: [(x,y)], ll: [(lon,lat)] -> affine A (3x2) and residuals in metres"""
    P = np.array([[x, y, 1] for x, y in px], float); L = np.array(ll, float)
    A, *_ = np.linalg.lstsq(P, L, rcond=None)
    pred = P @ A
    lat0 = np.mean(L[:, 1]); r = np.hypot((pred[:, 0] - L[:, 0]) * 111320 * np.cos(np.radians(lat0)), (pred[:, 1] - L[:, 1]) * 110540)
    return A, r
def apply(A, x, y): lo, la = np.array([x, y, 1.0]) @ A; return float(lo), float(la)
def blobs(src, cond, minpx=6, maxpx=5000):
    """cond(r,g,b arrays)->mask; returns [(cx,cy,area)]"""
    from scipy import ndimage
    a = np.asarray(Image.open(src).convert('RGB')).astype(int)
    m = cond(a[..., 0], a[..., 1], a[..., 2])
    lab, n = ndimage.label(m)
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        area = int((lab[sl] == i).sum())
        if minpx <= area <= maxpx:
            cy, cx = ndimage.center_of_mass(lab == i)
            out.append((round(cx, 1), round(cy, 1), area))
    return out
def vgrid(pdf, dst, page=0, dpi=144, step=50, crop=None):
    """render PDF page; grid labelled in PDF points (pdfplumber top-left coords)"""
    import subprocess, os
    subprocess.run(['pdftoppm', '-r', str(dpi), '-png', '-f', str(page + 1), '-l', str(page + 1), '-singlefile', pdf, '/tmp/_vg'], check=True)
    im = Image.open('/tmp/_vg.png').convert('RGB'); s = dpi / 72
    if crop: im = im.crop(tuple(int(v * s) for v in crop))
    ox, oy = (crop[0], crop[1]) if crop else (0, 0)
    d = ImageDraw.Draw(im)
    for x in range(int(ox // step * step), int(ox + im.width / s) + 1, step):
        X = (x - ox) * s; d.line([(X, 0), (X, im.height)], fill=(255, 0, 255)); d.text((X + 2, 2), str(x), fill=(255, 0, 255))
    for y in range(int(oy // step * step), int(oy + im.height / s) + 1, step):
        Y = (y - oy) * s; d.line([(0, Y), (im.width, Y)], fill=(255, 0, 255)); d.text((2, Y + 2), str(y), fill=(255, 0, 255))
    im.save(dst)
def vlines(pdf, color, page=0, tol=0.02, minw=0):
    import pdfplumber
    p = pdfplumber.open(pdf).pages[page]; out = []
    for o in p.curves + p.lines:
        c = o.get('stroking_color')
        if c is None or not isinstance(c, (tuple, list)) or len(c) != len(color): continue
        if all(abs(a - b) <= tol for a, b in zip(c, color)) and (o.get('linewidth') or 0) >= minw:
            pts = o.get('pts') or [(o['x0'], o['top']), (o['x1'], o['bottom'])]
            out.append([(float(x), float(y)) for x, y in pts])
    return out
def tiger_roads(bbox):
    """bbox (w,s,e,n) -> list of (name, [(lon,lat),...]) from TIGERweb (local + secondary + primary)"""
    out = []
    for lid in (8, 6, 2):
        q = urllib.parse.urlencode({'geometry': ','.join(map(str, bbox)), 'geometryType': 'esriGeometryEnvelope', 'inSR': 4326, 'outSR': 4326,
                                    'spatialRel': 'esriSpatialRelIntersects', 'outFields': 'NAME', 'f': 'json', 'returnGeometry': 'true'})
        off = 0
        while True:
            u = f'https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Transportation/MapServer/{lid}/query?{q}&resultOffset={off}'
            d = json.loads(subprocess.check_output(['curl', '-s', '-m', '90', u]))
            fs = d.get('features') or []
            for f in fs:
                for p in f['geometry'].get('paths', []): out.append(((f['attributes'].get('NAME') or '').upper(), p))
            if not d.get('exceededTransferLimit') or not fs: break
            off += len(fs)
    return out
def densify(lines, step):
    pts = []
    for ln in lines:
        for (x1, y1), (x2, y2) in zip(ln, ln[1:]):
            n = max(1, int(np.hypot(x2 - x1, y2 - y1) / step))
            for i in range(n): pts.append((x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n))
        if ln: pts.append(tuple(ln[-1]))
    return np.array(pts)
def icp(P, roads_xy, A0, iters=30, trim=0.7):
    """P: Nx2 map pts; roads_xy: Mx2 road points in local metres; A0: 3x2 affine map->metres. Similarity-constrained refinement."""
    from scipy.spatial import cKDTree
    T = cKDTree(roads_xy); A = A0.copy()
    for _ in range(iters):
        Q = np.c_[P, np.ones(len(P))] @ A
        d, i = T.query(Q); keep = d <= np.quantile(d, trim)
        src = P[keep]; dst = roads_xy[i[keep]]
        # similarity fit src->dst (Umeyama with reflection allowed for y-down)
        ms, md = src.mean(0), dst.mean(0); S = src - ms; D = dst - md
        U, sig, Vt = np.linalg.svd(S.T @ D); R = U @ Vt
        s = sig.sum() / (S ** 2).sum()
        M = s * R
        A = np.vstack([M, md - ms @ M])
    Q = np.c_[P, np.ones(len(P))] @ A; d, _ = T.query(Q)
    return A, float(np.median(d)), float(np.quantile(d, 0.9))
def trace(mask, min_len=40, simplify_px=2.0, close_px=3):
    """binary mask -> list of pixel polylines (x,y) via skeleton graph; drops short pieces (text)."""
    from skimage.morphology import skeletonize, binary_closing, disk
    from skimage.measure import approximate_polygon
    import networkx as nx
    m = binary_closing(mask, disk(close_px)) if close_px else mask
    sk = skeletonize(m)
    ys, xs = np.nonzero(sk); S = set(zip(ys.tolist(), xs.tolist()))
    G = nx.Graph()
    for y, x in S:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if (dy or dx) and (y + dy, x + dx) in S: G.add_edge((y, x), (y + dy, x + dx), weight=float(np.hypot(dy, dx)))
    out = []
    for comp in nx.connected_components(G):
        H = G.subgraph(comp)
        if len(comp) < min_len: continue
        # break into paths between junction/end nodes
        T = nx.minimum_spanning_tree(H)
        key = [n for n in T if T.degree(n) != 2]
        seen = set()
        for a in key:
            for b in T.neighbors(a):
                if (a, b) in seen: continue
                path = [a, b]; prev, cur = a, b
                while T.degree(cur) == 2:
                    nxt = [n for n in T.neighbors(cur) if n != prev][0]; prev, cur = cur, nxt; path.append(cur)
                seen.add((path[-1], path[-2])); seen.add((a, b))
                if len(path) >= min_len / 3:
                    arr = np.array([(p[1], p[0]) for p in path], float)
                    out.append(approximate_polygon(arr, simplify_px).tolist())
    return out
def icp_raster(img, A_ll, bbox, road_cond, step=3, trim=0.6, iters=40):
    """refine pixel->lonlat affine using dark road pixels vs TIGER roads (similarity in local metres)"""
    from PIL import Image as _I
    a = np.asarray(_I.open(img).convert('RGB')).astype(int)
    m = road_cond(a[..., 0], a[..., 1], a[..., 2])
    ys, xs = np.nonzero(m[::step, ::step]); P = np.c_[xs * step, ys * step].astype(float)
    if len(P) > 60000: P = P[np.random.default_rng(0).choice(len(P), 60000, replace=False)]
    lon0, lat0 = (bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2
    kx, ky = 111320 * np.cos(np.radians(lat0)), 110540
    roads = tiger_roads(bbox)
    R = densify([[((x - lon0) * kx, (y - lat0) * ky) for x, y in p] for _, p in roads], 6)
    A0 = A_ll.copy(); A0[:, 0] = A_ll[:, 0] * kx; A0[:, 1] = A_ll[:, 1] * ky; A0[2, 0] -= lon0 * kx; A0[2, 1] -= lat0 * ky
    from scipy.spatial import cKDTree
    d0 = np.median(cKDTree(R).query(np.c_[P, np.ones(len(P))] @ A0)[0])
    A, med, p90 = icp(P, R, A0, iters=iters, trim=trim)
    B = A.copy(); B[:, 0] /= kx; B[:, 1] /= ky; B[2, 0] += lon0; B[2, 1] += lat0
    return B, d0, med, p90
