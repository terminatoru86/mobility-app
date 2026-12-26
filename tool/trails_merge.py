#!/usr/bin/env python3
"""Joins the route lists (OpenStreetMap regions + official sources) into data/trails/trails.json.gz and a short report.

    python3 tool/trails_merge.py out_dir file1.json file2.json ...
"""
import collections
import glob
import gzip
import json
import os
import sys


BANNED = [(17.4, -68.2, 18.9, -65.0)]  # Puerto Rico: not covered by the app (owner's decision)


def banned(r):
    ln = (r.get('lines') or [[]])[0]
    return len(ln) >= 2 and any(a <= ln[0] < c and b <= ln[1] < d for a, b, c, d in BANNED)


def main(out, files):
    recs, seen, twins = [], set(), set()
    for f in files:
        for r in json.load(open(f, encoding='utf-8')):
            if r['id'] in seen or banned(r):
                continue
            seen.add(r['id'])
            if 'unauthorized' in (r.get('source') or '').lower():
                continue
            twin = hash((r.get('name'), r.get('kind'), json.dumps(r.get('lines'))))  # the same line published in two copies of a layer
            if twin in twins:
                continue
            twins.add(twin)
            r.setdefault('source', 'OpenStreetMap')
            recs.append(r)
    recs.sort(key=lambda r: r['id'])
    os.makedirs(out, exist_ok=True)
    # GitHub refuses files over 100 MB: the list is saved in parts (trails.json.gz, trails_2.json.gz, ...)
    for f in glob.glob(os.path.join(out, 'trails*.json.gz')):
        os.remove(f)
    size, part, i, n = 0, 1, 0, 100000
    while i < len(recs) or part == 1:
        text = json.dumps(recs[i:i + n], separators=(',', ':'), ensure_ascii=False)
        blob = gzip.compress(text.encode('utf-8'), compresslevel=9, mtime=0)
        if len(blob) > 80e6 and n > 1000:
            n //= 2
            continue
        open(os.path.join(out, 'trails.json.gz' if part == 1 else f'trails_{part}.json.gz'), 'wb').write(blob)
        size, part, i = size + len(blob) / 1e6, part + 1, i + n
    by_src = collections.Counter('OpenStreetMap' if r['source'] == 'OpenStreetMap' else 'Official layers' for r in recs)
    by_net = collections.Counter(r.get('network') or '-' for r in recs)
    by_kind = collections.Counter(r.get('kind') for r in recs)
    ops = collections.Counter(r.get('operator') or '-' for r in recs)
    km = sum(r['km'] for r in recs)
    lines = [f'# Bike routes found ({len(recs)} routes, {km:,.0f} km, file {size:.1f} MB)', '',
             f'By source: {dict(by_src)}', f'By kind: {dict(by_kind)}',
             f'OpenStreetMap network (ncn national, rcn regional, lcn local): {dict(by_net.most_common(8))}',
             f'Longer than 10 km: {sum(1 for r in recs if r["km"] >= 10)} · longer than 50 km: {sum(1 for r in recs if r["km"] >= 50)}', '',
             '## Operators with the most routes', *[f'- {k}: {v}' for k, v in ops.most_common(25)], '',
             '## Longest routes', *[f'- {r["name"]} · {r["km"]} km · {r.get("operator") or r.get("source")} · {r["id"]}'
                                    for r in sorted(recs, key=lambda r: -r['km'])[:25]]]
    open(os.path.join(out, 'REPORT.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines[:8]))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
