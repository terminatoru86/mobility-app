import os, json, time, urllib.request, urllib.parse
GCF = '/home/claude/mail2/geocache.json'
GC = json.load(open(GCF)) if os.path.exists(GCF) else {}


def geo(q):
    if q not in GC:
        u = 'https://photon.komoot.io/api/?' + urllib.parse.urlencode({'q': q, 'limit': 1})
        try:
            f = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'MOBIlity-data/1.0'}), timeout=20))['features']
        except Exception as e:
            print('geocoder error', q, e); return None
        GC[q] = [f[0]['geometry']['coordinates'][1], f[0]['geometry']['coordinates'][0],
                 ' '.join(str(f[0]['properties'].get(k) or '') for k in ('name', 'street', 'city', 'state'))] if f else None
        time.sleep(1.0); json.dump(GC, open(GCF, 'w'), indent=0)
    return GC[q]


