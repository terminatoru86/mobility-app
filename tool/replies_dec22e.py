"""22 Dec 2026 (night): existing bike facilities traced from maps attached to replies, each map aligned to TIGER streets and checked on an overlay."""
import sys, json, glob
if len(sys.argv) < 2: sys.argv.append('x')
from replies_dec22 import *
from shapely.geometry import LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
M = {'ot': ('ottawa_il_map', 'Ottawa', 'City of Ottawa IL', ()), 'ar': ('ardmore_ok', 'Ardmore', 'City of Ardmore OK', ()), 'sb': ('steamboat_springs_co', 'Steamboat Springs', 'City of Steamboat Springs CO', ('Bike lane',)),
     'sc': ('santa_clara_ca_map', 'Santa Clara', 'City of Santa Clara CA', ()), 'sk': ('stockton_ca_map', 'Stockton', 'City of Stockton CA', ()), 'nw': ('newton_ia', 'Newton', 'City of Newton IA', ()), 'hw': ('highwood_il', 'Highwood', 'City of Highwood IL', ()),
     'al': ('alliance_oh', 'Alliance', 'City of Alliance OH', ()), 'as': ('altamonte_springs_fl', 'Altamonte Springs', 'City of Altamonte Springs FL', ()), 'js': ('johnstown_pa', 'Johnstown', 'City of Johnstown PA', ()), 'be': ('belfast_me', 'Belfast', 'City of Belfast ME', ()),
     'wa': ('wall_nj', 'Wall Township', 'Wall Township NJ', ()), 'la': ('lamar_co', 'Lamar Loop', 'City of Lamar CO', ()), 'ig': ('ida_grove_ia', 'Ida Grove', 'City of Ida Grove IA', ()), 'ke': ('kerman_ca', 'Kerman', 'City of Kerman CA', ()),
     'ch': ('cherokee_ia', 'Cherokee', 'City of Cherokee IA', ('Crushed aggregate trail',)), 'lp': ('lapeer_mi', 'Lapeer', 'City of Lapeer MI', ()), 'ro': ('rolla_mo', 'Rolla', 'City of Rolla MO', ()), 'gn': ('greece_ny', 'Greece', 'Town of Greece NY', ())}
mine = {v[0] for v in M.values()}
km = lambda l: sum(math.hypot((b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1])), (b[1] - a[1]) * 110.57) for a, b in zip(l, l[1:]))
if __name__ == '__main__':
    allL = []
    for f in glob.glob('/home/claude/mob2/data/trails_user/*.json'):
        if f.split('/')[-1][:-5] in mine: continue
        for r in json.load(open(f)):
            for l in r['lines']:
                if len(l) > 3: allL.append(LineString(list(zip(l[1::2], l[::2]))))
    T = STRtree(allL)
    for k, (f, n, who, drop) in M.items():
        rows = []; dup = tot = 0
        for lab, ls in json.load(open(f'/tmp/mf/{k}.json'))['lines'].items():
            if lab in drop: continue
            for l in ls:
                d = km(l); tot += d
                if d < .15: continue
                g = LineString(l); i = T.query(g.buffer(.0003))
                if len(i) and g.difference(unary_union([allL[j].buffer(.0003) for j in i])).length < .35 * g.length: dup += d; continue
                rows.append((lab if k in ('sb', 'as', 'js', 'ig', 'al', 'hw') or ' ' in lab and lab.split()[-1] in ('Spur', 'Loop', 'Trail') and k == 'ro' else f'{n} {lab.lower()}', lab, g))
        print(k, n, 'traced', round(tot, 1), 'already had', round(dup, 1), 'new', round(sum(km(list(r[2].coords)) for r in rows), 1), len(rows))
        if rows and 'LINES' in sys.argv: dump(f + '.json', f.replace('_', ''), rows, f'{who} records reply (map, georeferenced to streets), Dec 2026')
