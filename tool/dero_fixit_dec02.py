"""Dero Fixit public bike repair stations (Dero's public map, ODbL), US only, Puerto Rico excluded. 2 Dec 2026.
    python3 -I tool/dero_fixit_dec02.py /home/claude/mail2/vendors/dero_fixitmap.html
"""
import sys, re, json, hashlib
sys.path.insert(0, '/home/claude'); import add_pts
s = open(sys.argv[1], encoding='utf-8', errors='replace').read()
pts = []
for la, lo, nm in re.findall(r'L\.marker\(\[\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\][^)]*\)\.bindPopup\("((?:[^"\\]|\\.)*)"\)', s):
    la, lo = float(la), float(lo)
    us = (24 <= la <= 49.5 and -125 <= lo <= -66.5) or (51 <= la <= 72 and -170 <= lo <= -129) or (18.8 <= la <= 22.5 and -161 <= lo <= -154)
    if not us: continue
    pts.append(['usr/' + hashlib.sha1(f'dero|{la:.6f}|{lo:.6f}'.encode()).hexdigest()[:10], round(la, 6), round(lo, 6),
                {'amenity': 'bicycle_repair_station', 'name': re.sub(r'<[^>]+>', ' ', nm).strip()[:80], 'brand': 'Dero Fixit',
                 'source': 'Dero Fixit public map (ODbL)'}])
print('Dero Fixit US', len(pts), add_pts.add(pts, maxd=25))
