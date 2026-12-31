"""30 Dec 2026: maps named in the portal replies: Lakeland FL pathways (W028040-112326) and Arlington WA trails and bike lanes (W019036-120126).
Left out: proposed, unnamed, not bike friendly.   python3 tool/maps_dec30ac.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nR_ = lambda n, op")[0]
exec(_h)
BL = 'Bike lane'
def lk(p):
    n, o = s_(p['PATH_NAME']), s_(p['ON_OFF_ROAD'])
    if p['STATUS'] != 'Existing' or not n or ' Ped-' in n or re.search('Extension$| Ext$|Corridor$', n) and 'Van Fleet' not in n: return None
    n = re.sub(r'\s*\(existing\)| - (North|South)bound| -Lake to Lake Bike|-Lake to Lake Bike', '', n); n = re.sub(r'^Lake to Lake Bike-(.*)', r'\1 (Lake to Lake route)', n)
    if n.isupper(): n = TT(n.title()).replace(' Bl ', ' Blvd ')
    n = re.sub(r'\bBl$', 'Blvd', n)
    if o.startswith('On ') and 'Off' not in o: return n, RT
    if o == '' and not re.search(r'(?i)trail|path|park|greenway', n): return None   # a street with no facility type given
    return n if re.search(r'(?i)trail|path|loop|greenway|promenade|connect|track|route|internal|extension', n) else n + ' side path', MU
go('lakeland_fl', 'City of Lakeland FL Bike and Pedestrian Pathways map (named in the records release W028040-112326), Dec 2026', LN('lkl', lk))
A = 'City of Arlington WA open data (named in the records release W019036-120126), Dec 2026'
go('arlington_wa', A, LN('arlt', lambda p: (s_(p['NAME']), {'Paved': MU, 'Sidewalk': 'Side path'}.get(s_(p['SURFACE']), 'Unpaved trail')) if p['BK_FRNDLY'] == 'Yes' and s_(p['SURFACE']) != 'Sidewalk' else None))
go('arlington_wa_lanes', A, LN('arlb', lambda p: (re.sub(r' (North|South|East|West)bound$', '', s_(p['NAME'])), BL)))
