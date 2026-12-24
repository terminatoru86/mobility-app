"""Clean-up after the big-city imports (replies_dec23k/l/m): drop freeway ramps, private and future items, tidy names. Safe to run twice."""
import json, re, os
D = os.path.join(os.path.dirname(__file__), '..', 'data', 'trails_user') + '/'
def ed(f, drop=None, ren=(), fn=None):
    p = D + f + '.json'; d = json.load(open(p)); o = {}; n0, k0 = len(d), sum(t['km'] for t in d)
    for t in d:
        if drop and re.search(drop, t['name']): continue
        for a, b in ren: t['name'] = re.sub(a, b, t['name']).strip()
        if fn: t = fn(t)
        if not t: continue
        k = (t['name'], t['tags'].get('bike_facility'))
        if k in o: o[k]['lines'] += t['lines']; o[k]['km'] = round(o[k]['km'] + t['km'], 2)    # same name after the tidy-up: one route
        else: o[k] = t
    json.dump(list(o.values()), open(p, 'w'), separators=(',', ':'), ensure_ascii=False); print(f, n0, '->', len(o), round(k0, 1), '->', round(sum(t['km'] for t in o.values()), 1))
def fwy(gen):
    def f(t):
        if re.match(r'I- ?\d+$', t['name']): t['name'] = gen + ' ' + t['tags']['bike_facility'][0].lower() + t['tags']['bike_facility'][1:]
        return t
    return f
