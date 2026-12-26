#!/usr/bin/env python3
"""Street photos from 2022 on around points whose city data is from 2014 or older, cut toward the point, to look by eye whether the rack is still there.
Mapillary and Panoramax only (open licences). Result: old_points/<n>_<k>.jpg + old_points/list.json (a run artifact, not kept in the repository)."""
import io, json, math, os, re, threading, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
TOK = os.environ.get('MAPILLARY_TOKEN') or re.search(r"kMapillaryToken = '([^']+)'", open('lib/data/mapillary.dart', encoding='utf-8').read()).group(1); PX = threading.Lock(); SINCE = 1640995200000
KV = [0]
def get(u, raw=False):
    kv = 'openstreetcam.org/2.0' in u
    if kv and KV[0] >= 3: return {}
    for a in range(2):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'MOBIlity/1.0'}), timeout=8 if kv else 60).read()
            return b if raw else json.loads(b)
        except Exception as e:
            KV[0] += kv; err = str(e); time.sleep(3 + 12 * ('429' in err))
    print('failed', u.split('access_token')[0][:120], err); return b'' if raw else {}
def rel(la, lo, a, b):
    y, x = (a - la) * 111320, (b - lo) * 111320 * math.cos(math.radians(la))
    return math.hypot(x, y), math.degrees(math.atan2(x, y)) % 360
def box(la, lo, m):
    d, e = m / 111320, m / 111320 / math.cos(math.radians(la)); return f'{lo-e:.6f},{la-d:.6f},{lo+e:.6f},{la+d:.6f}'
def cut(im, off, W90):  # 360-degree photo -> 90 degrees toward the point
    w, h = im.size; c = (0.5 + off / 360) * w; p = im.crop((0, int(h*.3), w, int(h*.78))); W = Image.new('RGB', (w*3, p.size[1])); [W.paste(p, (w*i, 0)) for i in range(3)]
    return W.crop((int(w + c - w*(.14 if W90 < 30 else .07)), 0, int(w + c + w*(.14 if W90 < 30 else .07)), p.size[1]))
def one(p):
    n, la, lo = p; C = []; feats = []; total = 0
    q = urllib.parse.urlencode({'access_token': TOK, 'bbox': box(la, lo, 95), 'fields': 'id,captured_at,computed_geometry,geometry,computed_compass_angle,compass_angle,is_pano,thumb_original_url,thumb_2048_url', 'limit': 400, 'start_captured_at': '2022-01-01T00:00:00Z'})
    for e in get('https://graph.mapillary.com/images?' + q).get('data') or []:
        if (e.get('captured_at') or 0) < SINCE: continue
        g = (e.get('computed_geometry') or e.get('geometry') or {}).get('coordinates'); h = e.get('computed_compass_angle', e.get('compass_angle'))
        if g and h is not None: total += 1; C.append((g[1], g[0], h, e['captured_at'] / 1000, bool(e.get('is_pano')), (e.get('thumb_original_url') if e.get('is_pano') else None) or e.get('thumb_2048_url') or e.get('thumb_original_url'), 'mapillary', e['id']))
    q = urllib.parse.urlencode({'access_token': TOK, 'bbox': box(la, lo, 95), 'fields': 'id,object_value,geometry,first_seen_at,last_seen_at', 'object_values': 'object--bike-rack', 'limit': 100})
    for e in get('https://graph.mapillary.com/map_features?' + q).get('data') or []:
        g = e['geometry']['coordinates']; feats.append([round(rel(la, lo, g[1], g[0])[0], 1), g[1], g[0], str(e.get('first_seen_at')), str(e.get('last_seen_at')), e['id']])
    import datetime
    with PX: time.sleep(1.2); J = get(f'https://api.panoramax.xyz/api/search?bbox={box(la, lo, 95)}&limit=100&datetime=2022-01-01T00:00:00Z/..').get('features') or []
    for f in J:
        P = f['properties']; g = f['geometry']['coordinates']; h = P.get('view:azimuth'); A = f['assets']; fov = (P.get('pers:interior_orientation') or {}).get('field_of_view') or 0
        if h is None or P['datetime'] < '2022': continue
        total += 1; t = datetime.datetime.fromisoformat(P['datetime'].replace('Z', '+00:00')).timestamp(); C.append((g[1], g[0], h, t, fov >= 300, A['hd' if fov >= 300 else 'sd']['href'], 'panoramax', f['id']))
    with PX:
        time.sleep(.5)
        for e in (get(f'https://api.openstreetcam.org/2.0/photo/?lat={la:.6f}&lng={lo:.6f}&radius=90&itemsPerPage=100').get('result') or {}).get('data') or []:
            try:
                t = datetime.datetime.fromisoformat(str(e.get('shotDate') or e.get('dateAdded'))[:19]).replace(tzinfo=datetime.timezone.utc).timestamp()
                if t * 1000 < SINCE: continue
                total += 1; C.append((float(e['lat']), float(e['lng']), float(e['heading']), t, str(e.get('projection') or 'PLANE').upper() not in ('PLANE', ''), e.get('fileurlProc') or e.get('fileurlLTh'), 'kartaview', e.get('id')))
            except Exception: pass
    S = []
    for c in C:
        d, b = rel(c[0], c[1], la, lo); off = (b - c[2] + 180) % 360 - 180
        if not c[5] or d > 95 or d < 1.5 or not c[4] and abs(off) > 48: continue
        S.append((abs(d - 9) + (0 if c[4] else abs(off) * .25) - (c[3] - 1.64e9) / 3.15e7 * 1.5, d, off, c))
    S.sort(key=lambda s: s[0]); K = []
    for s in S:
        if all(math.hypot(*[(s[3][i] - k[3][i]) * 111320 for i in (0, 1)]) > 8 for k in K): K.append(s)
        if len(K) == 6: break
    I = []
    for k, (_, d, off, c) in enumerate(K):
        b = get(c[5], True)
        try: im = Image.open(io.BytesIO(b)).convert('RGB')
        except Exception: continue
        if c[4]: im = cut(im, off, d)
        im.thumbnail((1500, 1200)); im.save(f'old_points/{n}_{k}.jpg', quality=82)
        I.append([f'{n}_{k}.jpg', c[6], c[7], round(d, 1), 0 if c[4] else round(off), datetime.datetime.utcfromtimestamp(c[3]).strftime('%Y-%m-%d'), c[4]])
    return {'n': n, 'near': total, 'photos': I, 'racks': sorted(feats)}
os.makedirs('old_points', exist_ok=True)
with ThreadPoolExecutor(6) as p: R = list(p.map(one, json.load(open('data/old_points.json'))))
json.dump(R, open('old_points/list.json', 'w')); print(len(R), 'points,', sum(bool(r['photos']) for r in R), 'with photos,', sum(bool(r['racks']) for r in R), 'with a rack seen by Mapillary')