LONG = {'albuquerque_nm_bikeways': '^Atrisco Vista', 'jacksonville_fl_bikeways': '^Normandy Blvd', 'bakersfield_ca_bikeways': '^Bakersfield bike route', 'las_cruces_nm_bikeways': '^(Hwy 478|Main)$', 'houston_galveston_tx_bikeways': '^(Hwy 6|Dixie Farm)'}
def r(*p): return [tuple(x.split('=>')) for x in p]
AB = [(r'\b(Ne|Nw|Se|Sw)$', lambda m: m[1].upper()), ('  +', ' ')]
RULES = {
 'austin_tx_bicycle_facilities': dict(ren=[(r'^([NSEW]) (FM|SH|US) (\d+)( Rd)?$', r'\2 \3'), (r'^(FM \d+) Rd$', r'\1')]),
 'atlanta_region_ga_bikeways': dict(drop="Private Access|^3550 |Eagle's Beak|Native Plant|^Lennar", ren=[(r' Phase (1|I+)( path)?$', r'\2')] + r('HIghway=>Highway', 'Snelville=>Snellville', 'Azelea Board Walk=>Azalea Boardwalk', 'Glendridge Dr=>Glenridge Dr') + AB),
 'atlanta_ga_bikeways': dict(ren=r('Extention=>Extension')), 'baton_rouge_la_bikeways': dict(drop='Walking'), 'dallas_tx_trails': dict(drop='Audubon|Cedar Ridge'),
 'cedar_park_tx_trails': dict(drop='HOA|Sidewalk', ren=r('Neigboorhood=>Neighborhood')), 'flagstaff_az_bikeways': dict(drop='^Test Dr$'), 'flagstaff_az_trails': dict(drop='^HP Route|^Little America'),
 'fresno_county_ca_bikeways': dict(ren=r('^O$=>O St', '^EManning=>E Manning', '^(New Paths? .|New Trail .|County Trail .)$=>Fresno County shared-use path') + [(r'^(Loma Vista Paseos).*', r'\1')]),
 'grapevine_tx_trails': dict(drop='Sidewalk', ren=[(' Phase II$', '')]),
 'houston_galveston_tx_bikeways': dict(drop='^Aldine Mail|^Mt Houston', ren=[(r'^E (FM \d+)$', r'\1'), (r'^(FM \d+) Rd$', r'\1')] + r('^(Trail|Park|Hike/Bike Trail|Harris County Path|Near Holmes.*|West of WEST.*)$=>Houston area shared-use path', 'Farm R/Blackhawk Bd=>Farm Rd / Blackhawk Blvd', 'Ist Ave=>1st Ave')),
 'jacksonville_fl_bikeways': dict(drop='Ramp|^Rvsd', ren=r('Fuller Warren Sup path=>Fuller Warren shared-use path', 'Hecksher=>Heckscher', 'Pitchard=>Pritchard', '^Icw Atlantic Brg ([EW])$=>Atlantic Blvd bridge')),
 'marietta_ga_trails': dict(drop='^KMNB', ren=[('  +', ' ')]), 'missoula_mt_bikeways': dict(ren=r('_=> ', 'Charlott Ave=>Charlotte Ave')), 'nampa_id_pathways': dict(drop='Private', ren=r('^Other$=>Nampa shared-use path')),
 'portland_or_bicycle_network': dict(drop='Ramp path$|Ramp$', ren=[(r'^(NE|SE|N|SW|NW) Unnamed Rd', 'Portland bike route'), (r'^I5 Fwy path$', 'I-5 path'), (r'\b(Nb|Sb|Eb|Wb)\b', '')] + r("GIDEON ST O'Xing path=>Gideon St overcrossing", '^Lrt Willamette River Crossing path=>Tilikum Crossing path', '^Spt Co Rr path=>Portland shared-use path', 'Path Blv$=>Blvd path', '^1-205 Bike & Pedestrain Path=>I-205 Bike and Pedestrian Path') + AB),
 'raleigh_nc_bikeways': dict(ren=[(r'^[A-Z]\d ', ''), (' (Gap|Upgrade|Shared Lane Markings|Bike Lane path)$', ''), (' Crossing Improvement', ''), ('Wilimington', 'Wilmington')]), 'raleigh_nc_greenways': dict(drop='^NA$'),
 'rancho_cordova_ca_bikeways': dict(drop='Future', ren=r('^Unnamed Rd$=>Rancho Cordova bikeway', ' Ph3 path=> path')), 'richardson_tx_trails': dict(drop='Private', ren=r('Owebs=>Owens', '^Street Connection$=>Richardson trail connection')),
 'rock_hill_sc_bikeways': dict(ren=[(r' \(Phase I+\)', ''), ('Dukins', 'Dunkins')]), 'santa_fe_nm_trails': dict(drop='Footpath|^Other', ren=[(r'^Mrc ', 'MRC '), (' De (Las|Los|La) ', lambda m: f' de {m[1].lower()} '), (' Of The ', ' of the ')]), 'st_joseph_mo_trails': dict(ren=[(' Phase 1$', '')]),
 'upstate_sc_greenways': dict(drop='(?i)walking|fitness|nature|natural trail|disc golf|braille|dog park|blue wall|glenn springs|peters creek|existing lake|BMX', ren=[(' Ph 1$', ''), (' of PT$', ''), (r'Clemson \\ Central', 'Clemson and Central'), ('^sidepath to rocky river conservancy', 'Rocky River Conservancy side path'), ('Palmetto Trail - Palmetto Trail CROFT', 'Palmetto Trail - Croft')]),
 'west_sacramento_ca_bikeways': dict(ren=r('^Unnamed Path$=>West Sacramento path')), 'txdot_bicycle_facilities': dict(ren=r('^BI 35$=>I-35 Business')),
 'albuquerque_nm_bikeways': dict(drop='Unnamed|^From Sunport', ren=[(r'^Nm[- ](\d+)', r'NM \1'), ('^Pennsylvani$', 'Pennsylvania')] + r('Unversity=>University', 'Intercahnge=>Interchange', 'RiversideTrail=>Riverside Trail', r'^Former state highway bridge.*=>Old Alameda Bridge')), 'clark_county_wa_trails': dict(drop='^Eds$'),
 'encinitas_ca_trails': dict(drop=r'^\d+ trail$|^Name Pending', ren=r('Sante Fe=>Santa Fe', 'Run trail$=>Run Trail')), 'elk_grove_ca_bikeways': dict(ren=r('^Elk Grove Blvdvd.*=>Elk Grove Blvd', '^Co Rd J8$=>Bruceville Rd') if 0 else r('^Elk Grove Blvdvd.*=>Elk Grove Blvd', '^Co Rd J8$=>County Road J8')),
 'las_cruces_nm_bikeways': dict(ren=r('Eaast=>East', 'Wester$=>West', '^Drippin =>Dripping ', 'Trivizz=>Triviz', 'Sonora Springs=>Sonoma Springs') if 0 else r('Eaast=>East', 'Wester$=>West', '^Drippin =>Dripping ', 'Trivizz=>Triviz')),
 'michigan_bike_trails': dict(ren=[(r';.*', '')]), 'los_angeles_ca_bikeways': dict(ren=[(r' \*$', ''), ('Estaban', 'Esteban')]), 'san_antonio_tx_bike_facilities': dict(ren=r('SALADO CREEK GREENWAY SOUTH=>Salado Creek Greenway South', 'Aved$=>Ave')),
 'mckinney_tx_trails': dict(ren=r('Sereinity=>Serenity', 'Sorrellwood=>Sorrelwood', 'Irving water line=>Irving Water Line') if 0 else r('Sereinity=>Serenity', 'Irving water line=>Irving Water Line')), 'irving_tx_trails': dict(ren=r('Elementart=>Elementary')), 'el_paso_tx_bike_lanes': dict(ren=r('Solider=>Soldier', '^Pelicano$=>Pellicano')),
 'savannah_ga_bikeways': dict(ren=r('Corcord=>Concord', 'Jonny=>Johnny')), 'new_haven_ct_bikeways': dict(ren=r('MLJ=>MLK')), 'greenville_sc_bike_lanes': dict(ren=r('^Ochard=>Orchard')), 'honolulu_hi_bikeways': dict(ren=r('Iroquios=>Iroquois')), 'bakersfield_ca_bikeways': dict(ren=r('City Hils=>City Hills', 'Ave Exd$=>Ave Extension')),
 'casper_wy_pathways': dict(ren=r('^Cy =>CY ', '^Mcmurry=>McMurry', ' To =>  to ') + AB), 'edmond_ok_bikeways': dict(ren=r('Arcadia Lake OEF1=>Arcadia Lake trail', 'Nghd=>Neighborhood', ' 0.5$=>')), 'athens_ga_bikeways': dict(ren=r(' (Wide Paved Shoulders|Sharrows)$=>', ' MUP$=> multi-use path')), 'frederick_co_trails': dict(ren=r('EVANSTON=>Evanston')),
 'sacramento_region_ca_trails': dict(ren=r(' To Fsc$=> to Folsom South Canal')), 'oklahoma_city_ok_bike_routes': {}, 'tigard_or_paths': {},
}
import math
def ll(l): return sum(math.hypot((l[i+2]-l[i])*111.32, (l[i+3]-l[i+1])*111.32*math.cos(math.radians(l[i]))) for i in range(0, len(l)-3, 2))
def lines(f):
    """identical lines once per file; long straight jumps that follow no road are cut out"""
    p = D + f + '.json'; d = json.load(open(p)); se = set(); a = sum(t['km'] for t in d)
    for t in d:
        o = []
        for l in t['lines']:
            P = [l]
            if f in LONG and re.search(LONG[f], t['name']):
                P = [[l[0], l[1]]]
                for i in range(0, len(l)-3, 2):
                    if ll(l[i:i+4]) > 2.9: P.append([l[i+2], l[i+3]])
                    else: P[-1] += l[i+2:i+4]
            for q in P:
                k = min(tuple(q), tuple(z for i in range(len(q)-2, -1, -2) for z in q[i:i+2]))
                if len(q) >= 4 and k not in se: se.add(k); o.append(q)
        t['lines'] = o; t['km'] = round(sum(map(ll, o)), 2)
    d = [t for t in d if t['lines']]; json.dump(d, open(p, 'w'), separators=(',', ':'), ensure_ascii=False); b = sum(t['km'] for t in d)
    if a - b > .3: print('  ', f, 'repeated or stray lines', round(a - b, 1), 'km')
if __name__ == '__main__':
    import glob
    src = ''.join(open(os.path.join(os.path.dirname(__file__), f'replies_dec23{x}.py')).read() for x in 'ijklm')
    for f, r_ in RULES.items(): ed(f, **r_)
    for f in sorted(os.path.basename(x)[:-5] for x in glob.glob(D + '*.json')):
        if f"('{f}'," in src: lines(f)
